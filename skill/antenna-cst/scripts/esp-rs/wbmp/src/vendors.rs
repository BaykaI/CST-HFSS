//! Non-STM32 targets (all untested on silicon so far, written from the
//! vendors' reference manuals): Nordic nRF51/52, Microchip SAMD21/SAMD5x,
//! NXP Kinetis and LPC (ROM IAP), Raspberry Pi RP2040 (boot ROM), TI TM4C.

use alloc::format;
use alloc::string::String;
use alloc::vec::Vec;

use esp_hal::time::{Duration, Instant};

use crate::cortexm::CortexM;
use crate::stm32::{Block, Chip, Family, uniform};
use crate::swd::{Result, Swd, SwdError};

fn poll(swd: &mut Swd, addr: u32, mask: u32, want: u32, timeout_ms: u64) -> Result<u32> {
    let t0 = Instant::now();
    loop {
        let v = swd.read32(addr)?;
        if v & mask == want {
            return Ok(v);
        }
        if t0.elapsed() > Duration::from_millis(timeout_ms) {
            return Err(SwdError::Timeout);
        }
    }
}

fn words(data: &[u8]) -> Vec<u32> {
    data.chunks(4)
        .map(|c| {
            let mut b = [0xFFu8; 4];
            b[..c.len()].copy_from_slice(c);
            u32::from_le_bytes(b)
        })
        .collect()
}

fn chip(name: String, family: Family, flash_kb: u32, regs: u32, blocks: Vec<Block>) -> Chip {
    let mut c = Chip::new(0, "", family, flash_kb, regs, blocks);
    c.name = name;
    c
}

/// Try each vendor's identification in turn. Every probe reads a register that
/// only exists (with a plausible value) on that vendor's parts.
pub fn identify(swd: &mut Swd, core: &mut CortexM) -> Result<Option<Chip>> {
    let v6m = core.is_v6m();
    let probes: [fn(&mut Swd, &mut CortexM, bool) -> Result<Option<Chip>>; 6] =
        [rp2040_identify, nrf_identify, samd_identify, kinetis_identify, tm4c_identify, lpc_identify];
    for probe in probes {
        match probe(swd, core, v6m) {
            Ok(Some(c)) => return Ok(Some(c)),
            _ => continue,
        }
    }
    Ok(None)
}

pub fn erase_block(swd: &mut Swd, core: &mut CortexM, c: &Chip, idx: usize) -> Result<()> {
    let b = c.blocks[idx];
    match c.family {
        Family::Nrf => nrf_erase(swd, c, b.start),
        Family::SamD21 => samd21_cmd(swd, c, b.start, 0x02), // ER: erase row
        Family::SamD51 => samd51_cmd(swd, c, b.start, 0x01), // EB: erase block
        Family::Kinetis => kinetis_cmd(swd, c, 0x09, b.start, None),
        Family::Tm4c => tm4c_erase(swd, c, b.start, 1 << 1),
        Family::Lpc => lpc_erase(swd, core, c, idx, idx),
        Family::Rp2040 => rp2040_op(swd, core, c, RpOp::Erase(b.start - RP_XIP, b.size)),
        _ => Err(SwdError::Target("not a vendor family")),
    }
}

/// Whole-chip erase. Ok(false) = no special command, caller erases block by block.
pub fn mass_erase(swd: &mut Swd, core: &mut CortexM, c: &Chip) -> Result<bool> {
    match c.family {
        Family::Nrf => {
            swd.write32(NVMC + 0x504, 2)?; // CONFIG = EEN
            swd.write32(NVMC + 0x50C, 1)?; // ERASEALL
            let r = poll(swd, NVMC + 0x400, 1, 1, 30_000);
            swd.write32(NVMC + 0x504, 0)?;
            r.map(|_| true)
        }
        Family::Kinetis => kinetis_cmd(swd, c, 0x44, 0, None).map(|_| true), // erase all blocks
        Family::Tm4c => {
            tm4c_erase(swd, c, 0, 1 << 2)?; // MERASE
            Ok(true)
        }
        Family::Lpc => {
            let last = c.blocks.len() - 1;
            lpc_erase(swd, core, c, 0, last).map(|_| true)
        }
        Family::Rp2040 => {
            let size = c.flash_end() - RP_XIP;
            rp2040_op(swd, core, c, RpOp::Erase(0, size)).map(|_| true)
        }
        _ => Ok(false),
    }
}

