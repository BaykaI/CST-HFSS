//! Target identification and flash programming over SWD.
//!
//! STM32 families are handled here; other vendors live in `vendors.rs` and
//! are dispatched from the same `erase_block` / `program` / `mass_erase` API.
//! Families marked "(untested)" were written from the reference manuals and
//! have not been run on real silicon yet.

use alloc::format;
use alloc::string::String;
use alloc::vec::Vec;

use esp_hal::time::{Duration, Instant};

use crate::cortexm::CortexM;
use crate::swd::{Result, Swd, SwdError};
use crate::vendors;

pub const FLASH_BASE: u32 = 0x0800_0000;

#[derive(Debug, Clone, Copy, PartialEq, Eq)]
pub enum Family {
    /// F0/F1/F3 (+GD32/CKS32/APM32/CH32F clones): half-word programming via a RAM loader.
    F1,
    /// F2/F4/F7: sectors, word programming (PSIZE=x32).
    F4,
    /// G0/G4/C0/L4/WB/WL: pages, double-word programming.
    G4,
    /// L0/L1: NVM with PECR, word programming (untested).
    L0,
    /// H7: 128 KiB sectors, 256-bit flash words (untested).
    H7,
    /// U5/L5: non-secure registers, quad-/double-word programming (untested).
    U5,
    /// H5: non-secure registers, 8 KiB sectors, quad-word programming (untested).
    H5,
    /// Nordic nRF51/nRF52 NVMC (untested).
    Nrf,
    /// Microchip SAMD21/DA1/L21/C21 NVMCTRL (untested).
    SamD21,
    /// Microchip SAMD5x/E5x NVMCTRL (untested).
    SamD51,
    /// NXP Kinetis FTFA/FTFL/FTFE (untested).
    Kinetis,
    /// NXP LPC8xx/11xx/13xx/17xx through the ROM IAP (untested).
    Lpc,
    /// Raspberry Pi RP2040 through the boot ROM flash functions (untested).
    Rp2040,
    /// TI TM4C123/129 (untested).
    Tm4c,
    /// Identified, but no flash driver.
    NoFlash,
}

#[derive(Debug, Clone, Copy)]
pub struct Block {
    pub start: u32,
    pub size: u32,
}

pub struct Chip {
    pub dev_id: u16,
    pub name: String,
    pub family: Family,
    pub flash_kb: u32,
    /// Flash controller base address.
    pub regs: u32,
    pub blocks: Vec<Block>,
    /// Dual-bank parts: first address of bank 2 and the BKER bit position.
    pub(crate) bank2: Option<(u32, u32)>,
    /// Driver-specific parameters (see each family).
    pub aux: [u32; 4],
}

impl Chip {
    pub fn new(dev_id: u16, name: &str, family: Family, flash_kb: u32, regs: u32, blocks: Vec<Block>) -> Self {
        Self { dev_id, name: String::from(name), family, flash_kb, regs, blocks, bank2: None, aux: [0; 4] }
    }

    pub fn write_unit(&self) -> usize {
        match self.family {
            Family::F1 => 2,
            Family::F4 | Family::L0 | Family::Nrf | Family::Tm4c => 4,
            Family::G4 => 8,
            Family::U5 => self.aux[0].max(8) as usize,
            Family::H5 => 16,
            Family::H7 => 32,
            // Page-buffered parts: whole pages so a page is never programmed twice.
            Family::SamD21 | Family::SamD51 | Family::Lpc | Family::Kinetis => self.aux[0].max(4) as usize,
            Family::Rp2040 => 256,
            Family::NoFlash => 4,
        }
    }

    pub fn flash_start(&self) -> u32 {
        self.blocks.first().map(|b| b.start).unwrap_or(FLASH_BASE)
    }

    pub fn flash_end(&self) -> u32 {
        self.blocks.last().map(|b| b.start + b.size).unwrap_or(FLASH_BASE)
    }

    /// GDB memory map: the flash regions (merged by block size), everything else RAM.
    pub fn memory_map(&self) -> String {
        let mut x = String::from(
            "<?xml version=\"1.0\"?><!DOCTYPE memory-map PUBLIC \"+//IDN gnu.org//DTD GDB Memory Map V1.0//EN\" \"http://sourceware.org/gdb/gdb-memory-map.dtd\"><memory-map>",
        );
        let mut cursor: u64 = 0;
        if self.family != Family::NoFlash {
            let mut i = 0;
            while i < self.blocks.len() {
                let b = self.blocks[i];
                let mut j = i;
                while j + 1 < self.blocks.len()
                    && self.blocks[j + 1].size == b.size
                    && self.blocks[j + 1].start == self.blocks[j].start + b.size
                {
                    j += 1;
                }
                let len = self.blocks[j].start + b.size - b.start;
                if (b.start as u64) > cursor {
                    x += &format!("<memory type=\"ram\" start=\"0x{:x}\" length=\"0x{:x}\"/>", cursor, b.start as u64 - cursor);
                }
                x += &format!(
                    "<memory type=\"flash\" start=\"0x{:x}\" length=\"0x{:x}\"><property name=\"blocksize\">0x{:x}</property></memory>",
                    b.start, len, b.size
                );
                cursor = b.start as u64 + len as u64;
                i = j + 1;
            }
        }
        x += &format!("<memory type=\"ram\" start=\"0x{:x}\" length=\"0x{:x}\"/></memory-map>", cursor, 0x1_0000_0000u64 - cursor);
        x
    }
}

