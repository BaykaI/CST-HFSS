//! SWO trace: ITM stimulus output over the TRACESWO pin in UART (NRZ) mode.
//!
//! The probe reads the pin with a UART (GPIO16, RX only), decodes the ITM
//! packet stream and feeds stimulus port 0 into [`crate::term::SWO`] as text.

use alloc::collections::BTreeMap;
use core::cell::RefCell;
use core::sync::atomic::{AtomicBool, AtomicU32, Ordering};

use embassy_sync::blocking_mutex::Mutex;
use embassy_sync::blocking_mutex::raw::CriticalSectionRawMutex;

use crate::gdb::Target;
use crate::stm32::Family;
use crate::swd::SwdError;

const DEMCR: u32 = 0xE000_EDFC;
const TPIU_CSPSR: u32 = 0xE004_0004;
const TPIU_ACPR: u32 = 0xE004_0010;
const TPIU_SPPR: u32 = 0xE004_00F0;
const TPIU_FFCR: u32 = 0xE004_0304;
const ITM_TER: u32 = 0xE000_0E00;
const ITM_TPR: u32 = 0xE000_0E40;
const ITM_TCR: u32 = 0xE000_0E80;
const ITM_LAR: u32 = 0xE000_0FB0;
const DWT_CTRL: u32 = 0xE000_1000;
/// STM32 F1/F2/F4/F7/L0/L1/L4/G4/WB: DBGMCU_CR with TRACE_IOEN (bit 5).
const STM32_DBGMCU_CR: u32 = 0xE004_2004;

/// Baud rate the probe UART currently listens at (0 = SWO off).
pub static BAUD: AtomicU32 = AtomicU32::new(0);
/// Bytes received on the SWO pin that did not decode as ITM packets.
pub static JUNK: AtomicU32 = AtomicU32::new(0);
/// Target core clock given with the last `enable` (for the profiler rate).
pub static CPU_HZ: AtomicU32 = AtomicU32::new(0);

/// PC-sampling profiler: histogram of sampled program counters.
pub struct Prof {
    pub total: u32,
    pub sleep: u32,
    /// Samples not counted because the histogram was full.
    pub dropped: u32,
    pub hist: BTreeMap<u32, u32>,
}

const PROF_MAX_PCS: usize = 4096;

pub static PROF_ON: AtomicBool = AtomicBool::new(false);
pub static PROF: Mutex<CriticalSectionRawMutex, RefCell<Prof>> =
    Mutex::new(RefCell::new(Prof { total: 0, sleep: 0, dropped: 0, hist: BTreeMap::new() }));

fn prof_sample(pc: Option<u32>) {
    PROF.lock(|p| {
        let mut p = p.borrow_mut();
        p.total += 1;
        match pc {
            None => p.sleep += 1,
            Some(pc) => {
                let full = p.hist.len() >= PROF_MAX_PCS;
                match p.hist.get_mut(&pc) {
                    Some(n) => *n += 1,
                    None if !full => {
                        p.hist.insert(pc, 1);
                    }
                    None => p.dropped += 1,
                }
            }
        }
    });
}

pub fn prof_reset() {
    PROF.lock(|p| {
        let mut p = p.borrow_mut();
        p.total = 0;
        p.sleep = 0;
        p.dropped = 0;
        p.hist.clear();
    });
}

/// Start / stop DWT PC sampling into the SWO stream. Returns samples per second.
pub fn prof_enable(t: &mut Target<'_>, on: bool) -> Result<u32, SwdError> {
    if on && BAUD.load(Ordering::Relaxed) == 0 {
        return Err(SwdError::Target("turn SWO on first"));
    }
    if !t.attached {
        t.swd.connect()?;
    }
    let ctrl = t.swd.read32(DWT_CTRL)?;
    // CYCCNTENA bit 0, POSTPRESET bits 1..4, CYCTAP bit 9, PCSAMPLENA bit 12.
    let mut v = ctrl & !(0xF << 1 | 1 << 9 | 1 << 12);
    let mut rate = 0;
    if on {
        let cpu = CPU_HZ.load(Ordering::Relaxed).max(1);
        // About 1000 samples/s; the hardware sample period is 1024 * (POSTPRESET + 1) cycles.
        let pre = (cpu / 1024 / 1000).saturating_sub(1).min(15);
        rate = cpu / 1024 / (pre + 1);
        v |= 1 | pre << 1 | 1 << 9 | 1 << 12;
        // Make sure the ITM forwards DWT packets (TXENA / DWTENA, bit 3).
        t.swd.write32(ITM_LAR, 0xC5AC_CE55)?;
        let tcr = t.swd.read32(ITM_TCR)?;
        t.swd.write32(ITM_TCR, tcr | 1 << 3)?;
    }
    t.swd.write32(DWT_CTRL, v)?;
    PROF_ON.store(on, Ordering::Relaxed);
    Ok(rate)
}