pub fn program(swd: &mut Swd, core: &mut CortexM, c: &Chip, addr: u32, data: &[u8]) -> Result<()> {
    match c.family {
        Family::Nrf => nrf_program(swd, addr, data),
        Family::SamD21 | Family::SamD51 => samd_program(swd, c, addr, data),
        Family::Kinetis => kinetis_program(swd, c, addr, data),
        Family::Tm4c => tm4c_program(swd, c, addr, data),
        Family::Lpc => lpc_program(swd, core, c, addr, data),
        Family::Rp2040 => {
            for (k, chunk) in data.chunks(RP_BUF_LEN).enumerate() {
                rp2040_op(swd, core, c, RpOp::Program(addr + (k * RP_BUF_LEN) as u32 - RP_XIP, chunk))?;
            }
            Ok(())
        }
        _ => Err(SwdError::Target("not a vendor family")),
    }
}

// ============================================================ Nordic nRF51/52

const NVMC: u32 = 0x4001_E000;
const FICR: u32 = 0x1000_0000;

fn nrf_identify(swd: &mut Swd, _core: &mut CortexM, v6m: bool) -> Result<Option<Chip>> {
    let page = swd.read32(FICR + 0x10)?; // CODEPAGESIZE
    let pages = swd.read32(FICR + 0x14)?; // CODESIZE
    if !matches!(page, 1024 | 4096) || !(16..=1024).contains(&pages) {
        return Ok(None);
    }
    let name = if v6m {
        String::from("nRF51")
    } else {
        match swd.read32(FICR + 0x100) {
            Ok(part) if (0x5_2000..0x5_3000).contains(&part) => format!("nRF{:x}", part),
            _ => String::from("nRF52"),
        }
    };
    let total = page * pages;
    let mut c = chip(name, Family::Nrf, total / 1024, NVMC, uniform(0, total, page));
    c.aux[0] = 4;
    Ok(Some(c))
}

fn nrf_erase(swd: &mut Swd, _c: &Chip, addr: u32) -> Result<()> {
    swd.write32(NVMC + 0x504, 2)?; // CONFIG = EEN
    swd.write32(NVMC + 0x508, addr)?; // ERASEPAGE
    let r = poll(swd, NVMC + 0x400, 1, 1, 500);
    swd.write32(NVMC + 0x504, 0)?;
    r.map(|_| ())
}

fn nrf_program(swd: &mut Swd, addr: u32, data: &[u8]) -> Result<()> {
    swd.write32(NVMC + 0x504, 1)?; // CONFIG = WEN
    let w = words(data);
    let r = (|| {
        for (k, chunk) in w.chunks(64).enumerate() {
            // The NVMC stalls the bus while a word is being written.
            swd.write_block32(addr + (k * 256) as u32, chunk)?;
            poll(swd, NVMC + 0x400, 1, 1, 500)?;
        }
        Ok(())
    })();
    swd.write32(NVMC + 0x504, 0)?;
    r
}

/// nRF52 APPROTECT recovery through the CTRL-AP (AP #1): erases everything.
pub fn nrf_recover(swd: &mut Swd) -> Result<()> {
    let idr = swd.ap_read(1, 0xFC)?;
    if idr != 0x0288_0000 {
        return Err(SwdError::Target("no Nordic CTRL-AP (not an nRF52?)"));
    }
    swd.ap_write(1, 0x04, 1)?; // ERASEALL
    let t0 = Instant::now();
    while swd.ap_read(1, 0x08)? != 0 {
        if t0.elapsed() > Duration::from_millis(30_000) {
            return Err(SwdError::Timeout);
        }
    }
    swd.ap_write(1, 0x00, 1)?; // RESET
    swd.ap_write(1, 0x00, 0)?;
    swd.ap_write(1, 0x04, 0)?;
    Ok(())
}