pub(crate) fn uniform(start: u32, total: u32, page: u32) -> Vec<Block> {
    (0..total / page).map(|i| Block { start: start + i * page, size: page }).collect()
}

fn f4_sectors(total: u32, small: u32) -> Vec<Block> {
    // small = 16K (F2/F4/F72x) or 32K (F74x/F76x): 4*small, 4*small, then 8*small.
    let mut v = Vec::new();
    let mut a = FLASH_BASE;
    let end = FLASH_BASE + total;
    for size in [small, small, small, small, small * 4] {
        if a < end {
            v.push(Block { start: a, size });
            a += size;
        }
    }
    while a < end {
        v.push(Block { start: a, size: small * 8 });
        a += small * 8;
    }
    v
}

fn read16(swd: &mut Swd, addr: u32) -> Result<u16> {
    Ok((swd.read32(addr & !3)? >> ((addr & 2) * 8)) as u16)
}

/// Identify any supported target: STM32 first (DBGMCU), then other vendors.
pub fn identify_any(swd: &mut Swd, core: &mut CortexM) -> Result<Option<Chip>> {
    if let Ok(Some(c)) = identify(swd, core.is_v6m()) {
        return Ok(Some(c));
    }
    // A failed probe read may have left a sticky error; the SWD layer clears it.
    vendors::identify(swd, core)
}

pub fn identify(swd: &mut Swd, v6m: bool) -> Result<Option<Chip>> {
    // DBGMCU_IDCODE: F0/G0/C0/L0 (M0/M0+), most others, U5/L5/H5, H7.
    let candidates: &[u32] = if v6m { &[0x4001_5800] } else { &[0xE004_2000, 0xE004_4000, 0x5C00_1000] };
    for &idreg in candidates {
        let Ok(v) = swd.read32(idreg) else { continue };
        let dev_id = (v & 0xFFF) as u16;
        if dev_id != 0 {
            if let Some(chip) = identify_dev(swd, dev_id)? {
                return Ok(Some(chip));
            }
            // A plausible DBGMCU_IDCODE (ST dev ids are 0x4xx, REV_ID non-zero)
            // means an STM32 we do not know yet: never hand it to the other
            // vendors' probes (the LPC probe would call into ST's system ROM).
            if dev_id & 0xF00 == 0x400 && v >> 16 != 0 {
                return Ok(Some(Chip::new(dev_id, "STM32 (unknown model)", Family::NoFlash, 0, 0, Vec::new())));
            }
        }
    }
    Ok(None)
}

