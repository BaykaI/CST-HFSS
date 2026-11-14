//! Cortex-M debug: halt/resume/step, core registers, FPB breakpoints, reset.

use crate::swd::{Result, Swd, SwdError};

pub const CPUID: u32 = 0xE000_ED00;
const AIRCR: u32 = 0xE000_ED0C;
const DFSR: u32 = 0xE000_ED30;
const DHCSR: u32 = 0xE000_EDF0;
const DCRSR: u32 = 0xE000_EDF4;
const DCRDR: u32 = 0xE000_EDF8;
const DEMCR: u32 = 0xE000_EDFC;
const FP_CTRL: u32 = 0xE000_2000;
const DWT_CTRL: u32 = 0xE000_1000;
const DWT_COMP0: u32 = 0xE000_1020; // + 16*n: COMP, MASK (+4), FUNCTION (+8)
const FP_COMP0: u32 = 0xE000_2008;

const DBGKEY: u32 = 0xA05F_0000;
const C_DEBUGEN: u32 = 1 << 0;
const C_HALT: u32 = 1 << 1;
const C_STEP: u32 = 1 << 2;
const C_MASKINTS: u32 = 1 << 3;
const S_REGRDY: u32 = 1 << 16;
const S_HALT: u32 = 1 << 17;
const S_RESET_ST: u32 = 1 << 25;

/// GDB register numbering: r0..r12, sp, lr, pc, xpsr, msp, psp, special.
pub const NUM_REGS: usize = 20;
const REGSEL: [u32; NUM_REGS] = [
    0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 16, 17, 18, 20,
];

/// GDB watchpoint kinds (Z2/Z3/Z4).
#[derive(Clone, Copy, PartialEq, Eq, Debug)]
pub enum WatchKind {
    Write,
    Read,
    Access,
}

impl WatchKind {
    pub fn gdb_stop_key(self) -> &'static str {
        match self {
            WatchKind::Write => "watch",
            WatchKind::Read => "rwatch",
            WatchKind::Access => "awatch",
        }
    }
}

pub struct CortexM {
    pub cpuid: u32,
    fpb_num: usize,
    fpb_rev: u32,
    bps: [Option<u32>; 8],
    dwt_num: usize,
    wps: [Option<(u32, u32, WatchKind)>; 4],
}

impl CortexM {
    pub fn new() -> Self {
        Self { cpuid: 0, fpb_num: 0, fpb_rev: 0, bps: [None; 8], dwt_num: 0, wps: [None; 4] }
    }

