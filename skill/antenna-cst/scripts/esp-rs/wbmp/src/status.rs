//! Probe state for the on-board RGB LED.

use core::sync::atomic::{AtomicBool, AtomicU32, Ordering};

use embassy_time::Instant;

/// Station side has an IP address.
pub static STA_UP: AtomicBool = AtomicBool::new(false);
/// A flash / erase / OTA operation or GDB session is in progress.
pub static BUSY: AtomicU32 = AtomicU32::new(0);
/// Last failure time (seconds since boot + 1); 0 = none.
static ERROR_AT: AtomicU32 = AtomicU32::new(0);

pub fn fail() {
    ERROR_AT.store(Instant::now().as_secs() as u32 + 1, Ordering::Relaxed);
}

pub fn recent_error(window_s: u32) -> bool {
    let at = ERROR_AT.load(Ordering::Relaxed);
    at != 0 && (Instant::now().as_secs() as u32 + 1).saturating_sub(at) < window_s
}

pub fn is_busy() -> bool {
    BUSY.load(Ordering::Relaxed) > 0
}

/// RAII marker for "busy" (LED shows yellow while any guard lives).
pub struct Busy;

impl Busy {
    pub fn new() -> Self {
        BUSY.fetch_add(1, Ordering::Relaxed);
        Busy
    }
}

impl Default for Busy {
    fn default() -> Self {
        Self::new()
    }
}

impl Drop for Busy {
    fn drop(&mut self) {
        BUSY.fetch_sub(1, Ordering::Relaxed);
    }
}