fn identify_dev(swd: &mut Swd, dev_id: u16) -> Result<Option<Chip>> {
    use Family::*;
    let (name, family, regs, size_reg, page): (&str, Family, u32, u32, u32) = match dev_id {
        0x440 => ("STM32F05x/F030x8", F1, 0x4002_2000, 0x1FFF_F7CC, 1024),
        0x444 => ("STM32F03x", F1, 0x4002_2000, 0x1FFF_F7CC, 1024),
        0x445 => ("STM32F04x/F070x6", F1, 0x4002_2000, 0x1FFF_F7CC, 1024),
        0x448 => ("STM32F07x", F1, 0x4002_2000, 0x1FFF_F7CC, 2048),
        0x442 => ("STM32F09x/F030xC", F1, 0x4002_2000, 0x1FFF_F7CC, 2048),
        0x412 => ("STM32F10x low-density", F1, 0x4002_2000, 0x1FFF_F7E0, 1024),
        0x410 => ("STM32F10x medium-density", F1, 0x4002_2000, 0x1FFF_F7E0, 1024),
        0x414 => ("STM32F10x high-density", F1, 0x4002_2000, 0x1FFF_F7E0, 2048),
        0x430 => ("STM32F10x XL-density", F1, 0x4002_2000, 0x1FFF_F7E0, 2048),
        0x418 => ("STM32F105/107", F1, 0x4002_2000, 0x1FFF_F7E0, 2048),
        0x420 => ("STM32F100 value line", F1, 0x4002_2000, 0x1FFF_F7E0, 1024),
        0x428 => ("STM32F100 value line HD", F1, 0x4002_2000, 0x1FFF_F7E0, 2048),
        0x422 => ("STM32F30x/F31x", F1, 0x4002_2000, 0x1FFF_F7CC, 2048),
        0x432 => ("STM32F37x", F1, 0x4002_2000, 0x1FFF_F7CC, 2048),
        0x438 => ("STM32F334/F303x6/8", F1, 0x4002_2000, 0x1FFF_F7CC, 2048),
        0x439 => ("STM32F301/F302x6/8", F1, 0x4002_2000, 0x1FFF_F7CC, 2048),
        0x446 => ("STM32F302/F303xD/E", F1, 0x4002_2000, 0x1FFF_F7CC, 2048),
        0x411 => ("STM32F2xx", F4, 0x4002_3C00, 0x1FFF_7A22, 16),
        0x413 => ("STM32F405/407/415/417", F4, 0x4002_3C00, 0x1FFF_7A22, 16),
        0x419 => ("STM32F42x/F43x", F4, 0x4002_3C00, 0x1FFF_7A22, 16),
        0x423 => ("STM32F401xB/C", F4, 0x4002_3C00, 0x1FFF_7A22, 16),
        0x433 => ("STM32F401xD/E", F4, 0x4002_3C00, 0x1FFF_7A22, 16),
        0x431 => ("STM32F411", F4, 0x4002_3C00, 0x1FFF_7A22, 16),
        0x458 => ("STM32F410", F4, 0x4002_3C00, 0x1FFF_7A22, 16),
        0x441 => ("STM32F412", F4, 0x4002_3C00, 0x1FFF_7A22, 16),
        0x421 => ("STM32F446", F4, 0x4002_3C00, 0x1FFF_7A22, 16),
        0x434 => ("STM32F469/479", F4, 0x4002_3C00, 0x1FFF_7A22, 16),
        0x463 => ("STM32F413/423", F4, 0x4002_3C00, 0x1FFF_7A22, 16),
        0x452 => ("STM32F72x/73x", F4, 0x4002_3C00, 0x1FF0_7A22, 16),
        0x449 => ("STM32F74x/75x", F4, 0x4002_3C00, 0x1FF0_F442, 32),
        0x451 => ("STM32F76x/77x", F4, 0x4002_3C00, 0x1FF0_F442, 32),
        0x466 => ("STM32G03x/G04x", G4, 0x4002_2000, 0x1FFF_75E0, 2048),
        0x456 => ("STM32G05x/G06x", G4, 0x4002_2000, 0x1FFF_75E0, 2048),
        0x460 => ("STM32G07x/G08x", G4, 0x4002_2000, 0x1FFF_75E0, 2048),
        0x467 => ("STM32G0Bx/G0Cx", G4, 0x4002_2000, 0x1FFF_75E0, 2048),
        0x443 => ("STM32C011", G4, 0x4002_2000, 0x1FFF_75A0, 2048),
        0x453 => ("STM32C031", G4, 0x4002_2000, 0x1FFF_75A0, 2048),
        0x468 => ("STM32G431/G441", G4, 0x4002_2000, 0x1FFF_75E0, 2048),
        0x469 => ("STM32G47x/G48x", G4, 0x4002_2000, 0x1FFF_75E0, 2048),
        0x479 => ("STM32G491/G4A1", G4, 0x4002_2000, 0x1FFF_75E0, 2048),
        0x435 => ("STM32L43x/L44x", G4, 0x4002_2000, 0x1FFF_75E0, 2048),
        0x462 => ("STM32L45x/L46x", G4, 0x4002_2000, 0x1FFF_75E0, 2048),
        0x464 => ("STM32L41x/L42x", G4, 0x4002_2000, 0x1FFF_75E0, 2048),
        0x415 => ("STM32L47x/L48x", G4, 0x4002_2000, 0x1FFF_75E0, 2048),
        0x461 => ("STM32L49x/L4Ax", G4, 0x4002_2000, 0x1FFF_75E0, 2048),
        0x495 => ("STM32WB5x", G4, 0x5800_4000, 0x1FFF_75E0, 4096),
        0x497 => ("STM32WLE5/WL5x", G4, 0x5800_4000, 0x1FFF_75E0, 2048),
        0x417 => ("STM32L05x/L06x", L0, 0x4002_2000, 0x1FF8_007C, 128),
        0x425 => ("STM32L031/L041", L0, 0x4002_2000, 0x1FF8_007C, 128),
        0x447 => ("STM32L07x/L08x", L0, 0x4002_2000, 0x1FF8_007C, 128),
        0x457 => ("STM32L011/L021", L0, 0x4002_2000, 0x1FF8_007C, 128),
        0x416 => ("STM32L1xx cat.1", L0, 0x4002_3C00, 0x1FF8_004C, 256),
        0x429 => ("STM32L1xx cat.2", L0, 0x4002_3C00, 0x1FF8_004C, 256),
        0x427 | 0x436 | 0x437 => ("STM32L1xx cat.3-6", L0, 0x4002_3C00, 0x1FF8_00CC, 256),
        0x450 => ("STM32H74x/H75x", H7, 0x5200_2000, 0x1FF1_E880, 128 * 1024),
        0x483 => ("STM32H72x/H73x", H7, 0x5200_2000, 0x1FF1_E880, 128 * 1024),
        0x482 => ("STM32U575/U585", U5, 0x4002_2000, 0x0BFA_07A0, 8192),
        0x481 => ("STM32U59x/U5Ax", U5, 0x4002_2000, 0x0BFA_07A0, 8192),
        0x455 => ("STM32U535/U545", U5, 0x4002_2000, 0x0BFA_07A0, 8192),
        0x472 => ("STM32L552/L562", U5, 0x4002_2000, 0x0BFA_05E0, 2048),
        0x484 => ("STM32H56x/H57x", H5, 0x4002_2000, 0x08FF_F80C, 8192),
        0x474 => ("STM32H503", H5, 0x4002_2000, 0x08FF_F80C, 8192),
        0x478 => ("STM32H523/H533", H5, 0x4002_2000, 0x08FF_F80C, 8192),
        0x480 => ("STM32H7Ax/H7Bx", NoFlash, 0, 0, 0),
        0x470 | 0x471 => ("STM32L4R/L4S", NoFlash, 0, 0, 0),
        _ => return Ok(None),
    };

    if family == NoFlash {
        return Ok(Some(Chip::new(dev_id, name, family, 0, 0, Vec::new())));
    }

    let mut flash_kb = read16(swd, size_reg).unwrap_or(0) as u32;
    if flash_kb == 0 || flash_kb == 0xFFFF {
        flash_kb = match family {
            H7 => 2048,
            L0 => 64,
            _ => 64,
        };
    }
    let total = flash_kb * 1024;

    let mut chip = Chip::new(dev_id, name, family, flash_kb, regs, Vec::new());
    chip.blocks = match family {
        F4 => {
            let mut b = f4_sectors(total.min(1024 * 1024), page * 1024);
            if total > 1024 * 1024 {
                let second = f4_sectors(total - 1024 * 1024, page * 1024);
                b.extend(second.into_iter().map(|s| Block { start: s.start + 1024 * 1024, size: s.size }));
            }
            b
        }
        G4 => {
            let optr = swd.read32(regs + 0x20)?;
            let (dual, bker_bit) = match dev_id {
                0x469 => (optr & (1 << 22) != 0, 11),
                0x415 | 0x461 => (flash_kb == 1024 || optr & (1 << 21) != 0, 11),
                0x467 => (flash_kb > 256, 13),
                _ => (false, 0),
            };
            let page = if dev_id == 0x469 && !dual { 4096 } else { page };
            if dual {
                chip.bank2 = Some((FLASH_BASE + total / 2, bker_bit));
            }
            uniform(FLASH_BASE, total, page)
        }
        H7 | H5 | U5 => {
            // H74x/75x and all U5/L5/H5 parts are dual-bank (bank 2 = upper half);
            // H72x/73x is single-bank. The bit number is the bank-select bit in
            // the control register (H7 uses a second register set instead).
            let bank_bit = match family {
                U5 => 11, // NSCR.BKER
                H5 => 31, // NSCR.BKSEL
                _ => 0,
            };
            if dev_id != 0x483 && total >= 2 * page {
                chip.bank2 = Some((FLASH_BASE + total / 2, bank_bit));
            }
            chip.aux[0] = if dev_id == 0x472 { 8 } else { 16 }; // U5/H5 quad-word, L5 double-word
            uniform(FLASH_BASE, total, page)
        }
        _ => uniform(FLASH_BASE, total, page),
    };
    Ok(Some(chip))
}

