//! GDB remote serial protocol server (Black Magic Probe style: the probe
//! itself speaks GDB, so the host needs no OpenOCD).

use alloc::format;
use alloc::string::String;
use alloc::vec;
use alloc::vec::Vec;
use core::fmt::Write as _;

use embassy_futures::select::{Either, select};
use embassy_net::tcp::TcpSocket;
use embassy_time::{Duration, Timer};
use embedded_io_async::Write as _;
use log::{info, warn};

use crate::cortexm::{CortexM, NUM_REGS};
use crate::stm32::{self, Chip};
use crate::swd::{Swd, SwdError};

pub const PACKET_SIZE: usize = 0x4000;

const TARGET_XML: &str = concat!(
    "<?xml version=\"1.0\"?><!DOCTYPE target SYSTEM \"gdb-target.dtd\"><target>",
    "<architecture>arm</architecture><feature name=\"org.gnu.gdb.arm.m-profile\">",
    "<reg name=\"r0\" bitsize=\"32\"/><reg name=\"r1\" bitsize=\"32\"/><reg name=\"r2\" bitsize=\"32\"/>",
    "<reg name=\"r3\" bitsize=\"32\"/><reg name=\"r4\" bitsize=\"32\"/><reg name=\"r5\" bitsize=\"32\"/>",
    "<reg name=\"r6\" bitsize=\"32\"/><reg name=\"r7\" bitsize=\"32\"/><reg name=\"r8\" bitsize=\"32\"/>",
    "<reg name=\"r9\" bitsize=\"32\"/><reg name=\"r10\" bitsize=\"32\"/><reg name=\"r11\" bitsize=\"32\"/>",
    "<reg name=\"r12\" bitsize=\"32\"/><reg name=\"sp\" bitsize=\"32\" type=\"data_ptr\"/>",
    "<reg name=\"lr\" bitsize=\"32\"/><reg name=\"pc\" bitsize=\"32\" type=\"code_ptr\"/>",
    "<reg name=\"xpsr\" bitsize=\"32\"/></feature>",
    "<feature name=\"org.gnu.gdb.arm.m-system\">",
    "<reg name=\"msp\" bitsize=\"32\" type=\"data_ptr\"/><reg name=\"psp\" bitsize=\"32\" type=\"data_ptr\"/>",
    "</feature><feature name=\"org.wbmp.special\">",
    "<reg name=\"special\" bitsize=\"32\" group=\"system\"/></feature></target>",
);

const HELP: &str = "wbmp monitor commands:\n\
  scan            reconnect SWD and attach\n\
  connect_rst     attach under NRST (target stuck in sleep / SWD pins remapped)\n\
  info            show target information\n\
  reset [halt]    system reset, run (or stay halted)\n\
  hard_reset      pulse NRST\n\
  halt | go       stop / resume the core\n\
  erase_mass      erase the whole flash\n\
  swap            exchange SWCLK/SWDIO pins (crossed wires)\n\
  vref            target power check (GPIO21 = target 3V3)\n\
  drive [0-3]     SWCLK/SWDIO drive strength (0 = 5 mA, default; higher rings on wires)\n\
  speed [n]       SWD delay loops per half-clock (0 = fastest), shows clock\n\
  raw | pads      SWD diagnostics: raw IDCODE bits / pin readback\n\
  esp_regs        dump ESP USB/IO_MUX registers of the SWD pins\n\
  swo [<baud> <cpu_hz> | off]   ITM trace from the SWO pin (PB3 -> GPIO16); no args = status\n\
  reboot          restart the probe\n";

pub struct Target<'d> {
    pub swd: Swd<'d>,
    core: CortexM,
    chip: Option<Chip>,
    pub attached: bool,
    pend_addr: u32,
    pend: Vec<u8>,
}

impl<'d> Target<'d> {
    pub fn new(swd: Swd<'d>) -> Self {
        Self { swd, core: CortexM::new(), chip: None, attached: false, pend_addr: 0, pend: Vec::new() }
    }

    /// Attach (halts the core). If plain SWD fails but the target is powered,
    /// retry under NRST: firmware that remaps PA13/PA14 at start-up cannot
    /// lock us out while it is held in reset.
    pub fn attach(&mut self) -> Result<(), SwdError> {
        let first = self.attach_once();
        if first.is_err() && self.swd.targetsel.is_some() {
            self.swd.targetsel = None;
            if self.attach_once().is_ok() {
                return Ok(());
            }
        }
        if first.is_err() && self.swd.target_powered() && self.swd.targetsel.is_none() {
            if self.swd.connect_multidrop(crate::vendors::RP2040_TARGETSEL).is_ok() && self.attach_once().is_ok() {
                return Ok(());
            }
            self.swd.targetsel = None;
        }
        match first {
            Err(e) if self.swd.target_powered() => {
                warn!("attach failed ({:?}), retrying under reset", e);
                self.connect_under_reset().map_err(|_| e)
            }
            r => r,
        }
    }

    fn attach_once(&mut self) -> Result<(), SwdError> {
        self.attached = false;
        self.swd.connect()?;
        self.core.attach(&mut self.swd)?;
        self.chip = stm32::identify_any(&mut self.swd, &mut self.core)?;
        if self.chip.is_none() && self.core.is_v6m() {
            // DBGMCU clock gate on G0 (RCC_APBENR1.DBGEN) / F0 (RCC_APB2ENR.DBGMCUEN).
            let _ = self.set_bits(0x4002_103C, 1 << 27);
            let _ = self.set_bits(0x4002_1018, 1 << 22);
            self.chip = stm32::identify(&mut self.swd, true)?;
        }
        self.attached = true;
        Ok(())
    }

    fn set_bits(&mut self, addr: u32, bits: u32) -> Result<(), SwdError> {
        let v = self.swd.read32(addr)?;
        self.swd.write32(addr, v | bits)
    }

    pub fn is_v6m(&self) -> bool {
        self.core.is_v6m()
    }

    pub fn family(&self) -> Option<stm32::Family> {
        self.chip.as_ref().map(|c| c.family)
    }

    pub fn ensure_attached(&mut self) -> Result<(), SwdError> {
        if !self.attached { self.attach() } else { Ok(()) }
    }

