//! Target console: UART bridge buffers and SEGGER RTT over SWD.

use alloc::vec::Vec;
use core::cell::{Cell, RefCell};
use core::sync::atomic::{AtomicBool, AtomicU8, Ordering};

use embassy_sync::blocking_mutex::Mutex;
use embassy_sync::blocking_mutex::raw::CriticalSectionRawMutex;
use embassy_sync::pipe::Pipe;
use embassy_sync::signal::Signal;

use crate::gdb::Target;
use crate::swd::SwdError;

const RING: usize = 8192;

/// Byte ring with a running sequence number so several readers (web page,
/// TCP bridge) can each continue from where they left off.
pub struct Ring {
    buf: [u8; RING],
    total: u32,
}

impl Ring {
    const fn new() -> Self {
        Self { buf: [0; RING], total: 0 }
    }

    fn push(&mut self, data: &[u8]) {
        for &b in data {
            self.buf[self.total as usize % RING] = b;
            self.total = self.total.wrapping_add(1);
        }
    }

    /// Bytes after `since` (clamped to what is still buffered); returns the next sequence.
    fn since(&self, since: u32, out: &mut Vec<u8>, max: usize) -> u32 {
        let oldest = self.total.saturating_sub(RING as u32);
        let mut s = since.clamp(oldest, self.total);
        while s != self.total && out.len() < max {
            out.push(self.buf[s as usize % RING]);
            s = s.wrapping_add(1);
        }
        s
    }
}

pub struct Channel {
    ring: Mutex<CriticalSectionRawMutex, RefCell<Ring>>,
    /// Raised on every push (TCP bridge waits on it).
    pub new_data: Signal<CriticalSectionRawMutex, ()>,
}

impl Channel {
    const fn new() -> Self {
        Self { ring: Mutex::new(RefCell::new(Ring::new())), new_data: Signal::new() }
    }

    pub fn push(&self, data: &[u8]) {
        if data.is_empty() {
            return;
        }
        self.ring.lock(|r| r.borrow_mut().push(data));
        self.new_data.signal(());
    }

    pub fn since(&self, since: u32, out: &mut Vec<u8>, max: usize) -> u32 {
        self.ring.lock(|r| r.borrow().since(since, out, max))
    }

    pub fn head(&self) -> u32 {
        self.ring.lock(|r| r.borrow().total)
    }
}

pub static UART: Channel = Channel::new();
pub static RTT: Channel = Channel::new();
pub static SWO: Channel = Channel::new();
/// SWO listener baud rate requested by the web page / monitor (0 = stop listening).
pub static SWO_BAUD: Signal<CriticalSectionRawMutex, u32> = Signal::new();
/// Bytes to send to the target's UART RX.
pub static UART_TX: Pipe<CriticalSectionRawMutex, 1024> = Pipe::new();
/// New UART baud rate requested from the web page.
pub static UART_BAUD: Signal<CriticalSectionRawMutex, u32> = Signal::new();

/// Target UART line settings (RFC 2217 encoding: parity 1 none / 2 odd /
/// 3 even, stop 1 / 2 / 3 = 1.5).
#[derive(Clone, Copy, Debug, PartialEq, Eq)]
pub struct Line {
    pub baud: u32,
    pub data_bits: u8,
    pub parity: u8,
    pub stop: u8,
}

/// Line settings currently applied to the UART.
pub static LINE: Mutex<CriticalSectionRawMutex, Cell<Line>> =
    Mutex::new(Cell::new(Line { baud: 115_200, data_bits: 8, parity: 1, stop: 1 }));
/// Full line change requested (RFC 2217 client).
pub static UART_LINE: Signal<CriticalSectionRawMutex, Line> = Signal::new();

pub fn line() -> Line {
    LINE.lock(|c| c.get())
}

/// Network COM port DTR/RTS mode (see `Settings::com_ctl`).
pub static COM_CTL: AtomicU8 = AtomicU8::new(0);
pub const COM_CTL_OFF: u8 = 0;
pub const COM_CTL_STM32: u8 = 1;
pub const COM_CTL_ARDUINO: u8 = 2;

/// Target BOOT0 (ESP GPIO7): released = Hi-Z (the board's own pull-down
/// wins), asserted = driven high.
pub static BOOT0: Mutex<CriticalSectionRawMutex, RefCell<Option<esp_hal::gpio::Flex<'static>>>> =
    Mutex::new(RefCell::new(None));