// ---- flash controller register offsets ----
struct Regs {
    keyr: u32,
    sr: u32,
    cr: u32,
    /// Where error flags are cleared (SR itself on most parts, CCR on H5/H7).
    ccr: u32,
    busy: u32,
    errors: u32,
    lock: u32,
}

fn regs(chip: &Chip, addr: u32) -> Regs {
    let in_bank2 = matches!(chip.bank2, Some((start, _)) if addr >= start);
    match chip.family {
        Family::F1 => {
            // XL-density bank 2 has its own register set at +0x40.
            let b = if chip.dev_id == 0x430 && addr >= FLASH_BASE + 0x8_0000 { chip.regs + 0x40 } else { chip.regs };
            Regs { keyr: b + 0x04, sr: b + 0x0C, cr: b + 0x10, ccr: b + 0x0C, busy: 1 << 0, errors: 0x14, lock: 1 << 7 }
        }
        Family::F4 => Regs {
            keyr: chip.regs + 0x04,
            sr: chip.regs + 0x0C,
            cr: chip.regs + 0x10,
            ccr: chip.regs + 0x0C,
            busy: 1 << 16,
            errors: 0x1F2,
            lock: 1 << 31,
        },
        Family::H7 => {
            let b = if in_bank2 { chip.regs + 0x100 } else { chip.regs };
            Regs {
                keyr: b + 0x04,
                cr: b + 0x0C,
                sr: b + 0x10,
                ccr: b + 0x14,
                busy: 1 << 0 | 1 << 1 | 1 << 2, // BSY | WBNE | QW
                errors: 0x07EE_0000,
                lock: 1 << 0,
            }
        }
        Family::U5 => Regs {
            keyr: chip.regs + 0x08,
            sr: chip.regs + 0x20,
            cr: chip.regs + 0x28,
            ccr: chip.regs + 0x20,
            busy: 1 << 16 | 1 << 17, // BSY | WDW
            errors: 0x20FA,
            lock: 1 << 31,
        },
        Family::H5 => Regs {
            keyr: chip.regs + 0x04,
            sr: chip.regs + 0x20,
            cr: chip.regs + 0x28,
            ccr: chip.regs + 0x30,
            busy: 1 << 0 | 1 << 1 | 1 << 3, // BSY | WBNE | DBNE
            errors: 0x009E_0000,
            lock: 1 << 0,
        },
        _ => Regs {
            keyr: chip.regs + 0x08,
            sr: chip.regs + 0x10,
            cr: chip.regs + 0x14,
            ccr: chip.regs + 0x10,
            busy: 1 << 16 | 1 << 18, // BSY | CFGBSY (G0/WB/WL)
            errors: 0x3FA,
            lock: 1 << 31,
        },
    }
}

