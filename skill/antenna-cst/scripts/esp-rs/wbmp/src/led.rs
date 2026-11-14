//! WS2812 status LED via RMT. DevKitC-1 has it on GPIO38 (v1.1) or GPIO48
//! (v1.0); both get the same data, the unused pin is harmless.

use esp_hal::Blocking;
use esp_hal::gpio::Level;
use esp_hal::rmt::{Channel, PulseCode, Tx};

// 80 MHz RMT clock, divider 1 -> 12.5 ns per tick.
const T0H: u16 = 32; // 0.40 us
const T0L: u16 = 68; // 0.85 us
const T1H: u16 = 64; // 0.80 us
const T1L: u16 = 36; // 0.45 us

pub struct Led {
    channels: [Option<Channel<'static, Blocking, Tx>>; 2],
}

impl Led {
    pub fn new(a: Channel<'static, Blocking, Tx>, b: Channel<'static, Blocking, Tx>) -> Self {
        Self { channels: [Some(a), Some(b)] }
    }

    pub fn set(&mut self, r: u8, g: u8, b: u8) {
        let mut data = [PulseCode::end_marker(); 25];
        let grb = (g as u32) << 16 | (r as u32) << 8 | b as u32;
        for i in 0..24 {
            let one = grb & (1 << (23 - i)) != 0;
            data[i] = if one {
                PulseCode::new(Level::High, T1H, Level::Low, T1L)
            } else {
                PulseCode::new(Level::High, T0H, Level::Low, T0L)
            };
        }
        for slot in self.channels.iter_mut() {
            let Some(ch) = slot.take() else { continue };
            *slot = match ch.transmit(&data) {
                Ok(tx) => tx.wait().ok().or(None),
                Err((_, ch)) => Some(ch),
            };
        }
    }
}