    pub fn describe(&self) -> String {
        let mut s = String::new();
        let _ = writeln!(s, "Target power (VTref): {}", if self.swd.target_powered() { "OK" } else { "ABSENT" });
        let _ = writeln!(s, "DP IDCODE 0x{:08x}, AP IDR 0x{:08x}", self.swd.dp_idcode, self.swd.ap_idr);
        let _ = writeln!(
            s,
            "Core: {} (CPUID 0x{:08x}), {} HW breakpoints, {} watchpoints",
            self.core.core_name(),
            self.core.cpuid,
            self.core.hw_breakpoints(),
            self.core.hw_watchpoints()
        );
        match &self.chip {
            Some(c) if c.family == stm32::Family::NoFlash => {
                let _ = writeln!(s, "Chip: {} (dev 0x{:03x}) - flash programming not supported", c.name, c.dev_id);
            }
            Some(c) => {
                let _ = writeln!(s, "Chip: {} (dev 0x{:03x}), flash {} KiB, {} blocks", c.name, c.dev_id, c.flash_kb, c.blocks.len());
            }
            None => {
                let _ = writeln!(s, "Chip: unknown (not an STM32 this probe knows)");
            }
        }
        s
    }

    /// Identify the target without halting it (for status displays).
    pub fn identify(&mut self) -> Result<(), SwdError> {
        self.attached = false;
        if let Err(e) = self.swd.connect() {
            if self.swd.targetsel.is_some() {
                self.swd.targetsel = None;
                self.swd.connect()?;
            } else if self.swd.connect_multidrop(crate::vendors::RP2040_TARGETSEL).is_err() {
                return Err(e);
            }
        }
        self.core.cpuid = self.swd.read32(crate::cortexm::CPUID)?;
        self.chip = stm32::identify_any(&mut self.swd, &mut self.core)?;
        Ok(())
    }

    /// Halt the core and get ready for flash programming.
    pub fn prepare_flash(&mut self) -> Result<(), SwdError> {
        self.attach()?;
        match &self.chip {
            Some(c) if c.family != stm32::Family::NoFlash => Ok(()),
            Some(_) => Err(SwdError::Target("flash programming not supported for this chip")),
            None => Err(SwdError::Target("unknown chip")),
        }
    }

    pub fn finish_flash(&mut self) -> Result<(), SwdError> {
        self.flash_flush()?;
        match &self.chip {
            Some(chip) => stm32::lock(&mut self.swd, chip),
            None => Ok(()),
        }
    }

    /// System reset and let the target run free (debug disabled).
    pub fn reset_run(&mut self) -> Result<(), SwdError> {
        self.ensure_attached()?;
        self.core.reset(&mut self.swd, false)?;
        self.core.detach(&mut self.swd)?;
        self.attached = false;
        Ok(())
    }

    pub fn mass_erase(&mut self) -> Result<(), SwdError> {
        self.prepare_flash()?;
        let chip = self.chip.as_ref().unwrap();
        stm32::mass_erase(&mut self.swd, &mut self.core, chip)?;
        stm32::lock(&mut self.swd, chip)
    }

    pub fn flash_range(&self) -> Option<(u32, u32)> {
        self.chip.as_ref().filter(|c| c.family != stm32::Family::NoFlash).map(|c| (c.flash_start(), c.flash_end()))
    }

    pub fn apply_swd_settings(&mut self, delay: u32, drive: u8, swap: bool) {
        self.swd.half_period = delay;
        self.swd.set_drive(drive);
        if self.swd.swapped != swap {
            self.swd.swap_pins();
        }
    }