fn unlock(swd: &mut Swd, r: &Regs) -> Result<()> {
    if swd.read32(r.cr)? & r.lock != 0 {
        swd.write32(r.keyr, 0x4567_0123)?;
        swd.write32(r.keyr, 0xCDEF_89AB)?;
        if swd.read32(r.cr)? & r.lock != 0 {
            return Err(SwdError::Target("flash unlock failed (read protection?)"));
        }
    }
    // Clear stale status/error flags (write-1-to-clear).
    swd.write32(r.ccr, r.errors | if r.ccr == r.sr { 1 } else { 0 })?;
    Ok(())
}

fn wait_ready(swd: &mut Swd, r: &Regs, timeout_ms: u64) -> Result<()> {
    let t0 = Instant::now();
    loop {
        let sr = swd.read32(r.sr)?;
        if sr & r.busy == 0 {
            if sr & r.errors != 0 {
                swd.write32(r.ccr, r.errors)?;
                return Err(SwdError::Target(flash_error_text(sr)));
            }
            return Ok(());
        }
        if t0.elapsed() > Duration::from_millis(timeout_ms) {
            return Err(SwdError::Timeout);
        }
    }
}

fn flash_error_text(sr: u32) -> &'static str {
    if sr & (1 << 4) != 0 {
        "flash write-protected"
    } else {
        "flash programming error"
    }
}

// ---- STM32L0/L1 NVM (PECR based) ----
const L0_PECR: u32 = 0x04;
const L0_PEKEYR: u32 = 0x0C;
const L0_PRGKEYR: u32 = 0x10;
const L0_SR: u32 = 0x18;
const L0_ERRORS: u32 = 0x3_2F00;

fn l0_unlock(swd: &mut Swd, base: u32) -> Result<()> {
    let pecr = base + L0_PECR;
    if swd.read32(pecr)? & 1 != 0 {
        swd.write32(base + L0_PEKEYR, 0x89AB_CDEF)?;
        swd.write32(base + L0_PEKEYR, 0x0203_0405)?;
    }
    if swd.read32(pecr)? & 2 != 0 {
        swd.write32(base + L0_PRGKEYR, 0x8C9D_AEBF)?;
        swd.write32(base + L0_PRGKEYR, 0x1314_1516)?;
    }
    if swd.read32(pecr)? & 3 != 0 {
        return Err(SwdError::Target("NVM unlock failed (read protection?)"));
    }
    swd.write32(base + L0_SR, L0_ERRORS)
}

fn l0_wait(swd: &mut Swd, base: u32, timeout_ms: u64) -> Result<()> {
    let t0 = Instant::now();
    loop {
        let sr = swd.read32(base + L0_SR)?;
        if sr & 1 == 0 {
            if sr & L0_ERRORS != 0 {
                swd.write32(base + L0_SR, L0_ERRORS)?;
                return Err(SwdError::Target(if sr & 1 << 8 != 0 { "flash write-protected" } else { "flash programming error" }));
            }
            return Ok(());
        }
        if t0.elapsed() > Duration::from_millis(timeout_ms) {
            return Err(SwdError::Timeout);
        }
    }
}

pub fn lock(swd: &mut Swd, chip: &Chip) -> Result<()> {
    match chip.family {
        Family::F1 | Family::F4 | Family::G4 | Family::H7 | Family::U5 | Family::H5 => {
            let r = regs(chip, FLASH_BASE);
            swd.write32(r.cr, r.lock)?;
            if chip.dev_id == 0x430 || (chip.family == Family::H7 && chip.bank2.is_some()) {
                let r2 = regs(chip, chip.bank2.map(|b| b.0).unwrap_or(FLASH_BASE + 0x8_0000));
                swd.write32(r2.cr, r2.lock)?;
            }
            Ok(())
        }
        Family::L0 => swd.write32(chip.regs + L0_PECR, 1), // PELOCK
        _ => Ok(()),
    }
}

