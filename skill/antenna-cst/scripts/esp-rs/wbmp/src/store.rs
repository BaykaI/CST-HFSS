//! The last image flashed from the web page, kept in the ESP's own flash
//! (outside the partition table, above the two OTA slots), so the BOOT button
//! can re-flash the target without a phone.

use embassy_sync::blocking_mutex::raw::CriticalSectionRawMutex;
use embassy_sync::signal::Signal;
use esp_bootloader_esp_idf::partitions::FlashStorage;

/// (addr, len) of a successful web flash to copy into the store in the background.
pub static SAVE_REQ: Signal<CriticalSectionRawMutex, (u32, u32)> = Signal::new();

use crate::gdb::{Target, crc32_update};
use crate::swd::SwdError;

const HDR: u32 = 0x0081_0000;
const DATA: u32 = 0x0081_1000;
pub const MAX_LEN: u32 = 0x00FF_000; // ~1 MiB
const MAGIC: &[u8; 4] = b"WIMG";
const CHUNK: usize = 4096;

#[derive(Clone, Copy, Debug)]
pub struct Stored {
    pub addr: u32,
    pub len: u32,
    pub crc: u32,
}

pub fn header(flash: &mut FlashStorage<'static>) -> Option<Stored> {
    let mut h = [0u8; 20];
    flash.read(HDR, &mut h).ok()?;
    if &h[..4] != MAGIC {
        return None;
    }
    let w = |i: usize| u32::from_le_bytes(h[i..i + 4].try_into().unwrap());
    let st = Stored { addr: w(4), len: w(8), crc: w(12) };
    (crc32_update(0xFFFF_FFFF, &h[..16]) == w(16) && st.len > 0 && st.len <= MAX_LEN).then_some(st)
}

/// Copy `len` bytes at `addr` from the target's flash into the store.
pub fn save_from_target(t: &mut Target<'_>, flash: &mut FlashStorage<'static>, addr: u32, len: u32) -> Result<Stored, &'static str> {
    if len == 0 || len > MAX_LEN {
        return Err("image too large to keep on the probe");
    }
    t.swd.connect().map_err(|_| "SWD")?;
    // Invalidate first so a power cut mid-copy never leaves a stale header.
    flash.write(HDR, &[0u8; 4]).map_err(|_| "ESP flash")?;
    let mut buf = [0u8; CHUNK];
    let mut crc = 0xFFFF_FFFF;
    let mut off = 0;
    while off < len {
        let n = ((len - off) as usize).min(CHUNK);
        t.swd.read_mem(addr + off, &mut buf[..n]).map_err(|_| "SWD read")?;
        crc = crc32_update(crc, &buf[..n]);
        flash.write(DATA + off, &buf[..n]).map_err(|_| "ESP flash")?;
        off += n as u32;
    }
    let st = Stored { addr, len, crc };
    let mut h = [0u8; 20];
    h[..4].copy_from_slice(MAGIC);
    h[4..8].copy_from_slice(&addr.to_le_bytes());
    h[8..12].copy_from_slice(&len.to_le_bytes());
    h[12..16].copy_from_slice(&crc.to_le_bytes());
    let hc = crc32_update(0xFFFF_FFFF, &h[..16]);
    h[16..20].copy_from_slice(&hc.to_le_bytes());
    flash.write(HDR, &h).map_err(|_| "ESP flash")?;
    Ok(st)
}

/// Program the stored image into the target, verify and start it.
pub fn flash_to_target(t: &mut Target<'_>, flash: &mut FlashStorage<'static>) -> Result<Stored, SwdError> {
    let st = header(flash).ok_or(SwdError::Target("no image stored on the probe"))?;
    let mut buf = [0u8; CHUNK];
    // Pass 1: make sure the stored copy is intact before touching the target.
    let mut crc = 0xFFFF_FFFF;
    let mut off = 0;
    while off < st.len {
        let n = ((st.len - off) as usize).min(CHUNK);
        flash.read(DATA + off, &mut buf[..n]).map_err(|_| SwdError::Target("ESP flash read"))?;
        crc = crc32_update(crc, &buf[..n]);
        off += n as u32;
    }
    if crc != st.crc {
        return Err(SwdError::Target("stored image is corrupt"));
    }
    // Pass 2: program.
    t.prepare_flash()?;
    t.flash_erase(st.addr, st.len)?;
    off = 0;
    while off < st.len {
        let n = ((st.len - off) as usize).min(CHUNK);
        flash.read(DATA + off, &mut buf[..n]).map_err(|_| SwdError::Target("ESP flash read"))?;
        t.flash_write(st.addr + off, &buf[..n])?;
        off += n as u32;
    }
    t.finish_flash()?;
    if t.crc32(st.addr, st.len)? != st.crc {
        return Err(SwdError::Target("verify failed"));
    }
    t.reset_run()?;
    Ok(st)
}