    pub fn family_name(&self) -> &'static str {
        match self.chip.as_ref().map(|c| c.family) {
            Some(stm32::Family::F1) => "F1",
            Some(stm32::Family::F4) => "F4",
            Some(stm32::Family::G4) => "G4",
            Some(stm32::Family::L0) => "L0",
            Some(stm32::Family::H7) => "H7",
            Some(stm32::Family::U5) => "U5",
            Some(stm32::Family::H5) => "H5",
            Some(stm32::Family::Nrf) => "nRF",
            Some(stm32::Family::SamD21) => "SAMD21",
            Some(stm32::Family::SamD51) => "SAMD51",
            Some(stm32::Family::Kinetis) => "Kinetis",
            Some(stm32::Family::Lpc) => "LPC",
            Some(stm32::Family::Rp2040) => "RP2040",
            Some(stm32::Family::Tm4c) => "TM4C",
            _ => "none",
        }
    }

    /// Option bytes as JSON: stored block (0x1FFFF800, 16 bytes), the values
    /// currently loaded (FLASH_OBR / FLASH_WRPR) and the RDP level-0 key.
    pub fn option_bytes_json(&mut self) -> Result<String, SwdError> {
        self.identify()?;
        let Some(chip) = self.chip.as_ref() else { return Err(SwdError::Target("unknown chip")) };
        if chip.family != stm32::Family::F1 {
            return Err(SwdError::Target("option bytes are only supported for F0/F1/F3 here"));
        }
        let (regs, key, kb) = (chip.regs, stm32::rdp_key(chip), chip.flash_kb);
        let mut stored = [0u8; 16];
        self.swd.read_mem(stm32::OB_BASE, &mut stored)?;
        let obr = self.swd.read32(regs + 0x1C)?;
        let wrpr = self.swd.read32(regs + 0x20)?;
        let mut hex = String::new();
        for b in stored {
            let _ = write!(hex, "{:02x}", b);
        }
        Ok(format!(
            "{{\"ok\":true,\"stored\":\"{}\",\"obr\":{},\"wrpr\":{},\"rdp_key\":{},\"flash_kb\":{}}}",
            hex, obr, wrpr, key, kb
        ))
    }

    pub fn option_bytes_write(&mut self, bytes: &[u8; 8]) -> Result<(), SwdError> {
        self.prepare_flash()?;
        let chip = self.chip.as_ref().unwrap();
        stm32::option_bytes_write(&mut self.swd, chip, bytes)?;
        // Option bytes are (re)loaded on reset: pulse NRST if wired, then SYSRESETREQ.
        self.swd.set_nrst(true);
        esp_hal::delay::Delay::new().delay_millis(20);
        self.swd.set_nrst(false);
        esp_hal::delay::Delay::new().delay_millis(20);
        self.attached = false;
        self.reset_run()
    }

    /// Write to RAM / peripherals while the target runs (refuses flash and option bytes).
    pub fn write_live(&mut self, addr: u32, data: &[u8]) -> Result<(), SwdError> {
        self.identify()?;
        let end = addr as u64 + data.len() as u64;
        if let Some((lo, hi)) = self.flash_range() {
            if addr < hi && end > lo as u64 {
                return Err(SwdError::Target("that is flash: use the flash upload"));
            }
        }
        if addr < stm32::OB_BASE + 16 && end > stm32::OB_BASE as u64 {
            return Err(SwdError::Target("that is the option byte block: use the option bytes editor"));
        }
        self.swd.write_mem(addr, data)
    }

    /// Core state for the web debugger. Registers only while halted; when the
    /// core sits in an exception handler also the stacked frame and the fault
    /// status registers (CFSR/HFSR/MMFAR/BFAR, v7-M only).
    pub fn dbg_state_json(&mut self) -> String {
        if !self.attached {
            return String::from("{\"attached\":false}");
        }
        let dhcsr = match self.core.dhcsr(&mut self.swd) {
            Ok(v) => v,
            Err(e) => {
                self.attached = false;
                return format!("{{\"attached\":false,\"error\":\"{}\"}}", json_escape(&format!("{:?}", e)));
            }
        };
        let halted = dhcsr & 1 << 17 != 0;
        let lockup = dhcsr & 1 << 19 != 0;
        let mut s = format!("{{\"attached\":true,\"halted\":{},\"lockup\":{}", halted, lockup);
        let bps: Vec<String> = self.core.breakpoints().iter().map(|a| format!("{}", a)).collect();
        let _ = write!(s, ",\"bps\":[{}]", bps.join(","));
        if halted {
            let mut regs = [0u32; NUM_REGS];
            let mut ok = true;
            for (n, r) in regs.iter_mut().enumerate() {
                match self.core.read_reg(&mut self.swd, n) {
                    Ok(v) => *r = v,
                    Err(_) => ok = false,
                }
            }
            if ok {
                let list: Vec<String> = regs.iter().map(|v| format!("{}", v)).collect();
                let _ = write!(s, ",\"regs\":[{}]", list.join(","));
                let ipsr = regs[16] & 0x1FF;
                if ipsr != 0 {
                    let (sp, frame, fr) = Self::locate_exception_frame(&mut self.swd, &regs);
                    let _ = write!(s, ",\"exc\":{},\"exc_sp\":{}", ipsr, sp);
                    if fr {
                        let f: Vec<String> = frame.iter().map(|v| format!("{}", v)).collect();
                        let _ = write!(s, ",\"frame\":[{}]", f.join(","));
                    }
                    if !self.core.is_v6m() {
                        let mut fsr = [0u32; 5];
                        if self.swd.read_block32(0xE000_ED28, &mut fsr).is_ok() {
                            // CFSR, HFSR, DFSR, MMFAR, BFAR
                            let _ = write!(
                                s,
                                ",\"cfsr\":{},\"hfsr\":{},\"mmfar\":{},\"bfar\":{}",
                                fsr[0], fsr[1], fsr[3], fsr[4]
                            );
                        }
                    }
                }
            }
        }
        s.push('}');
        s
    }

    /// Find the hardware exception frame (r0-r3, r12, lr, pc, xpsr) of the
    /// code interrupted by the exception the core is halted in.
    ///
    /// EXC_RETURN (in LR while the handler has not called anything, or pushed
    /// onto MSP by its prologue) tells which stack took the frame. On MSP the
    /// handler prologue may have pushed registers on top of the frame, so the
    /// frame is searched below each pushed EXC_RETURN copy and the first
    /// plausible one wins (Thumb bit set in xPSR, even pc in a code region).
    fn locate_exception_frame(swd: &mut Swd, regs: &[u32; NUM_REGS]) -> (u32, [u32; 8], bool) {
        let is_exc_return = |w: u32| w & 0xFFFF_FFE0 == 0xFFFF_FFE0;
        let plausible = |f: &[u32]| f[7] & 1 << 24 != 0 && f[6] & 1 == 0 && f[6] < 0x4000_0000;
        let lr = regs[14];
        let msp = regs[17] & !3;
        let psp = regs[18] & !3;
        // Read the MSP top in 8-word steps: the stack usually sits at the end
        // of RAM, so a long read may run past it and fault as a whole.
        let mut probe = [0u32; 24];
        let mut avail = 0;
        while avail < probe.len() && swd.read_block32(msp + 4 * avail as u32, &mut probe[avail..avail + 8]).is_ok() {
            avail += 8;
        }
        let probe = &probe[..avail];
        let msp_ok = avail >= 8;
        // Which stack holds the frame?
        let on_psp = if is_exc_return(lr) {
            lr & 4 != 0
        } else if msp_ok {
            probe.iter().find(|&&w| is_exc_return(w)).map_or(false, |&w| w & 4 != 0)
        } else {
            false
        };
        let mut frame = [0u32; 8];
        if on_psp {
            // Handler pushes go to MSP, so PSP points straight at the frame.
            let ok = swd.read_block32(psp, &mut frame).is_ok();
            return (psp, frame, ok);
        }
        if !msp_ok {
            return (msp, frame, false);
        }
        // Candidates: the stack top itself, then the word after every
        // EXC_RETURN copy the handler prologue pushed.
        let candidates = core::iter::once(0).chain((0..probe.len() - 8).filter(|&j| is_exc_return(probe[j])).map(|j| j + 1));
        for k in candidates {
            if k + 8 <= probe.len() && plausible(&probe[k..k + 8]) {
                frame.copy_from_slice(&probe[k..k + 8]);
                return (msp + 4 * k as u32, frame, true);
            }
        }
        frame.copy_from_slice(&probe[..8]);
        (msp, frame, true)
    }

    pub fn dbg_op(&mut self, op: &str) -> Result<(), SwdError> {
        match op {
            "attach" | "halt" => {
                if self.attached && self.core.dhcsr(&mut self.swd).is_ok() {
                    self.core.halt(&mut self.swd)
                } else {
                    self.attach()
                }
            }
            "step" => {
                self.ensure_attached()?;
                self.core.step(&mut self.swd)
            }
            "run" => {
                self.ensure_attached()?;
                self.core.resume(&mut self.swd)
            }
            "reset" => {
                self.ensure_attached()?;
                self.core.reset(&mut self.swd, true)
            }
            "detach" => {
                if self.attached {
                    let _ = self.core.detach(&mut self.swd);
                }
                self.attached = false;
                Ok(())
            }
            _ => Err(SwdError::Target("unknown debugger operation")),
        }
    }

    pub fn dbg_breakpoint(&mut self, addr: u32, on: bool) -> Result<bool, SwdError> {
        self.ensure_attached()?;
        if on {
            self.core.set_breakpoint(&mut self.swd, addr)
        } else {
            self.core.clear_breakpoint(&mut self.swd, addr).map(|_| true)
        }
    }

    pub fn info_json(&mut self) -> String {
        let power = self.swd.target_powered();
        let res = if power { self.identify() } else { Err(SwdError::Target("no target power")) };
        let mut s = format!("{{\"power\":{},\"connected\":{}", power, res.is_ok());
        match res {
            Ok(()) => {
                let _ = write!(s, ",\"idcode\":\"0x{:08x}\",\"core\":\"{}\"", self.swd.dp_idcode, self.core.core_name());
                match &self.chip {
                    Some(c) => {
                        let (start, end) = self.flash_range().unwrap_or((0, 0));
                        let _ = write!(
                            s,
                            ",\"chip\":\"{}\",\"dev\":\"0x{:03x}\",\"flash_kb\":{},\"flash_start\":{},\"flash_end\":{},\"supported\":{},\"family\":\"{}\"",
                            c.name, c.dev_id, c.flash_kb, start, end, c.family != stm32::Family::NoFlash, self.family_name()
                        );
                    }
                    None => s.push_str(",\"chip\":null,\"supported\":false"),
                }
            }
            Err(e) => {
                let _ = write!(s, ",\"error\":\"{}\"", json_escape(&format!("{:?}", e)));
            }
        }
        s.push('}');
        s
    }

    fn connect_under_reset(&mut self) -> Result<(), SwdError> {
        self.swd.set_nrst(true);
        esp_hal::delay::Delay::new().delay_millis(20);
        let r = (|| {
            self.swd.connect()?;
            // Halt on the reset vector once NRST is released.
            self.swd.write32(0xE000_EDFC, 1 << 24 | 1)?;
            self.swd.write32(0xE000_EDF0, 0xA05F_0003)
        })();
        self.swd.set_nrst(false);
        esp_hal::delay::Delay::new().delay_millis(20);
        r?;
        self.attach_once()
    }

    // ---- flash write buffering (GDB chunks are not unit-aligned) ----

    pub fn flash_write(&mut self, addr: u32, data: &[u8]) -> Result<(), SwdError> {
        let Some(chip) = &self.chip else { return Err(SwdError::Target("unknown chip")) };
        let unit = chip.write_unit() as u32;
        if !self.pend.is_empty() && self.pend_addr + self.pend.len() as u32 != addr {
            self.flash_flush()?;
        }
        if self.pend.is_empty() {
            self.pend_addr = addr & !(unit - 1);
            self.pend.resize((addr - self.pend_addr) as usize, 0xFF);
        }
        self.pend.extend_from_slice(data);
        let full = self.pend.len() / unit as usize * unit as usize;
        if full >= 8192 {
            let chip = self.chip.as_ref().unwrap();
            stm32::program(&mut self.swd, &mut self.core, chip, self.pend_addr, &self.pend[..full])?;
            self.pend.drain(..full);
            self.pend_addr += full as u32;
        }
        Ok(())
    }

    pub fn flash_flush(&mut self) -> Result<(), SwdError> {
        if self.pend.is_empty() {
            return Ok(());
        }
        let Some(chip) = &self.chip else { return Err(SwdError::Target("unknown chip")) };
        let unit = chip.write_unit();
        let len = self.pend.len().div_ceil(unit) * unit;
        self.pend.resize(len, 0xFF);
        let r = stm32::program(&mut self.swd, &mut self.core, chip, self.pend_addr, &self.pend);
        self.pend.clear();
        r
    }

    pub fn flash_erase(&mut self, addr: u32, len: u32) -> Result<(), SwdError> {
        let Some(chip) = &self.chip else { return Err(SwdError::Target("unknown chip")) };
        let end = addr + len;
        // Whole flash covered: one mass erase (~40 ms) instead of N page erases (~20 ms each).
        if let (Some(first), Some(last)) = (chip.blocks.first(), chip.blocks.last()) {
            if addr <= first.start && end >= last.start + last.size {
                stm32::mass_erase(&mut self.swd, &mut self.core, chip)?;
                return stm32::lock(&mut self.swd, chip);
            }
        }
        for i in 0..chip.blocks.len() {
            let b = chip.blocks[i];
            if b.start < end && b.start + b.size > addr {
                stm32::erase_block(&mut self.swd, &mut self.core, chip, i)?;
            }
        }
        Ok(())
    }

    pub fn crc32(&mut self, addr: u32, len: u32) -> Result<u32, SwdError> {
        let mut crc = 0xFFFF_FFFFu32;
        let mut buf = [0u8; 256];
        let mut a = addr;
        let end = addr + len;
        while a < end {
            let n = ((end - a) as usize).min(buf.len());
            self.swd.read_mem(a, &mut buf[..n])?;
            crc = crc32_update(crc, &buf[..n]);
            a += n as u32;
        }
        Ok(crc)
    }
}