// ============================================================ Microchip SAMD

const DSU_DID: u32 = 0x4100_2018;
const NVMCTRL: u32 = 0x4100_4000;

fn samd_identify(swd: &mut Swd, _core: &mut CortexM, _v6m: bool) -> Result<Option<Chip>> {
    let did = swd.read32(DSU_DID)?;
    let processor = did >> 28;
    let family = (did >> 23) & 0x1F;
    let series = (did >> 16) & 0x3F;
    if family > 2 || !(processor == 1 || processor == 6) {
        return Ok(None);
    }
    let param = swd.read32(NVMCTRL + 0x08)?;
    let pages = param & 0xFFFF;
    let page = 8u32 << ((param >> 16) & 7);
    let total = pages * page;
    if pages == 0 || total == 0 || total > 2 * 1024 * 1024 {
        return Ok(None);
    }
    if processor == 1 {
        // SAMD21/DA1/L21/C21 (Cortex-M0+): erase unit = row = 4 pages.
        let fam = ["SAMD/R", "SAML", "SAMC"][family as usize];
        let mut c = chip(format!("{}2x (series {})", fam, series), Family::SamD21, total / 1024, NVMCTRL, uniform(0, total, page * 4));
        c.aux[0] = page;
        Ok(Some(c))
    } else {
        // SAMD5x/E5x (Cortex-M4F): erase unit = block = 16 pages (8 KiB).
        let mut c = chip(format!("SAMD5x/E5x (series {})", series), Family::SamD51, total / 1024, NVMCTRL, uniform(0, total, page * 16));
        c.aux[0] = page;
        Ok(Some(c))
    }
}

fn samd21_wait(swd: &mut Swd) -> Result<()> {
    let flag = poll(swd, NVMCTRL + 0x14, 1, 1, 1000)?; // INTFLAG.READY
    let status = swd.read32(NVMCTRL + 0x18)? & 0xFFFF;
    if flag & 2 != 0 || status & 0x1C != 0 {
        swd.write32(NVMCTRL + 0x18, 0x1C)?;
        swd.write32(NVMCTRL + 0x14, 2)?;
        return Err(SwdError::Target(if status & 0x08 != 0 { "region locked" } else { "NVM error" }));
    }
    Ok(())
}

fn samd21_cmd(swd: &mut Swd, _c: &Chip, addr: u32, cmd: u32) -> Result<()> {
    samd21_wait(swd)?;
    swd.write32(NVMCTRL + 0x1C, addr >> 1)?; // ADDR: 16-bit word address
    swd.write32(NVMCTRL, 0xA5 << 8 | cmd)?;
    samd21_wait(swd)
}

fn samd51_wait(swd: &mut Swd) -> Result<()> {
    poll(swd, NVMCTRL + 0x10, 1, 1, 1000)?; // STATUS.READY (16-bit at 0x12 -> bit 16 of word 0x10)
    let flags = swd.read32(NVMCTRL + 0x10)? & 0xFFFF; // INTFLAG
    if flags & 0x007E != 0 {
        swd.write32(NVMCTRL + 0x10, 0xFFFF)?;
        return Err(SwdError::Target("NVM error"));
    }
    Ok(())
}

fn samd51_ready(swd: &mut Swd) -> Result<()> {
    // STATUS is the upper half-word of the word at 0x10.
    poll(swd, NVMCTRL + 0x10, 1 << 16, 1 << 16, 1000).map(|_| ())
}

fn samd51_cmd(swd: &mut Swd, _c: &Chip, addr: u32, cmd: u32) -> Result<()> {
    samd51_ready(swd)?;
    swd.write16(NVMCTRL + 0x10, 0xFFFF)?; // clear INTFLAG (DONE and errors)
    swd.write32(NVMCTRL + 0x14, addr)?; // ADDR: byte address
    swd.write32(NVMCTRL + 0x04, 0xA5 << 8 | cmd)?; // CTRLB
    samd51_ready(swd)?;
    samd51_wait(swd)
}