/// Erase one block (page or sector) by index into `chip.blocks`.
pub fn erase_block(swd: &mut Swd, core: &mut CortexM, chip: &Chip, idx: usize) -> Result<()> {
    let b = chip.blocks[idx];
    match chip.family {
        Family::L0 => {
            l0_unlock(swd, chip.regs)?;
            swd.write32(chip.regs + L0_PECR, 1 << 9 | 1 << 3)?; // ERASE | PROG
            swd.write32(b.start, 0)?;
            let r = l0_wait(swd, chip.regs, 500);
            swd.write32(chip.regs + L0_PECR, 0)?;
            return r;
        }
        Family::F1 | Family::F4 | Family::G4 | Family::H7 | Family::U5 | Family::H5 => {}
        Family::NoFlash => return Err(SwdError::Target("no flash driver for this chip")),
        _ => return vendors::erase_block(swd, core, chip, idx),
    }
    let r = regs(chip, b.start);
    unlock(swd, &r)?;
    let (in_bank, bank_start) = match chip.bank2 {
        Some((start, bit)) if b.start >= start => (bit, start),
        _ => (u32::MAX, FLASH_BASE),
    };
    let n = (b.start - bank_start) / b.size;
    match chip.family {
        Family::F1 => {
            swd.write32(r.cr, 1 << 1)?; // PER
            swd.write32(r.cr - 0x10 + 0x14, b.start)?; // AR
            swd.write32(r.cr, 1 << 1 | 1 << 6)?; // PER | STRT
            wait_ready(swd, &r, 500)?;
        }
        Family::F4 => {
            let n = idx as u32;
            let snb = if n >= 12 { n - 12 + 16 } else { n };
            let cr = 1 << 1 | snb << 3 | 2 << 8; // SER | SNB | PSIZE x32
            swd.write32(r.cr, cr)?;
            swd.write32(r.cr, cr | 1 << 16)?;
            wait_ready(swd, &r, 8000)?;
        }
        Family::G4 | Family::U5 => {
            let bker = if in_bank != u32::MAX { 1 << in_bank } else { 0 };
            let cr = 1 << 1 | n << 3 | bker; // PER | PNB | BKER
            swd.write32(r.cr, cr)?;
            swd.write32(r.cr, cr | 1 << 16)?;
            wait_ready(swd, &r, 500)?;
        }
        Family::H7 => {
            let cr = 1 << 2 | 3 << 4 | n << 8; // SER | PSIZE x64 | SNB
            swd.write32(r.cr, cr)?;
            swd.write32(r.cr, cr | 1 << 7)?; // START
            wait_ready(swd, &r, 5000)?;
        }
        Family::H5 => {
            let bksel = if in_bank != u32::MAX { 1 << 31 } else { 0 };
            let cr = 1 << 2 | n << 6 | bksel; // SER | SNB | BKSEL
            swd.write32(r.cr, cr)?;
            swd.write32(r.cr, cr | 1 << 5)?; // STRT
            wait_ready(swd, &r, 1000)?;
        }
        _ => unreachable!(),
    }
    swd.write32(r.cr, 0)
}

pub fn mass_erase(swd: &mut Swd, core: &mut CortexM, chip: &Chip) -> Result<()> {
    let r = regs(chip, FLASH_BASE);
    match chip.family {
        Family::F1 => {
            unlock(swd, &r)?;
            swd.write32(r.cr, 1 << 2)?;
            swd.write32(r.cr, 1 << 2 | 1 << 6)?;
            wait_ready(swd, &r, 30_000)?;
            swd.write32(r.cr, 0)?;
            if chip.dev_id == 0x430 && chip.flash_kb > 512 {
                let r2 = regs(chip, FLASH_BASE + 0x8_0000);
                unlock(swd, &r2)?;
                swd.write32(r2.cr, 1 << 2)?;
                swd.write32(r2.cr, 1 << 2 | 1 << 6)?;
                wait_ready(swd, &r2, 30_000)?;
                swd.write32(r2.cr, 0)?;
            }
        }
        Family::F4 => {
            unlock(swd, &r)?;
            let mer2 = if chip.flash_kb > 1024 { 1 << 15 } else { 0 };
            let cr = 1 << 2 | mer2 | 2 << 8;
            swd.write32(r.cr, cr)?;
            swd.write32(r.cr, cr | 1 << 16)?;
            wait_ready(swd, &r, 60_000)?;
            swd.write32(r.cr, 0)?;
        }
        Family::G4 | Family::U5 => {
            unlock(swd, &r)?;
            let mer2 = if chip.bank2.is_some() { 1 << 15 } else { 0 };
            let cr = 1 << 2 | mer2;
            swd.write32(r.cr, cr)?;
            swd.write32(r.cr, cr | 1 << 16)?;
            wait_ready(swd, &r, 60_000)?;
            swd.write32(r.cr, 0)?;
        }
        Family::NoFlash => return Err(SwdError::Target("no flash driver for this chip")),
        Family::Nrf | Family::SamD21 | Family::SamD51 | Family::Kinetis | Family::Lpc | Family::Rp2040 | Family::Tm4c => {
            if !vendors::mass_erase(swd, core, chip)? {
                for i in 0..chip.blocks.len() {
                    vendors::erase_block(swd, core, chip, i)?;
                }
            }
        }
        // L0/L1, H7, H5: erase block by block (bank erase differs per part).
        _ => {
            for i in 0..chip.blocks.len() {
                erase_block(swd, core, chip, i)?;
            }
        }
    }
    Ok(())
}

