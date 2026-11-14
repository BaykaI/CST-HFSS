//! Serial (production) mode: the probe is powered from the target's 3.3 V,
//! so every power-up is a new board. Flash the image stored on the probe
//! (see [`crate::store`]) right away, without bringing the radio up: no Wi-Fi
//! dependency, and no radio inrush current on the target's regulator.

use esp_bootloader_esp_idf::partitions::FlashStorage;

use crate::gdb::Target;
use crate::store;
use crate::swd::SwdError;

#[derive(Debug)]
pub enum Outcome {
    /// The target already holds exactly the stored image: nothing written.
    UpToDate,
    /// Erased, programmed, verified and started.
    Flashed,
    /// No image stored on the probe yet.
    NoImage,
    /// SWD did not come up (target still booting, wiring, SWD disabled by firmware).
    NoTarget(SwdError),
    /// Programming or verification failed.
    Failed(SwdError),
}

/// One attempt: compare the target's flash with the stored image and
/// program it only when it differs.
pub fn run_once(t: &mut Target<'_>, flash: &mut FlashStorage<'static>) -> Outcome {
    let Some(st) = store::header(flash) else { return Outcome::NoImage };
    if let Err(e) = t.swd.connect() {
        return Outcome::NoTarget(e);
    }
    // Reading does not stop the core: an already flashed board keeps running.
    if matches!(t.crc32(st.addr, st.len), Ok(c) if c == st.crc) {
        return Outcome::UpToDate;
    }
    match store::flash_to_target(t, flash) {
        Ok(_) => Outcome::Flashed,
        Err(e) => Outcome::Failed(e),
    }
}