fn samd_program(swd: &mut Swd, c: &Chip, addr: u32, data: &[u8]) -> Result<()> {
    let page = c.aux[0] as usize;
    if c.family == Family::SamD21 {
        // Manual page writes: CTRLB.MANW = 1.
        let ctrlb = swd.read32(NVMCTRL + 0x04)?;
        swd.write32(NVMCTRL + 0x04, ctrlb | 1 << 7)?;
    } else {
        // CTRLA.WMODE = MAN (0).
        let ctrla = swd.read32(NVMCTRL)?;
        swd.write32(NVMCTRL, ctrla & !(3 << 4))?;
    }
    for (k, chunk) in data.chunks(page).enumerate() {
        if chunk.iter().all(|&b| b == 0xFF) {
            continue;
        }
        let a = addr + (k * page) as u32;
        if c.family == Family::SamD21 {
            samd21_cmd(swd, c, a, 0x44)?; // PBC: page buffer clear
            swd.write_block32(a, &words(chunk))?;
            samd21_cmd(swd, c, a, 0x04)?; // WP
        } else {
            samd51_cmd(swd, c, a, 0x15)?; // PBC
            swd.write_block32(a, &words(chunk))?;
            samd51_cmd(swd, c, a, 0x03)?; // WP
        }
    }
    Ok(())
}

// ============================================================ NXP Kinetis

const FTF: u32 = 0x4002_0000;
const SIM_FCFG1: u32 = 0x4004_804C;

fn kinetis_identify(swd: &mut Swd, _core: &mut CortexM, v6m: bool) -> Result<Option<Chip>> {
    // Kinetis parts carry the MDM-AP as AP #1.
    let idr = swd.ap_read(1, 0xFC)?;
    if idr != 0x001C_0000 && idr != 0x001C_0020 {
        return Ok(None);
    }
    let fcfg1 = swd.read32(SIM_FCFG1)?;
    let pfsize = (fcfg1 >> 24) & 0xF;
    let kb = if pfsize == 0xF { 1024 } else { 8u32 << ((pfsize + 1) / 2) };
    let (sector, unit, name) = if v6m {
        (1024, 4, "Kinetis KL (FTFA)")
    } else if kb >= 1024 {
        (4096, 8, "Kinetis K (FTFE)")
    } else {
        (2048, 4, "Kinetis K (FTFA/FTFL)")
    };
    let mut c = chip(String::from(name), Family::Kinetis, kb, FTF, uniform(0, kb * 1024, sector));
    c.aux[0] = unit;
    Ok(Some(c))
}

/// Run one FTFx command. `data` fills FCCOB4..B (longword or phrase).
fn kinetis_cmd(swd: &mut Swd, _c: &Chip, cmd: u32, addr: u32, data: Option<(u32, u32)>) -> Result<()> {
    poll(swd, FTF, 0x80, 0x80, 1000)?; // CCIF: idle
    swd.write8(FTF, 0x30)?; // clear ACCERR | FPVIOL
    swd.write32(FTF + 0x04, cmd << 24 | (addr & 0x00FF_FFFF))?;
    if let Some((w0, w1)) = data {
        swd.write32(FTF + 0x08, w0)?;
        swd.write32(FTF + 0x0C, w1)?;
    }
    swd.write8(FTF, 0x80)?; // launch
    let st = poll(swd, FTF, 0x80, 0x80, 30_000)? & 0xFF;
    if st & 0x71 != 0 {
        return Err(SwdError::Target(if st & 0x10 != 0 { "flash protected" } else { "flash command error" }));
    }
    Ok(())
}

fn kinetis_program(swd: &mut Swd, c: &Chip, addr: u32, data: &[u8]) -> Result<()> {
    let w = words(data);
    if c.aux[0] == 8 {
        for (i, p) in w.chunks(2).enumerate() {
            if p[0] == 0xFFFF_FFFF && p[1] == 0xFFFF_FFFF {
                continue;
            }
            // FCCOB4..7 = bytes 3..0 of the first word, FCCOB8..B = second word.
            kinetis_cmd(swd, c, 0x07, addr + 8 * i as u32, Some((p[0], p[1])))?;
        }
    } else {
        for (i, &v) in w.iter().enumerate() {
            if v != 0xFFFF_FFFF {
                kinetis_cmd(swd, c, 0x06, addr + 4 * i as u32, Some((v, 0)))?;
            }
        }
    }
    Ok(())
}