/// GDB's qCRC flavour: CRC-32/MPEG-2 (poly 0x04C11DB7, MSB first, no final xor).
pub fn crc32_update(mut crc: u32, data: &[u8]) -> u32 {
    for &b in data {
        crc ^= (b as u32) << 24;
        for _ in 0..8 {
            crc = if crc & 0x8000_0000 != 0 { (crc << 1) ^ 0x04C1_1DB7 } else { crc << 1 };
        }
    }
    crc
}

// ---------------------------------------------------------------------------

enum Pkt {
    Data(Vec<u8>),
    Interrupt,
}

struct Conn<'a, 's> {
    sock: &'a mut TcpSocket<'s>,
    buf: [u8; 1536],
    pos: usize,
    len: usize,
    noack: bool,
}

#[derive(Debug)]
struct Closed;

impl<'a, 's> Conn<'a, 's> {
    async fn byte(&mut self) -> Result<u8, Closed> {
        if self.pos == self.len {
            let n = self.sock.read(&mut self.buf).await.map_err(|_| Closed)?;
            if n == 0 {
                return Err(Closed);
            }
            self.pos = 0;
            self.len = n;
        }
        self.pos += 1;
        Ok(self.buf[self.pos - 1])
    }

    async fn packet(&mut self) -> Result<Pkt, Closed> {
        loop {
            loop {
                match self.byte().await? {
                    0x03 => return Ok(Pkt::Interrupt),
                    b'$' => break,
                    _ => {} // '+', '-', noise
                }
            }
            let mut data = Vec::with_capacity(64);
            let mut sum: u8 = 0;
            loop {
                let c = self.byte().await?;
                if c == b'#' {
                    break;
                }
                sum = sum.wrapping_add(c);
                if c == b'}' {
                    let n = self.byte().await?;
                    sum = sum.wrapping_add(n);
                    data.push(n ^ 0x20);
                } else {
                    data.push(c);
                }
            }
            let h = self.byte().await?;
            let l = self.byte().await?;
            let ok = hexval(h).zip(hexval(l)).map(|(h, l)| h << 4 | l) == Some(sum);
            if !self.noack {
                self.sock.write_all(if ok { b"+" } else { b"-" }).await.map_err(|_| Closed)?;
            }
            if ok {
                return Ok(Pkt::Data(data));
            }
        }
    }