pub fn set_boot0(high: bool) {
    BOOT0.lock(|b| {
        if let Some(pin) = b.borrow_mut().as_mut() {
            if high {
                pin.set_high();
                pin.set_output_enable(true);
            } else {
                pin.set_output_enable(false);
            }
        }
    });
}
/// Bytes to send to RTT down-channel 0.
pub static RTT_TX: Mutex<CriticalSectionRawMutex, RefCell<Vec<u8>>> = Mutex::new(RefCell::new(Vec::new()));
pub static RTT_ON: AtomicBool = AtomicBool::new(false);

// ---------------------------------------------------------------- RTT

const RTT_ID: &[u8; 16] = b"SEGGER RTT\0\0\0\0\0\0";
const RAM_BASE: u32 = 0x2000_0000;
const SCAN_MAX: u32 = 128 * 1024;

#[derive(Default)]
pub struct RttState {
    cb: Option<u32>,
    up0: u32,
    down0: Option<u32>,
}

impl RttState {
    pub fn reset(&mut self) {
        self.cb = None;
    }

    pub fn found(&self) -> Option<u32> {
        self.cb
    }
}

fn find_cb(t: &mut Target<'_>) -> Result<Option<u32>, SwdError> {
    let mut buf = [0u8; 1024 + 16];
    let mut addr = RAM_BASE;
    while addr < RAM_BASE + SCAN_MAX {
        // Overlap chunks by 16 bytes so an ID on a boundary is still found.
        if t.swd.read_mem(addr, &mut buf).is_err() {
            break; // end of RAM
        }
        if let Some(i) = buf.windows(16).position(|w| w == RTT_ID) {
            return Ok(Some(addr + i as u32));
        }
        addr += 1024;
    }
    Ok(None)
}

fn rd32(t: &mut Target<'_>, a: u32) -> Result<u32, SwdError> {
    t.swd.read32(a)
}

/// One RTT poll: pull up-channel 0 into [`RTT`], push pending host bytes to down-channel 0.
pub fn rtt_poll(t: &mut Target<'_>, st: &mut RttState) -> Result<(), SwdError> {
    if st.cb.is_none() {
        t.swd.connect()?;
        let Some(cb) = find_cb(t)? else { return Err(SwdError::Target("no RTT control block in RAM")) };
        let max_up = rd32(t, cb + 16)?;
        let max_down = rd32(t, cb + 20)?;
        if max_up == 0 || max_up > 16 || max_down > 16 {
            return Err(SwdError::Target("RTT control block looks invalid"));
        }
        st.up0 = cb + 24;
        st.down0 = (max_down > 0).then_some(cb + 24 + 24 * max_up);
        st.cb = Some(cb);
        RTT.push(b"\r\n[wbmp: RTT connected]\r\n");
    }
    // Up channel: { name, buffer, size, wr, rd, flags }
    let d = st.up0;
    let (buf, size, wr, rd) = (rd32(t, d + 4)?, rd32(t, d + 8)?, rd32(t, d + 12)?, rd32(t, d + 16)?);
    if size == 0 || size > 64 * 1024 || wr >= size || rd >= size {
        st.cb = None;
        return Err(SwdError::Target("RTT buffer descriptor changed"));
    }
    if wr != rd {
        let mut data = Vec::new();
        let end = if wr > rd { wr } else { size };
        data.resize((end - rd) as usize, 0);
        t.swd.read_mem(buf + rd, &mut data)?;
        if wr < rd && wr > 0 {
            let mut tail = alloc::vec![0u8; wr as usize];
            t.swd.read_mem(buf, &mut tail)?;
            data.extend_from_slice(&tail);
        }
        t.swd.write32(d + 16, wr)?;
        RTT.push(&data);
    }
    // Down channel 0.
    let pending = RTT_TX.lock(|p| core::mem::take(&mut *p.borrow_mut()));
    if let (Some(dd), false) = (st.down0, pending.is_empty()) {
        let (buf, size, mut wr, rd) = (rd32(t, dd + 4)?, rd32(t, dd + 8)?, rd32(t, dd + 12)?, rd32(t, dd + 16)?);
        if size > 0 && size <= 64 * 1024 {
            for &b in &pending {
                let next = (wr + 1) % size;
                if next == rd {
                    break; // target buffer full: drop the rest
                }
                t.swd.write8(buf + wr, b)?;
                wr = next;
            }
            t.swd.write32(dd + 12, wr)?;
        }
    }
    Ok(())
}

pub fn rtt_enabled() -> bool {
    RTT_ON.load(Ordering::Relaxed)
}