/// Kinetis unsecure/mass erase through the MDM-AP (AP #1).
pub fn kinetis_mass_erase_mdm(swd: &mut Swd) -> Result<()> {
    swd.ap_write(1, 0x04, 1)?; // CONTROL: flash mass erase in progress
    let t0 = Instant::now();
    while swd.ap_read(1, 0x04)? & 1 != 0 {
        if t0.elapsed() > Duration::from_millis(30_000) {
            return Err(SwdError::Timeout);
        }
    }
    Ok(())
}

// ============================================================ TI TM4C

const SYSCTL_DID0: u32 = 0x400F_E000;
const FLASH_CTRL: u32 = 0x400F_D000;

fn tm4c_identify(swd: &mut Swd, _core: &mut CortexM, v6m: bool) -> Result<Option<Chip>> {
    if v6m {
        return Ok(None);
    }
    let did0 = swd.read32(SYSCTL_DID0)?;
    let class = (did0 >> 16) & 0xFF;
    if (did0 >> 28) & 7 != 1 || !(class == 0x05 || class == 0x0A) {
        return Ok(None);
    }
    let did1 = swd.read32(SYSCTL_DID0 + 4)?;
    let fsize = swd.read32(FLASH_CTRL + 0xFC0)? & 0xFFFF;
    let total = (fsize + 1) * 2048;
    let (page, name) = if class == 0x0A { (16 * 1024, "TM4C129") } else { (1024, "TM4C123") };
    let mut c = chip(format!("{} (part 0x{:02x})", name, (did1 >> 16) & 0xFF), Family::Tm4c, total / 1024, FLASH_CTRL, uniform(0, total, page));
    c.aux[0] = 4;
    Ok(Some(c))
}

fn tm4c_key(swd: &mut Swd) -> Result<u32> {
    // FLASH BOOTCFG.KEY: 1 -> 0xA442, 0 -> 0x71D5.
    let bootcfg = swd.read32(FLASH_CTRL + 0x1D0)?;
    Ok(if bootcfg & 1 << 4 != 0 { 0xA442 } else { 0x71D5 } << 16)
}

fn tm4c_erase(swd: &mut Swd, _c: &Chip, addr: u32, bit: u32) -> Result<()> {
    let key = tm4c_key(swd)?;
    swd.write32(FLASH_CTRL, addr)?; // FMA
    swd.write32(FLASH_CTRL + 0x08, key | bit)?; // FMC
    poll(swd, FLASH_CTRL + 0x08, bit, 0, 30_000).map(|_| ())
}

fn tm4c_program(swd: &mut Swd, _c: &Chip, addr: u32, data: &[u8]) -> Result<()> {
    let key = tm4c_key(swd)?;
    for (i, v) in words(data).into_iter().enumerate() {
        if v == 0xFFFF_FFFF {
            continue;
        }
        swd.write32(FLASH_CTRL, addr + 4 * i as u32)?; // FMA
        swd.write32(FLASH_CTRL + 0x04, v)?; // FMD
        swd.write32(FLASH_CTRL + 0x08, key | 1)?; // FMC.WRITE
        poll(swd, FLASH_CTRL + 0x08, 1, 0, 100)?;
    }
    let ris = swd.read32(FLASH_CTRL + 0x0C)?; // FCRIS
    if ris & 0x2 != 0 {
        swd.write32(FLASH_CTRL + 0x14, 0x2)?; // FCMISC
        return Err(SwdError::Target("flash write-protected"));
    }
    Ok(())
}

// ============================================================ NXP LPC (IAP)

const LPC_IAP: u32 = 0x1FFF_1FF1;
const LPC_RAM: u32 = 0x1000_0000;
const LPC_CMD: u32 = LPC_RAM;
const LPC_RES: u32 = LPC_RAM + 0x20;
const LPC_BKPT: u32 = LPC_RAM + 0x40;
const LPC_BUF: u32 = LPC_RAM + 0x80;
const LPC_SP: u32 = LPC_RAM + 0x380;