// F0/F1/F3 flash loader, Thumb-1 (runs on M0 and M3), executed from target RAM.
//   r0 = &FLASH_SR, r1 = src (RAM), r2 = dst (flash), r3 = half-word count, r7 = 0xFFFF
// Stops on BKPT; r3 == 0 means success, otherwise FLASH_SR holds the error.
const F1_STUB: [u16; 16] = [
    0x880C, // loop: ldrh r4, [r1]
    0x42BC, //       cmp  r4, r7        ; 0xFFFF is already erased
    0xD007, //       beq  next
    0x8014, //       strh r4, [r2]
    0x6805, // wait: ldr  r5, [r0]      ; FLASH_SR
    0x2601, //       movs r6, #1        ; BSY
    0x4235, //       tst  r5, r6
    0xD1FB, //       bne  wait
    0x2614, //       movs r6, #0x14     ; PGERR | WRPRTERR
    0x4235, //       tst  r5, r6
    0xD103, //       bne  done
    0x3102, // next: adds r1, #2
    0x3202, //       adds r2, #2
    0x3B01, //       subs r3, #1
    0xD1F0, //       bne  loop
    0xBE00, // done: bkpt #0
];
const STUB_ADDR: u32 = 0x2000_0000;
const STUB_BUF: [u32; 2] = [0x2000_0080, 0x2000_0480];
const STUB_BUF_LEN: usize = 1024;
const STUB_SP: u32 = 0x2000_0C00;

/// F1 programming through the RAM loader with double buffering: the probe
/// uploads the next buffer while the target programs the previous one.
fn program_f1_stub(swd: &mut Swd, core: &mut CortexM, r: &Regs, addr: u32, data: &[u8]) -> Result<()> {
    let words: [u32; 8] = core::array::from_fn(|i| F1_STUB[2 * i] as u32 | (F1_STUB[2 * i + 1] as u32) << 16);
    swd.write_block32(STUB_ADDR, &words)?;
    swd.write32(r.cr, 1 << 0)?; // PG

    let mut buf = [0u32; STUB_BUF_LEN / 4];
    let mut running = false;
    for (k, chunk) in data.chunks(STUB_BUF_LEN).enumerate() {
        let which = STUB_BUF[k % 2];
        let n_words = chunk.len().div_ceil(4);
        for (i, w) in buf[..n_words].iter_mut().enumerate() {
            let mut b = [0xFFu8; 4];
            let src = &chunk[i * 4..(i * 4 + 4).min(chunk.len())];
            b[..src.len()].copy_from_slice(src);
            *w = u32::from_le_bytes(b);
        }
        swd.write_block32(which, &buf[..n_words])?;
        if running {
            stub_finish(swd, core, r)?;
        }
        for (reg, val) in [
            (0, r.sr),
            (1, which),
            (2, addr + (k * STUB_BUF_LEN) as u32),
            (3, (chunk.len() / 2) as u32),
            (7, 0xFFFF),
            (13, STUB_SP),
            (15, STUB_ADDR),
            (16, 0x0100_0000), // xPSR: Thumb
        ] {
            core.write_reg(swd, reg, val)?;
        }
        core.run_masked(swd)?;
        running = true;
    }
    if running {
        stub_finish(swd, core, r)?;
    }
    Ok(())
}

fn stub_finish(swd: &mut Swd, core: &mut CortexM, r: &Regs) -> Result<()> {
    core.wait_halted(swd, 2000)?;
    if core.read_reg(swd, 3)? != 0 {
        let sr = swd.read32(r.sr)?;
        swd.write32(r.sr, r.errors)?;
        return Err(SwdError::Target(flash_error_text(sr)));
    }
    Ok(())
}

pub const OB_BASE: u32 = 0x1FFF_F800;

/// RDP level-0 key: 0xA5 on STM32F1, 0xAA on F0/F3.
pub fn rdp_key(chip: &Chip) -> u8 {
    match chip.dev_id {
        0x410 | 0x412 | 0x414 | 0x418 | 0x420 | 0x428 | 0x430 => 0xA5,
        _ => 0xAA,
    }
}