    async fn send(&mut self, payload: &[u8]) -> Result<(), Closed> {
        let mut frame = Vec::with_capacity(payload.len() + 4);
        frame.push(b'$');
        let mut sum: u8 = 0;
        for &b in payload {
            if matches!(b, b'#' | b'$' | b'}' | b'*') {
                frame.push(b'}');
                frame.push(b ^ 0x20);
                sum = sum.wrapping_add(b'}').wrapping_add(b ^ 0x20);
            } else {
                frame.push(b);
                sum = sum.wrapping_add(b);
            }
        }
        frame.push(b'#');
        frame.push(HEX[(sum >> 4) as usize]);
        frame.push(HEX[(sum & 0xF) as usize]);
        self.sock.write_all(&frame).await.map_err(|_| Closed)?;
        self.sock.flush().await.map_err(|_| Closed)
    }

    async fn send_str(&mut self, s: &str) -> Result<(), Closed> {
        self.send(s.as_bytes()).await
    }

    /// Console output for `monitor` commands.
    async fn console(&mut self, text: &str) -> Result<(), Closed> {
        for chunk in text.as_bytes().chunks(512) {
            let mut p = Vec::with_capacity(1 + chunk.len() * 2);
            p.push(b'O');
            push_hex(&mut p, chunk);
            self.send(&p).await?;
        }
        Ok(())
    }
}

const HEX: &[u8; 16] = b"0123456789abcdef";

pub fn json_escape(s: &str) -> String {
    s.replace('\\', "\\\\").replace('"', "\\\"")
}

fn hexval(c: u8) -> Option<u8> {
    match c {
        b'0'..=b'9' => Some(c - b'0'),
        b'a'..=b'f' => Some(c - b'a' + 10),
        b'A'..=b'F' => Some(c - b'A' + 10),
        _ => None,
    }
}

fn push_hex(out: &mut Vec<u8>, data: &[u8]) {
    for &b in data {
        out.push(HEX[(b >> 4) as usize]);
        out.push(HEX[(b & 0xF) as usize]);
    }
}

fn parse_hex(s: &[u8]) -> Option<u32> {
    if s.is_empty() || s.len() > 8 {
        return None;
    }
    s.iter().try_fold(0u32, |acc, &c| Some(acc << 4 | hexval(c)? as u32))
}

fn unhex(s: &[u8]) -> Option<Vec<u8>> {
    s.chunks(2).map(|p| Some(hexval(p[0])? << 4 | hexval(*p.get(1)?)?)).collect()
}

/// Split "addr,len" (terminated by `end` or end of slice).
fn addr_len(s: &[u8]) -> Option<(u32, u32)> {
    let comma = s.iter().position(|&c| c == b',')?;
    let end = s.iter().position(|&c| c == b':' || c == b';').unwrap_or(s.len());
    Some((parse_hex(&s[..comma])?, parse_hex(&s[comma + 1..end])?))
}

fn err(e: SwdError) -> String {
    warn!("target error: {:?}", e);
    String::from("E01")
}

fn xfer(doc: &str, args: &[u8]) -> Vec<u8> {
    let Some((off, len)) = addr_len(args) else { return b"E00".to_vec() };
    let d = doc.as_bytes();
    let off = (off as usize).min(d.len());
    let end = (off + len as usize).min(d.len());
    let mut v = Vec::with_capacity(end - off + 1);
    v.push(if end == d.len() { b'l' } else { b'm' });
    v.extend_from_slice(&d[off..end]);
    v
}

pub async fn serve(sock: &mut TcpSocket<'_>, t: &mut Target<'_>) {
    let mut c = Conn { sock, buf: [0; 1536], pos: 0, len: 0, noack: false };
    match t.attach() {
        Ok(()) => info!("attached:\n{}", t.describe()),
        Err(e) => warn!("attach failed: {:?}", e),
    }
    let _ = run(&mut c, t).await;
    // A client that drops the connection without `D` (closed GDB window, a
    // host-side port scan that only probes :2345) must not leave the target
    // halted with our breakpoints in it: detach and let it run, like BMP does.
    if t.attached {
        let _ = t.flash_flush();
        let _ = t.core.detach(&mut t.swd);
        t.attached = false;
        info!("gdb client disconnected: target detached and running");
    } else {
        info!("gdb client disconnected");
    }
}