fn lpc_iap(swd: &mut Swd, core: &mut CortexM, cmd: &[u32]) -> Result<[u32; 5]> {
    swd.write32(LPC_BKPT, 0xBE00_BE00)?;
    swd.write_block32(LPC_CMD, cmd)?;
    core.call(swd, LPC_IAP, &[LPC_CMD, LPC_RES], LPC_SP, LPC_BKPT, 5000)?;
    let mut r = [0u32; 5];
    swd.read_block32(LPC_RES, &mut r)?;
    Ok(r)
}

fn lpc_check(r: [u32; 5]) -> Result<[u32; 5]> {
    match r[0] {
        0 => Ok(r),
        9 => Err(SwdError::Target("IAP: sector not prepared")),
        11 => Err(SwdError::Target("IAP: busy")),
        _ => Err(SwdError::Target("IAP command failed")),
    }
}

/// First invalid flash address, found by reading until the bus faults.
fn lpc_flash_size(swd: &mut Swd) -> u32 {
    let mut size = 4 * 1024;
    while size < 1024 * 1024 && swd.read32(size).is_ok() {
        size *= 2;
    }
    size
}

fn lpc_identify(swd: &mut Swd, core: &mut CortexM, v6m: bool) -> Result<Option<Chip>> {
    // LPC8xx: DEVICE_ID at 0x400483F8, LPC11xx/13xx: 0x400483F4; LPC17xx: IAP only.
    let lpc8 = swd.read32(0x4004_83F8).ok().filter(|&v| (0x8100..0x8300).contains(&v));
    let lpc11 = swd.read32(0x4004_83F4).ok().filter(|&v| v != 0 && v != 0xFFFF_FFFF);
    let rom = swd.read32(LPC_IAP & !3).ok().filter(|&v| v != 0 && v != 0xFFFF_FFFF);
    if rom.is_none() || (lpc8.is_none() && lpc11.is_none() && v6m) {
        return Ok(None);
    }
    let part = lpc_check(lpc_iap(swd, core, &[54, 0, 0, 0, 0])?)?[1];
    let total = lpc_flash_size(swd);
    let (blocks, name, cclk) = if lpc8.is_some() {
        (uniform(0, total, 1024), format!("LPC8xx (part 0x{:08x})", part), 12_000)
    } else if lpc11.is_some() {
        (uniform(0, total, 4096), format!("LPC11xx/13xx (part 0x{:08x})", part), 12_000)
    } else if matches!(part >> 24, 0x25 | 0x26 | 0x48) {
        // LPC17xx/LPC40xx: 16 x 4 KiB, then 32 KiB sectors.
        let mut b = uniform(0, total.min(64 * 1024), 4096);
        let mut a = 64 * 1024;
        while a < total {
            b.push(Block { start: a, size: 32 * 1024 });
            a += 32 * 1024;
        }
        (b, format!("LPC17xx/40xx (part 0x{:08x})", part), 4_000)
    } else {
        return Ok(None);
    };
    let mut c = chip(name, Family::Lpc, total / 1024, 0, blocks);
    c.aux[0] = 256;
    c.aux[1] = cclk;
    Ok(Some(c))
}

fn lpc_erase(swd: &mut Swd, core: &mut CortexM, c: &Chip, first: usize, last: usize) -> Result<()> {
    lpc_check(lpc_iap(swd, core, &[50, first as u32, last as u32, 0, 0])?)?;
    lpc_check(lpc_iap(swd, core, &[52, first as u32, last as u32, c.aux[1], 0])?)?;
    Ok(())
}