/// JSON: totals plus the most frequent PCs (the page maps them to functions).
pub fn prof_json() -> alloc::string::String {
    use core::fmt::Write as _;
    PROF.lock(|p| {
        let p = p.borrow();
        let mut top: alloc::vec::Vec<(u32, u32)> = p.hist.iter().map(|(&a, &n)| (a, n)).collect();
        top.sort_unstable_by(|a, b| b.1.cmp(&a.1));
        top.truncate(1500);
        let mut s = alloc::format!(
            "{{\"on\":{},\"total\":{},\"sleep\":{},\"dropped\":{},\"distinct\":{},\"pcs\":[",
            PROF_ON.load(Ordering::Relaxed),
            p.total,
            p.sleep,
            p.dropped,
            p.hist.len()
        );
        for (i, (a, n)) in top.iter().enumerate() {
            let _ = write!(s, "{}[{},{}]", if i > 0 { "," } else { "" }, a, n);
        }
        s.push_str("]}");
        s
    })
}

/// Raw bytes received on the SWO pin since boot.
pub static RX_BYTES: AtomicU32 = AtomicU32::new(0);
/// UART receive errors (framing, overflow, break) since boot.
pub static RX_ERRORS: AtomicU32 = AtomicU32::new(0);

/// ESP32-S3 GPIO input register (bit n = level of GPIO n).
const GPIO_IN_REG: *const u32 = 0x6000_403C as *const u32;
pub const PIN: u32 = 16;

/// Sample the SWO pin: (fraction high out of 1000 reads, edges seen).
pub fn pin_sample() -> (u32, u32) {
    let mut high = 0;
    let mut edges = 0;
    let mut last = None;
    for _ in 0..1000 {
        let v = unsafe { GPIO_IN_REG.read_volatile() } >> PIN & 1;
        high += v;
        if last.is_some_and(|l| l != v) {
            edges += 1;
        }
        last = Some(v);
    }
    (high, edges)
}

/// Human-readable listener status for `monitor swo`.
pub fn status() -> alloc::string::String {
    let (high, edges) = pin_sample();
    alloc::format!(
        "SWO listener: {} baud{}; rx {} bytes, {} rx errors, {} junk bytes; GPIO{} high {}/1000 samples, {} edges\n",
        BAUD.load(Ordering::Relaxed),
        if BAUD.load(Ordering::Relaxed) == 0 { " (off)" } else { "" },
        RX_BYTES.load(Ordering::Relaxed),
        RX_ERRORS.load(Ordering::Relaxed),
        JUNK.load(Ordering::Relaxed),
        PIN,
        high,
        edges
    )
}

/// JSON status for GET /api/swo.
pub fn status_json() -> alloc::string::String {
    let (high, edges) = pin_sample();
    alloc::format!(
        "{{\"baud\":{},\"rx_bytes\":{},\"rx_errors\":{},\"junk\":{},\"pin_high\":{},\"pin_edges\":{}}}",
        BAUD.load(Ordering::Relaxed),
        RX_BYTES.load(Ordering::Relaxed),
        RX_ERRORS.load(Ordering::Relaxed),
        JUNK.load(Ordering::Relaxed),
        high,
        edges
    )
}

/// Configure the target so stimulus port writes come out of SWO as NRZ at `baud`.
/// Returns the baud rate the target really emits (integer prescaler).
pub fn enable(t: &mut Target<'_>, cpu_hz: u32, baud: u32) -> Result<u32, SwdError> {
    if !t.attached {
        t.swd.connect()?;
    }
    if t.is_v6m() {
        return Err(SwdError::Target("Cortex-M0/M0+ has no ITM, SWO is unavailable"));
    }
    if baud == 0 || cpu_hz < baud {
        return Err(SwdError::Target("need cpu_hz >= baud > 0"));
    }
    let presc = cpu_hz / baud;
    let actual = cpu_hz / presc;
    CPU_HZ.store(cpu_hz, Ordering::Relaxed);
    // Trace clock on, then the vendor pin mux.
    let demcr = t.swd.read32(DEMCR)?;
    t.swd.write32(DEMCR, demcr | 1 << 24)?;
    match t.family() {
        Some(Family::F1 | Family::F4 | Family::G4 | Family::L0) => {
            // TRACE_IOEN=1, TRACE_MODE=00 (asynchronous SWO on PB3).
            let cr = t.swd.read32(STM32_DBGMCU_CR)?;
            t.swd.write32(STM32_DBGMCU_CR, cr & !(3 << 6) | 1 << 5)?;
        }
        _ => {} // other vendors route SWO without a mux bit, or we do not know it
    }
    // TPIU: 1-bit port, NRZ, no formatter, prescaler.
    t.swd.write32(TPIU_CSPSR, 1)?;
    t.swd.write32(TPIU_ACPR, presc - 1)?;
    t.swd.write32(TPIU_SPPR, 2)?;
    t.swd.write32(TPIU_FFCR, 0x100)?;
    // ITM: unlock, all 32 stimulus ports, unprivileged access, bus ID 1.
    t.swd.write32(ITM_LAR, 0xC5AC_CE55)?;
    // ITMENA, DWTENA (forward DWT packets for the profiler), SWOENA, bus ID 1.
    t.swd.write32(ITM_TCR, 1 << 16 | 1 << 4 | 1 << 3 | 1)?;
    t.swd.write32(ITM_TPR, 0)?;
    t.swd.write32(ITM_TER, 0xFFFF_FFFF)?;
    BAUD.store(baud, Ordering::Relaxed);
    crate::term::SWO_BAUD.signal(baud);
    Ok(actual)
}