async fn run(c: &mut Conn<'_, '_>, t: &mut Target<'_>) -> Result<(), Closed> {
    loop {
        let data = match c.packet().await? {
            Pkt::Interrupt => {
                let _ = t.core.halt(&mut t.swd);
                c.send_str("T02thread:1;").await?;
                continue;
            }
            Pkt::Data(d) => d,
        };
        if data.is_empty() {
            c.send(b"").await?;
            continue;
        }
        let cmd = data[0];
        let arg = &data[1..];
        match cmd {
            b'?' => {
                let _ = t.ensure_attached().and_then(|_| t.core.halt(&mut t.swd));
                c.send_str("T05thread:1;").await?;
            }
            b'!' => c.send_str("OK").await?,
            b'H' | b'T' => c.send_str("OK").await?,
            b'g' => {
                let mut out = Vec::with_capacity(NUM_REGS * 8);
                let mut e = None;
                for n in 0..NUM_REGS {
                    match t.core.read_reg(&mut t.swd, n) {
                        Ok(v) => push_hex(&mut out, &v.to_le_bytes()),
                        Err(x) => {
                            e = Some(x);
                            break;
                        }
                    }
                }
                match e {
                    None => c.send(&out).await?,
                    Some(x) => c.send_str(&err(x)).await?,
                }
            }
            b'G' => {
                let r = unhex(arg).ok_or(SwdError::Target("bad hex")).and_then(|b| {
                    for (n, w) in b.chunks(4).take(NUM_REGS).enumerate() {
                        if w.len() == 4 {
                            t.core.write_reg(&mut t.swd, n, u32::from_le_bytes(w.try_into().unwrap()))?;
                        }
                    }
                    Ok(())
                });
                c.send_str(&r.map(|_| String::from("OK")).unwrap_or_else(err)).await?;
            }
            b'p' => {
                let n = parse_hex(arg).unwrap_or(0xFFFF) as usize;
                if n >= NUM_REGS {
                    c.send_str("E00").await?;
                } else {
                    match t.core.read_reg(&mut t.swd, n) {
                        Ok(v) => {
                            let mut out = Vec::new();
                            push_hex(&mut out, &v.to_le_bytes());
                            c.send(&out).await?
                        }
                        Err(x) => c.send_str(&err(x)).await?,
                    }
                }
            }
            b'P' => {
                let eq = arg.iter().position(|&b| b == b'=').unwrap_or(arg.len());
                let n = parse_hex(&arg[..eq]).unwrap_or(0xFFFF) as usize;
                let v = unhex(arg.get(eq + 1..).unwrap_or(&[])).filter(|v| v.len() == 4);
                let r = match v {
                    Some(v) if n < NUM_REGS => {
                        t.core.write_reg(&mut t.swd, n, u32::from_le_bytes(v[..4].try_into().unwrap()))
                    }
                    _ => Err(SwdError::Target("bad register")),
                };
                c.send_str(&r.map(|_| String::from("OK")).unwrap_or_else(err)).await?;
            }
            b'm' => match addr_len(arg) {
                Some((a, l)) => {
                    let l = (l as usize).min(PACKET_SIZE / 2 - 8);
                    let mut buf = vec![0u8; l];
                    match t.swd.read_mem(a, &mut buf) {
                        Ok(()) => {
                            let mut out = Vec::with_capacity(l * 2);
                            push_hex(&mut out, &buf);
                            c.send(&out).await?
                        }
                        Err(x) => c.send_str(&err(x)).await?,
                    }
                }
                None => c.send_str("E00").await?,
            },
            b'M' | b'X' => {
                let colon = arg.iter().position(|&b| b == b':').unwrap_or(arg.len());
                let payload = arg.get(colon + 1..).unwrap_or(&[]);
                let bytes = if cmd == b'M' { unhex(payload) } else { Some(payload.to_vec()) };
                let r = match (addr_len(arg), bytes) {
                    (Some((a, _)), Some(b)) => t.swd.write_mem(a, &b),
                    _ => Err(SwdError::Target("bad packet")),
                };
                c.send_str(&r.map(|_| String::from("OK")).unwrap_or_else(err)).await?;
            }
            b'c' | b'C' | b's' | b'S' => {
                let step = cmd == b's' || cmd == b'S';
                if cmd == b'c' || cmd == b's' {
                    if let Some(pc) = parse_hex(arg) {
                        let _ = t.core.write_reg(&mut t.swd, 15, pc);
                    }
                }
                if step {
                    match t.core.step(&mut t.swd) {
                        Ok(()) => c.send_str("T05thread:1;").await?,
                        Err(x) => c.send_str(&err(x)).await?,
                    }
                } else {
                    if let Err(x) = t.core.resume(&mut t.swd) {
                        c.send_str(&err(x)).await?;
                        continue;
                    }
                    wait_halt(c, t).await?;
                }
            }
            b'Z' | b'z' => {
                // Z<type>,<addr>,<kind>
                let typ = arg.first().copied().unwrap_or(0);
                let addr = arg.get(2..).and_then(|s| {
                    let e = s.iter().position(|&b| b == b',').unwrap_or(s.len());
                    parse_hex(&s[..e])
                });
                match (typ, addr) {
                    (b'0' | b'1', Some(a)) => {
                        let r = if cmd == b'Z' {
                            t.core.set_breakpoint(&mut t.swd, a).map(|ok| ok)
                        } else {
                            t.core.clear_breakpoint(&mut t.swd, a).map(|_| true)
                        };
                        match r {
                            Ok(true) => c.send_str("OK").await?,
                            Ok(false) => c.send_str("E0E").await?,
                            Err(x) => c.send_str(&err(x)).await?,
                        }
                    }
                    (b'2' | b'3' | b'4', Some(a)) => {
                    let kind = match typ {
                        b'2' => crate::cortexm::WatchKind::Write,
                        b'3' => crate::cortexm::WatchKind::Read,
                        _ => crate::cortexm::WatchKind::Access,
                    };
                    let len = arg.get(2..).and_then(|s| {
                        let p = s.iter().position(|&b| b == b',')?;
                        let rest = &s[p + 1..];
                        let e = rest.iter().position(|&b| b == b';').unwrap_or(rest.len());
                        parse_hex(&rest[..e])
                    }).unwrap_or(4);
                    let r = if cmd == b'Z' {
                        t.core.set_watchpoint(&mut t.swd, kind, a, len)
                    } else {
                        t.core.clear_watchpoint(&mut t.swd, kind, a).map(|_| true)
                    };
                    match r {
                        Ok(true) => c.send_str("OK").await?,
                        Ok(false) => c.send_str("E0E").await?,
                        Err(x) => c.send_str(&err(x)).await?,
                    }
                }
                    _ => c.send(b"").await?,
                }
            }
            b'D' => {
                let _ = t.flash_flush();
                let _ = t.core.detach(&mut t.swd);
                t.attached = false;
                c.send_str("OK").await?;
                return Ok(());
            }
            b'k' => {
                let _ = t.core.reset(&mut t.swd, false);
                let _ = t.core.detach(&mut t.swd);
                t.attached = false;
                return Ok(());
            }
            b'R' => {
                let _ = t.core.reset(&mut t.swd, true);
            }
            b'q' | b'Q' | b'v' => query(c, t, &data).await?,
            _ => c.send(b"").await?,
        }
    }
}

async fn wait_halt(c: &mut Conn<'_, '_>, t: &mut Target<'_>) -> Result<(), Closed> {
    loop {
        match select(c.byte(), Timer::after(Duration::from_millis(20))).await {
            Either::First(Ok(0x03)) => {
                let _ = t.core.halt(&mut t.swd);
                return c.send_str("T02thread:1;").await;
            }
            Either::First(Ok(_)) => {}
            Either::First(Err(e)) => return Err(e),
            Either::Second(()) => match t.core.is_halted(&mut t.swd) {
                Ok(true) => {
                    if let Ok(Some((kind, addr))) = t.core.watch_hit(&mut t.swd) {
                        return c.send_str(&format!("T05{}:{:x};thread:1;", kind.gdb_stop_key(), addr)).await;
                    }
                    let sig = t.core.halt_signal(&mut t.swd).unwrap_or(5);
                    return c.send_str(&format!("T{:02x}thread:1;", sig)).await;
                }
                Ok(false) => {}
                Err(e) => {
                    warn!("lost target while running: {:?}", e);
                    // Try to recover the SWD link; report as a stop so GDB regains control.
                    if t.swd.connect().is_ok() && t.core.halt(&mut t.swd).is_ok() {
                        return c.send_str("T02thread:1;").await;
                    }
                    return c.send_str("X1d").await;
                }
            },
        }
    }
}