fn lpc_program(swd: &mut Swd, core: &mut CortexM, c: &Chip, addr: u32, data: &[u8]) -> Result<()> {
    for (k, chunk) in data.chunks(256).enumerate() {
        let a = addr + (k * 256) as u32;
        let mut w = words(chunk);
        w.resize(64, 0xFFFF_FFFF);
        if a == 0 {
            // Vector 7 = two's complement of the sum of vectors 0..6, or the
            // boot ROM will not start the user code.
            let sum = w[..7].iter().fold(0u32, |s, &v| s.wrapping_add(v));
            w[7] = 0u32.wrapping_sub(sum);
        }
        let sector = c.blocks.iter().position(|b| a >= b.start && a < b.start + b.size).unwrap_or(0) as u32;
        swd.write_block32(LPC_BUF, &w)?;
        lpc_check(lpc_iap(swd, core, &[50, sector, sector, 0, 0])?)?;
        lpc_check(lpc_iap(swd, core, &[51, a, LPC_BUF, 256, c.aux[1]])?)?;
    }
    Ok(())
}

// ============================================================ Raspberry Pi RP2040

pub const RP2040_TARGETSEL: u32 = 0x0100_2927;
const RP_XIP: u32 = 0x1000_0000;
const RP_BKPT: u32 = 0x2000_0000;
const RP_BUF: u32 = 0x2000_0100;
const RP_BUF_LEN: usize = 4096;
const RP_SP: u32 = 0x2004_1F00;

fn rp2040_identify(swd: &mut Swd, _core: &mut CortexM, _v6m: bool) -> Result<Option<Chip>> {
    // SYSINFO CHIP_ID: PART 0x0002, MANUFACTURER 0x927.
    let id = swd.read32(0x4000_0000)?;
    if id & 0x0FFF_FFFF != 0x0000_2927 {
        return Ok(None);
    }
    // External QSPI flash; assume 2 MiB (Pico), erased in 4 KiB sectors.
    let total = 2 * 1024 * 1024;
    let mut c = chip(format!("RP2040 rev B{}", id >> 28), Family::Rp2040, total / 1024, 0, uniform(RP_XIP, total, 4096));
    c.aux[0] = 256;
    Ok(Some(c))
}

/// Boot ROM function by its two-letter tag (table at *0x14, u16 pointers).
fn rp_rom_fn(swd: &mut Swd, tag: &[u8; 2]) -> Result<u32> {
    let table = swd.read32(0x14)? & 0xFFFF;
    let code = tag[0] as u32 | (tag[1] as u32) << 8;
    let mut a = table;
    for _ in 0..64 {
        let e = swd.read32(a & !3)?;
        let e = if a & 2 != 0 { e >> 16 } else { e & 0xFFFF };
        let f = swd.read32((a + 2) & !3)?;
        let f = if (a + 2) & 2 != 0 { f >> 16 } else { f & 0xFFFF };
        if e == 0 {
            break;
        }
        if e == code {
            return Ok(f);
        }
        a += 4;
    }
    Err(SwdError::Target("RP2040 boot ROM function not found"))
}

enum RpOp<'a> {
    Erase(u32, u32),
    Program(u32, &'a [u8]),
}

fn rp2040_op(swd: &mut Swd, core: &mut CortexM, _c: &Chip, op: RpOp<'_>) -> Result<()> {
    swd.write32(RP_BKPT, 0xBE00_BE00)?;
    let f = |swd: &mut Swd, t: &[u8; 2]| rp_rom_fn(swd, t);
    let (conn, exit, flush, xip) = (f(swd, b"IF")?, f(swd, b"EX")?, f(swd, b"FC")?, f(swd, b"CX")?);
    core.call(swd, conn, &[], RP_SP, RP_BKPT, 1000)?;
    core.call(swd, exit, &[], RP_SP, RP_BKPT, 1000)?;
    match op {
        RpOp::Erase(off, len) => {
            let erase = f(swd, b"RE")?;
            core.call(swd, erase, &[off, len, 1 << 16, 0xD8], RP_SP, RP_BKPT, 60_000)?;
        }
        RpOp::Program(off, data) => {
            let prog = f(swd, b"RP")?;
            swd.write_block32(RP_BUF, &words(data))?;
            core.call(swd, prog, &[off, RP_BUF, data.len() as u32], RP_SP, RP_BKPT, 5000)?;
        }
    }
    core.call(swd, flush, &[], RP_SP, RP_BKPT, 1000)?;
    core.call(swd, xip, &[], RP_SP, RP_BKPT, 1000)?;
    Ok(())
}