/// Rewrite the eight option bytes (RDP, USER, Data0, Data1, WRP0..3) on
/// F0/F1/F3: unlock FPEC + OPTKEYR, erase the option block, program each
/// byte (the FPEC stores the complement itself). Core must be halted.
/// The new values take effect after a reset.
pub fn option_bytes_write(swd: &mut Swd, chip: &Chip, bytes: &[u8; 8]) -> Result<()> {
    if chip.family != Family::F1 {
        return Err(SwdError::Target("option byte programming is only implemented for F0/F1/F3"));
    }
    let r = regs(chip, FLASH_BASE);
    let optkeyr = chip.regs + 0x08;
    const OPTWRE: u32 = 1 << 9;
    unlock(swd, &r)?;
    if swd.read32(r.cr)? & OPTWRE == 0 {
        swd.write32(optkeyr, 0x4567_0123)?;
        swd.write32(optkeyr, 0xCDEF_89AB)?;
        if swd.read32(r.cr)? & OPTWRE == 0 {
            return Err(SwdError::Target("option bytes unlock failed"));
        }
    }
    // OPTER | STRT
    swd.write32(r.cr, OPTWRE | 1 << 5)?;
    swd.write32(r.cr, OPTWRE | 1 << 5 | 1 << 6)?;
    wait_ready(swd, &r, 500)?;
    // OPTPG: RDP must be rewritten first, an erased block means "protected".
    swd.write32(r.cr, OPTWRE | 1 << 4)?;
    let res = (|| {
        for (i, &b) in bytes.iter().enumerate() {
            swd.write16(OB_BASE + 2 * i as u32, b as u16)?;
            wait_ready(swd, &r, 50)?;
        }
        Ok(())
    })();
    swd.write32(r.cr, 0)?;
    swd.write32(r.cr, r.lock)?;
    res
}

/// Program `data` at `addr`; both must be aligned to `chip.write_unit()`.
/// The core must be halted (several drivers run code in target RAM).
pub fn program(swd: &mut Swd, core: &mut CortexM, chip: &Chip, addr: u32, data: &[u8]) -> Result<()> {
    let unit = chip.write_unit();
    if addr as usize % unit != 0 || data.len() % unit != 0 {
        return Err(SwdError::Target("unaligned flash write"));
    }
    match chip.family {
        Family::F1 | Family::F4 | Family::G4 | Family::H7 | Family::U5 | Family::H5 | Family::L0 => {}
        Family::NoFlash => return Err(SwdError::Target("no flash driver for this chip")),
        _ => return vendors::program(swd, core, chip, addr, data),
    }
    // Split at the bank boundary (separate register sets / bank bits).
    let split = match (chip.dev_id, chip.bank2) {
        (0x430, _) => Some(FLASH_BASE + 0x8_0000),
        (_, Some((start, _))) if chip.family == Family::H7 => Some(start),
        _ => None,
    };
    if let Some(split) = split {
        if addr < split && addr + data.len() as u32 > split {
            let n = (split - addr) as usize;
            program(swd, core, chip, addr, &data[..n])?;
            return program(swd, core, chip, split, &data[n..]);
        }
    }
    if chip.family == Family::L0 {
        l0_unlock(swd, chip.regs)?;
        swd.write32(chip.regs + L0_PECR, 0)?;
        for (i, w) in data.chunks(4).enumerate() {
            let v = u32::from_le_bytes([w[0], w[1], w[2], w[3]]);
            if v == 0 {
                continue; // L0/L1 flash erases to 0x00
            }
            swd.write32(addr + 4 * i as u32, v)?;
            l0_wait(swd, chip.regs, 50)?;
        }
        return Ok(());
    }
    let r = regs(chip, addr);
    unlock(swd, &r)?;
    const CHUNK: usize = 256;
    let mut w = [0u32; CHUNK / 4];
    match chip.family {
        Family::F1 => program_f1_stub(swd, core, &r, addr, data)?,
        Family::F4 | Family::G4 => {
            let cr = if chip.family == Family::F4 { 1 << 0 | 2 << 8 } else { 1 << 0 };
            swd.write32(r.cr, cr)?;
            for (k, c) in data.chunks(CHUNK).enumerate() {
                for (i, x) in c.chunks(4).enumerate() {
                    w[i] = u32::from_le_bytes([x[0], x[1], x[2], x[3]]);
                }
                swd.write_block32(addr + (k * CHUNK) as u32, &w[..c.len() / 4])?;
                wait_ready(swd, &r, 500)?;
            }
        }
        Family::H7 | Family::U5 | Family::H5 => {
            // One flash word (H7: 32 B, U5/H5: 16 B, L5: 8 B) at a time, then wait.
            let cr = match chip.family {
                Family::H7 => 1 << 1 | 3 << 4, // PG | PSIZE x64
                Family::H5 => 1 << 1,          // PG
                _ => 1 << 0,                   // U5/L5 PG
            };
            swd.write32(r.cr, cr)?;
            for (k, c) in data.chunks(unit).enumerate() {
                if c.iter().all(|&b| b == 0xFF) {
                    continue;
                }
                for (i, x) in c.chunks(4).enumerate() {
                    w[i] = u32::from_le_bytes([x[0], x[1], x[2], x[3]]);
                }
                swd.write_block32(addr + (k * unit) as u32, &w[..unit / 4])?;
                wait_ready(swd, &r, 100)?;
            }
        }
        _ => unreachable!(),
    }
    swd.write32(r.cr, 0)
}