    pub fn core_name(&self) -> &'static str {
        match (self.cpuid >> 4) & 0xFFF {
            0xC20 => "Cortex-M0",
            0xC60 => "Cortex-M0+",
            0xC21 => "Cortex-M1",
            0xC23 => "Cortex-M3",
            0xC24 => "Cortex-M4",
            0xC27 => "Cortex-M7",
            0xD20 => "Cortex-M23",
            0xD21 => "Cortex-M33",
            0xD22 => "Cortex-M55",
            _ => "Cortex-M?",
        }
    }

    pub fn dhcsr(&mut self, swd: &mut Swd) -> Result<u32> {
        swd.read32(DHCSR)
    }

    pub fn breakpoints(&self) -> alloc::vec::Vec<u32> {
        self.bps[..self.fpb_num].iter().flatten().copied().collect()
    }

    pub fn is_v6m(&self) -> bool {
        matches!((self.cpuid >> 4) & 0xFFF, 0xC20 | 0xC60 | 0xC21)
    }

    /// Attach: enable debug, halt, set up FPB and vector catch off.
    pub fn attach(&mut self, swd: &mut Swd) -> Result<()> {
        self.cpuid = swd.read32(CPUID)?;
        self.halt(swd)?;
        let ctrl = swd.read32(FP_CTRL)?;
        self.fpb_num = ((((ctrl >> 4) & 0xF) | ((ctrl >> 8) & 0x70)) as usize).min(self.bps.len());
        self.fpb_rev = (ctrl >> 28) & 0xF;
        swd.write32(FP_CTRL, 0x3)?;
        for i in 0..self.fpb_num {
            swd.write32(FP_COMP0 + 4 * i as u32, 0)?;
        }
        self.bps = [None; 8];
        // Keep TRCENA (needed for the DWT), clear vector catches.
        swd.write32(DEMCR, 1 << 24)?;
        self.dwt_num = if self.is_v8m() { 0 } else { ((swd.read32(DWT_CTRL)? >> 28) as usize).min(self.wps.len()) };
        for i in 0..self.dwt_num {
            swd.write32(DWT_COMP0 + 16 * i as u32 + 8, 0)?;
        }
        self.wps = [None; 4];
        Ok(())
    }

    /// ARMv8-M (M23/M33/M55) has a different DWT FUNCTION encoding: not handled.
    fn is_v8m(&self) -> bool {
        matches!((self.cpuid >> 4) & 0xFFF, 0xD20 | 0xD21 | 0xD22)
    }

    pub fn hw_watchpoints(&self) -> usize {
        self.dwt_num
    }

    /// DWT data watchpoint (ARMv6-M/v7-M): `len` must be a power of two and
    /// `addr` aligned to it. Ok(false) = no free comparator / unsupported.
    pub fn set_watchpoint(&mut self, swd: &mut Swd, kind: WatchKind, addr: u32, len: u32) -> Result<bool> {
        if !len.is_power_of_two() || addr % len != 0 || len > 1 << 15 {
            return Ok(false);
        }
        if self.wps[..self.dwt_num].contains(&Some((addr, len, kind))) {
            return Ok(true);
        }
        let Some(i) = self.wps[..self.dwt_num].iter().position(|w| w.is_none()) else { return Ok(false) };
        let base = DWT_COMP0 + 16 * i as u32;
        let function = match kind {
            WatchKind::Read => 5,
            WatchKind::Write => 6,
            WatchKind::Access => 7,
        };
        swd.write32(base, addr)?;
        swd.write32(base + 4, len.trailing_zeros())?;
        swd.write32(base + 8, function)?;
        self.wps[i] = Some((addr, len, kind));
        Ok(true)
    }

    pub fn clear_watchpoint(&mut self, swd: &mut Swd, kind: WatchKind, addr: u32) -> Result<()> {
        for i in 0..self.dwt_num {
            if matches!(self.wps[i], Some((a, _, k)) if a == addr && k == kind) {
                swd.write32(DWT_COMP0 + 16 * i as u32 + 8, 0)?;
                self.wps[i] = None;
            }
        }
        Ok(())
    }

    /// After a halt: which watchpoint fired (FUNCTION.MATCHED clears on read).
    pub fn watch_hit(&mut self, swd: &mut Swd) -> Result<Option<(WatchKind, u32)>> {
        if swd.read32(DFSR)? & 1 << 2 == 0 {
            return Ok(None); // not a DWT trap
        }
        for i in 0..self.dwt_num {
            if let Some((addr, _, kind)) = self.wps[i] {
                if swd.read32(DWT_COMP0 + 16 * i as u32 + 8)? & 1 << 24 != 0 {
                    return Ok(Some((kind, addr)));
                }
            }
        }
        Ok(None)
    }

    pub fn halt(&mut self, swd: &mut Swd) -> Result<()> {
        swd.write32(DHCSR, DBGKEY | C_DEBUGEN | C_HALT)?;
        for _ in 0..200 {
            if swd.read32(DHCSR)? & S_HALT != 0 {
                return Ok(());
            }
        }
        Err(SwdError::Timeout)
    }

    pub fn is_halted(&mut self, swd: &mut Swd) -> Result<bool> {
        Ok(swd.read32(DHCSR)? & S_HALT != 0)
    }

    pub fn resume(&mut self, swd: &mut Swd) -> Result<()> {
        swd.write32(DFSR, 0x1F)?;
        swd.write32(DHCSR, DBGKEY | C_DEBUGEN)
    }

    /// Resume with interrupts masked (for running flash stubs from RAM).
    pub fn run_masked(&mut self, swd: &mut Swd) -> Result<()> {
        swd.write32(DFSR, 0x1F)?;
        // C_MASKINTS may only change while halted.
        swd.write32(DHCSR, DBGKEY | C_DEBUGEN | C_HALT | C_MASKINTS)?;
        swd.write32(DHCSR, DBGKEY | C_DEBUGEN | C_MASKINTS)
    }

    /// Call a function in the target (e.g. a boot-ROM routine) with up to four
    /// arguments; returns r0. `ret` must point at a `bkpt` instruction in RAM,
    /// `sp` at free RAM for the callee's stack. Interrupts stay masked.
    pub fn call(&mut self, swd: &mut Swd, func: u32, args: &[u32], sp: u32, ret: u32, timeout_ms: u64) -> Result<u32> {
        for (i, &a) in args.iter().take(4).enumerate() {
            self.write_reg(swd, i, a)?;
        }
        self.write_reg(swd, 13, sp)?;
        self.write_reg(swd, 14, ret | 1)?;
        self.write_reg(swd, 15, func & !1)?;
        self.write_reg(swd, 16, 0x0100_0000)?; // xPSR: Thumb
        self.run_masked(swd)?;
        self.wait_halted(swd, timeout_ms)?;
        self.read_reg(swd, 0)
    }

    pub fn wait_halted(&mut self, swd: &mut Swd, timeout_ms: u64) -> Result<()> {
        let t0 = esp_hal::time::Instant::now();
        loop {
            if swd.read32(DHCSR)? & S_HALT != 0 {
                return Ok(());
            }
            if t0.elapsed() > esp_hal::time::Duration::from_millis(timeout_ms) {
                let _ = self.halt(swd);
                return Err(SwdError::Timeout);
            }
        }
    }

    pub fn step(&mut self, swd: &mut Swd) -> Result<()> {
        swd.write32(DFSR, 0x1F)?;
        swd.write32(DHCSR, DBGKEY | C_DEBUGEN | C_HALT | C_MASKINTS)?;
        swd.write32(DHCSR, DBGKEY | C_DEBUGEN | C_STEP | C_MASKINTS)?;
        for _ in 0..200 {
            if swd.read32(DHCSR)? & S_HALT != 0 {
                swd.write32(DHCSR, DBGKEY | C_DEBUGEN | C_HALT)?;
                return Ok(());
            }
        }
        Err(SwdError::Timeout)
    }

    /// Stop reason: SIGTRAP (5) for breakpoints/steps, SIGINT (2) otherwise.
    pub fn halt_signal(&mut self, swd: &mut Swd) -> Result<u8> {
        let dfsr = swd.read32(DFSR)?;
        Ok(if dfsr & 0b1110 != 0 { 5 } else if dfsr & 1 != 0 { 2 } else { 5 })
    }

    pub fn read_reg(&mut self, swd: &mut Swd, n: usize) -> Result<u32> {
        let sel = *REGSEL.get(n).ok_or(SwdError::Target("bad register"))?;
        swd.write32(DCRSR, sel)?;
        for _ in 0..100 {
            if swd.read32(DHCSR)? & S_REGRDY != 0 {
                return swd.read32(DCRDR);
            }
        }
        Err(SwdError::Timeout)
    }

    pub fn write_reg(&mut self, swd: &mut Swd, n: usize, value: u32) -> Result<()> {
        let sel = *REGSEL.get(n).ok_or(SwdError::Target("bad register"))?;
        swd.write32(DCRDR, value)?;
        swd.write32(DCRSR, sel | 1 << 16)?;
        for _ in 0..100 {
            if swd.read32(DHCSR)? & S_REGRDY != 0 {
                return Ok(());
            }
        }
        Err(SwdError::Timeout)
    }

    /// System reset via AIRCR; optionally stop at the reset vector.
    pub fn reset(&mut self, swd: &mut Swd, halt: bool) -> Result<()> {
        swd.write32(DEMCR, 1 << 24 | halt as u32)?;
        swd.write32(DHCSR, DBGKEY | C_DEBUGEN | if halt { C_HALT } else { 0 })?;
        let _ = swd.write32(AIRCR, 0x05FA_0004);
        // The reset can clobber AP state (CSW/SELECT) behind our caches:
        // give the chip a moment, then do a full reconnect.
        esp_hal::delay::Delay::new().delay_millis(10);
        swd.connect()?;
        for _ in 0..2000 {
            match swd.read32(DHCSR) {
                Ok(v) if v & S_RESET_ST == 0 => break,
                Ok(_) => {}
                Err(_) => {
                    let _ = swd.connect();
                }
            }
        }
        if halt {
            for _ in 0..200 {
                if swd.read32(DHCSR)? & S_HALT != 0 {
                    break;
                }
            }
        }
        swd.write32(DEMCR, 1 << 24)?;
        // Re-arm breakpoints: FPB is reset by a system reset on some parts.
        swd.write32(FP_CTRL, 0x3)?;
        for i in 0..self.fpb_num {
            let comp = self.bps[i].map(|a| self.fp_comp(a)).unwrap_or(0);
            swd.write32(FP_COMP0 + 4 * i as u32, comp)?;
        }
        Ok(())
    }

    fn fp_comp(&self, addr: u32) -> u32 {
        if self.fpb_rev == 0 {
            let replace = if addr & 2 != 0 { 0x8000_0000 } else { 0x4000_0000 };
            (addr & 0x1FFF_FFFC) | replace | 1
        } else {
            (addr & !1) | 1
        }
    }

    pub fn set_breakpoint(&mut self, swd: &mut Swd, addr: u32) -> Result<bool> {
        if self.bps[..self.fpb_num].contains(&Some(addr)) {
            return Ok(true);
        }
        if self.fpb_rev == 0 && addr >= 0x2000_0000 {
            return Ok(false); // FPBv1 only covers code region
        }
        let Some(i) = self.bps[..self.fpb_num].iter().position(|b| b.is_none()) else {
            return Ok(false);
        };
        swd.write32(FP_COMP0 + 4 * i as u32, self.fp_comp(addr))?;
        self.bps[i] = Some(addr);
        Ok(true)
    }

    pub fn clear_breakpoint(&mut self, swd: &mut Swd, addr: u32) -> Result<()> {
        for i in 0..self.fpb_num {
            if self.bps[i] == Some(addr) {
                swd.write32(FP_COMP0 + 4 * i as u32, 0)?;
                self.bps[i] = None;
            }
        }
        Ok(())
    }

    pub fn clear_all_breakpoints(&mut self, swd: &mut Swd) -> Result<()> {
        for i in 0..self.dwt_num {
            swd.write32(DWT_COMP0 + 16 * i as u32 + 8, 0)?;
        }
        self.wps = [None; 4];
        for i in 0..self.fpb_num {
            swd.write32(FP_COMP0 + 4 * i as u32, 0)?;
        }
        self.bps = [None; 8];
        Ok(())
    }

    /// Leave the target running with debug disabled.
    pub fn detach(&mut self, swd: &mut Swd) -> Result<()> {
        self.clear_all_breakpoints(swd)?;
        // Clear vector catches; keep TRCENA while SWO is on (it gates ITM/TPIU).
        let trc = if crate::swo::BAUD.load(core::sync::atomic::Ordering::Relaxed) != 0 { 1 << 24 } else { 0 };
        swd.write32(DEMCR, trc)?;
        swd.write32(DFSR, 0x1F)?;
        swd.write32(DHCSR, DBGKEY)
    }

    pub fn hw_breakpoints(&self) -> usize {
        self.fpb_num
    }
}