async fn query(c: &mut Conn<'_, '_>, t: &mut Target<'_>, d: &[u8]) -> Result<(), Closed> {
    let starts = |p: &[u8]| d.starts_with(p);
    if starts(b"qSupported") {
        c.send_str(&format!(
            "PacketSize={:x};qXfer:memory-map:read+;qXfer:features:read+;QStartNoAckMode+",
            PACKET_SIZE
        ))
        .await
    } else if starts(b"QStartNoAckMode") {
        c.send_str("OK").await?;
        c.noack = true;
        Ok(())
    } else if starts(b"qAttached") {
        c.send_str("1").await
    } else if starts(b"qC") && d.len() == 2 {
        c.send_str("QC1").await
    } else if starts(b"qfThreadInfo") {
        c.send_str("m1").await
    } else if starts(b"qsThreadInfo") {
        c.send_str("l").await
    } else if starts(b"qSymbol") {
        c.send_str("OK").await
    } else if starts(b"qXfer:features:read:target.xml:") {
        c.send(&xfer(TARGET_XML, &d[31..])).await
    } else if starts(b"qXfer:memory-map:read::") {
        let _ = t.ensure_attached();
        let map = match &t.chip {
            Some(chip) => chip.memory_map(),
            None => String::from(
                "<?xml version=\"1.0\"?><memory-map><memory type=\"ram\" start=\"0x0\" length=\"0x100000000\"/></memory-map>",
            ),
        };
        c.send(&xfer(&map, &d[23..])).await
    } else if starts(b"qCRC:") {
        match addr_len(&d[5..]) {
            Some((a, l)) => match t.crc32(a, l) {
                Ok(crc) => c.send_str(&format!("C{:x}", crc)).await,
                Err(x) => c.send_str(&err(x)).await,
            },
            None => c.send_str("E00").await,
        }
    } else if starts(b"qRcmd,") {
        let cmd = unhex(&d[6..]).unwrap_or_default();
        let cmd = core::str::from_utf8(&cmd).unwrap_or("").trim();
        let out = monitor(t, cmd);
        c.console(&out).await?;
        c.send_str("OK").await
    } else if starts(b"vFlashErase:") {
        let r = match addr_len(&d[12..]) {
            Some((a, l)) => t
                .ensure_attached()
                .and_then(|_| t.core.halt(&mut t.swd))
                .and_then(|_| t.flash_erase(a, l)),
            None => Err(SwdError::Target("bad packet")),
        };
        c.send_str(&r.map(|_| String::from("OK")).unwrap_or_else(err)).await
    } else if starts(b"vFlashWrite:") {
        let rest = &d[12..];
        let colon = rest.iter().position(|&b| b == b':').unwrap_or(rest.len());
        let r = match parse_hex(&rest[..colon]) {
            Some(a) => t.flash_write(a, rest.get(colon + 1..).unwrap_or(&[])),
            None => Err(SwdError::Target("bad packet")),
        };
        c.send_str(&r.map(|_| String::from("OK")).unwrap_or_else(err)).await
    } else if starts(b"vFlashDone") {
        let r = t.flash_flush().and_then(|_| match &t.chip {
            Some(chip) => stm32::lock(&mut t.swd, chip),
            None => Ok(()),
        });
        c.send_str(&r.map(|_| String::from("OK")).unwrap_or_else(err)).await
    } else if starts(b"vRun") || starts(b"vAttach") {
        let r = t.ensure_attached().and_then(|_| t.core.reset(&mut t.swd, true));
        c.send_str(&r.map(|_| String::from("S05")).unwrap_or_else(err)).await
    } else if starts(b"vKill") {
        let _ = t.core.reset(&mut t.swd, true);
        c.send_str("OK").await
    } else {
        c.send(b"").await
    }
}