/// Stop ITM output on the target and the probe UART listener.
pub fn disable(t: &mut Target<'_>) -> Result<(), SwdError> {
    BAUD.store(0, Ordering::Relaxed);
    crate::term::SWO_BAUD.signal(0);
    if !t.attached {
        t.swd.connect()?;
    }
    t.swd.write32(ITM_LAR, 0xC5AC_CE55)?;
    t.swd.write32(ITM_TER, 0)?;
    t.swd.write32(ITM_TCR, 0)
}

/// Incremental ITM packet decoder (ARMv7-M ARM, appendix "Debug ITM and DWT packet protocol").
#[derive(Default)]
pub struct ItmDecoder {
    state: State,
}

#[derive(Default, Clone, Copy)]
enum State {
    #[default]
    Header,
    /// Payload of a source packet: port (or DWT discriminator), hardware
    /// source, payload size, bytes left, value collected so far.
    Payload { port: u8, hw: bool, size: u8, left: u8, val: u32 },
    /// Continuation bytes (timestamps, extension): skip while bit 7 is set.
    Continue,
    /// Inside a synchronisation packet: zeros until 0x80.
    Sync,
}

impl ItmDecoder {
    /// Feed received bytes; text from stimulus port 0 goes to `out`, other
    /// software ports are rendered as `[p:xx]` so they stay distinguishable.
    pub fn feed(&mut self, data: &[u8], out: &mut alloc::vec::Vec<u8>) {
        for &b in data {
            self.state = match self.state {
                State::Header => match b {
                    0x00 => State::Sync,
                    0x70 => {
                        out.extend_from_slice(b"[ITM overflow]");
                        State::Header
                    }
                    _ if b & 3 != 0 => {
                        let left = match b & 3 {
                            1 => 1,
                            2 => 2,
                            _ => 4,
                        };
                        let port = b >> 3;
                        let hw = b & 4 != 0;
                        if !hw && port != 0 {
                            push_fmt(out, format_args!("[{}:", port));
                        }
                        State::Payload { port, hw, size: left, left, val: 0 }
                    }
                    // Local / global timestamp, extension: continuation while bit 7 set.
                    _ if b & 0x80 != 0 => State::Continue,
                    // Single-byte timestamp or reserved header: nothing to do.
                    _ if b & 0x0F == 0 || b & 0x0B == 0x08 => State::Header,
                    _ => {
                        JUNK.fetch_add(1, Ordering::Relaxed);
                        State::Header
                    }
                },
                State::Payload { port, hw, size, left, val } => {
                    let val = val | (b as u32) << (8 * (size - left) as u32);
                    if hw && port == 2 && left == 1 {
                        // DWT periodic PC sample: 4-byte PC, or 1 byte = core asleep.
                        prof_sample(if size == 4 { Some(val) } else { None });
                    }
                    if !hw && port == 0 {
                        out.push(b);
                    } else if !hw {
                        push_fmt(out, format_args!("{:02x}", b));
                        if left == 1 {
                            out.push(b']');
                        }
                    }
                    if left > 1 { State::Payload { port, hw, size, left: left - 1, val } } else { State::Header }
                }
                State::Continue => {
                    if b & 0x80 != 0 { State::Continue } else { State::Header }
                }
                State::Sync => match b {
                    0x00 => State::Sync,
                    0x80 => State::Header,
                    _ => {
                        JUNK.fetch_add(1, Ordering::Relaxed);
                        State::Header
                    }
                },
            };
        }
    }
}

fn push_fmt(out: &mut alloc::vec::Vec<u8>, args: core::fmt::Arguments<'_>) {
    struct Sink<'a>(&'a mut alloc::vec::Vec<u8>);
    impl core::fmt::Write for Sink<'_> {
        fn write_str(&mut self, s: &str) -> core::fmt::Result {
            self.0.extend_from_slice(s.as_bytes());
            Ok(())
        }
    }
    let _ = core::fmt::Write::write_fmt(&mut Sink(out), args);
}