fn monitor(t: &mut Target<'_>, cmd: &str) -> String {
    let mut words = cmd.split_whitespace();
    let w0 = words.next().unwrap_or("");
    let res = |r: Result<(), SwdError>, ok: &str| match r {
        Ok(()) => format!("{}\n", ok),
        Err(e) => format!("error: {:?}\n", e),
    };
    match w0 {
        "" | "help" => String::from(HELP),
        "scan" | "swdp_scan" | "attach" => match t.attach() {
            Ok(()) => t.describe(),
            Err(e) => format!(
                "SWD scan failed: {:?}\nTarget power (VTref on GPIO21): {}\nCheck wiring: G-GND, 19-SWCLK, 20-SWDIO, 21-3V3.\n",
                e,
                if t.swd.target_powered() { "OK" } else { "ABSENT" }
            ),
        },
        "connect_rst" => match t.connect_under_reset() {
            Ok(()) => t.describe(),
            Err(e) => format!("connect under reset failed: {:?}\n", e),
        },
        "info" => {
            if t.attached { t.describe() } else { String::from("not attached; run `monitor scan`\n") }
        }
        "reset" => {
            let halt = words.next() == Some("halt");
            let r = t.ensure_attached().and_then(|_| t.core.reset(&mut t.swd, halt));
            res(r, if halt { "reset, halted" } else { "reset, running" })
        }
        "probe_vendors" => {
            // Diagnostics: run only the non-STM32 identification probes.
            let r = t.swd.connect().and_then(|_| {
                t.core.cpuid = t.swd.read32(crate::cortexm::CPUID)?;
                crate::vendors::identify(&mut t.swd, &mut t.core)
            });
            let after = t.swd.read32(crate::cortexm::CPUID);
            t.attached = false;
            format!(
                "vendor probes: {}
SWD still OK afterwards: {}
",
                match r {
                    Ok(Some(c)) => format!("identified {}", c.name),
                    Ok(None) => String::from("nothing identified"),
                    Err(e) => format!("error {:?}", e),
                },
                after.is_ok()
            )
        }
        "nrf_recover" => {
            let r = t.swd.connect().and_then(|_| crate::vendors::nrf_recover(&mut t.swd));
            t.attached = false;
            res(r, "nRF: APPROTECT cleared, chip erased")
        }
        "kinetis_unsecure" => {
            let r = t.swd.connect().and_then(|_| crate::vendors::kinetis_mass_erase_mdm(&mut t.swd));
            t.attached = false;
            res(r, "Kinetis: mass erase via MDM-AP done")
        }
        "nrst_test" => {
            // STM32F0/F1/F3/F4: RCC_CSR.PINRSTF (bit 26) is set by a reset
            // from the NRST pin; RMVF (bit 24) clears the flags.
            let csr = match t.family_name() {
                "F4" => 0x4002_3874,
                _ => 0x4002_1024,
            };
            let r = t.identify().and_then(|_| {
                let v = t.swd.read32(csr)?;
                t.swd.write32(csr, v | 1 << 24)?;
                t.swd.set_nrst(true);
                esp_hal::delay::Delay::new().delay_millis(20);
                t.swd.set_nrst(false);
                esp_hal::delay::Delay::new().delay_millis(20);
                t.swd.connect()?;
                t.swd.read32(csr)
            });
            t.attached = false;
            match r {
                Ok(v) if v & 1 << 26 != 0 => String::from("NRST wire OK (target saw a pin reset)
"),
                Ok(_) => String::from("NRST not connected (no pin reset seen)
"),
                Err(e) => format!("error: {:?}
", e),
            }
        }
        "hard_reset" => {
            t.swd.set_nrst(true);
            esp_hal::delay::Delay::new().delay_millis(20);
            t.swd.set_nrst(false);
            t.attached = false;
            String::from("NRST pulsed\n")
        }
        "halt" => {
            let r = t.ensure_attached().and_then(|_| t.core.halt(&mut t.swd));
            res(r, "halted")
        }
        "go" | "resume" => {
            let r = t.ensure_attached().and_then(|_| t.core.resume(&mut t.swd));
            res(r, "running")
        }
        "erase_mass" => {
            let r = t.ensure_attached().and_then(|_| t.core.halt(&mut t.swd)).and_then(|_| match &t.chip {
                Some(chip) => stm32::mass_erase(&mut t.swd, &mut t.core, chip).and_then(|_| stm32::lock(&mut t.swd, chip)),
                None => Err(SwdError::Target("unknown chip")),
            });
            res(r, "flash erased")
        }
        "swap" => {
            if t.swd.swap_pins() {
                String::from("swapped: SWCLK=GPIO5, SWDIO=GPIO4
")
            } else {
                String::from("normal: SWCLK=GPIO4, SWDIO=GPIO5
")
            }
        }
        "drive" => {
            if let Some(n) = words.next().and_then(|s| s.parse::<u8>().ok()) {
                t.swd.set_drive(n);
            }
            format!("SWCLK/SWDIO drive strength: {} (0=5mA 1=10mA 2=20mA 3=40mA)
", t.swd.drive)
        }
        "pads" => {
            let [ch, cl, dh, dl] = t.swd.pad_readback();
            let v = |b: bool| if b { 1 } else { 0 };
            format!(
                "drive -> read back (should be 1/0):
SWCLK(GPIO{}) high->{} low->{}
SWDIO(GPIO{}) high->{} low->{}
",
                if t.swd.swapped { 20 } else { 19 }, v(ch), v(cl), if t.swd.swapped { 19 } else { 20 }, v(dh), v(dl)
            )
        }
        "swo" => {
            let num = |s: &str| -> Option<u32> {
                let s = s.replace('_', "");
                s.strip_prefix("0x").map_or_else(|| s.parse().ok(), |h| u32::from_str_radix(h, 16).ok())
            };
            let a = words.next().unwrap_or("");
            if a.is_empty() {
                return crate::swo::status();
            }
            if a == "off" {
                return res(crate::swo::disable(t), "SWO off");
            }
            match (num(a), words.next().and_then(num)) {
                (Some(b), Some(c)) => match crate::swo::enable(t, c, b) {
                    Ok(actual) => format!("SWO on: {} baud (target emits {}); wire TRACESWO (PB3) -> GPIO16\n", b, actual),
                    Err(e) => format!("error: {:?}\n", e),
                },
                _ => String::from("usage: swo <baud> <cpu_hz> | swo off\n"),
            }
        }
        "reboot" => {
            // Do not leave the target halted by this session across the reboot.
            if t.attached {
                let _ = t.core.detach(&mut t.swd);
                t.attached = false;
            }
            esp_hal::system::software_reset();
        }
        "esp_regs" => {
            const REGS: [(&str, u32); 9] = [
                ("USB_DEVICE.CONF0", 0x6003_8018),
                ("RTC_CNTL.USB_CONF", 0x6000_8120),
                ("USB_WRAP.OTG_CONF", 0x6003_9000),
                ("IO_MUX.GPIO19", 0x6000_9050),
                ("IO_MUX.GPIO20", 0x6000_9054),
                ("GPIO.FUNC19_OUT_SEL", 0x6000_45A0),
                ("GPIO.FUNC20_OUT_SEL", 0x6000_45A4),
                ("GPIO.ENABLE", 0x6000_4020),
                ("GPIO.OUT", 0x6000_4004),
            ];
            let mut out = String::new();
            for (name, addr) in REGS {
                let v = unsafe { core::ptr::read_volatile(addr as *const u32) };
                let _ = writeln!(out, "{:<22} @0x{:08x} = 0x{:08x}", name, addr, v);
            }
            out
        }
        "raw" => {
            let bits = t.swd.raw_idcode_bits();
            let (up, down, float) = t.swd.dio_levels();
            let mut wire = String::new();
            for i in 0..40 {
                wire.push(if bits >> i & 1 != 0 { '1' } else { '0' });
                if i == 2 || i == 34 {
                    wire.push(' ');
                }
            }
            format!(
                "IDCODE read, bits in wire order (ACK | data | parity+spare):
{}
                 expected OK ACK = 100, data LSB-first
                 SWDIO released: pull-up={} pull-down={} floating={}
",
                wire, up as u8, down as u8, float as u8
            )
        }
        "lines" | "vref" => format!(
            "Target power (VTref on GPIO21): {}
",
            if t.swd.target_powered() { "OK" } else { "ABSENT - check 21-3V3 wire / target supply" }
        ),
        "speed" => {
            if let Some(n) = words.next().and_then(|s| s.parse::<u32>().ok()) {
                t.swd.half_period = n;
            }
            let khz = t.swd.measure_khz();
            format!("delay={} -> SWCLK ~{} kHz\n", t.swd.half_period, khz)
        }
        _ => format!("unknown command '{}'\n{}", cmd, HELP),
    }
}
