//! Persistent probe settings in the `nvs` partition (first 4 KiB sector).
//!
//! Layout: "WBM1" | len u16 | payload | crc32(payload). The payload is a list of
//! `key=value` lines (values percent-encoded), so adding fields stays
//! backwards compatible.

use alloc::format;
use alloc::string::String;
use alloc::vec::Vec;

use esp_bootloader_esp_idf::partitions::FlashStorage;
use log::{info, warn};

use crate::gdb::crc32_update;

/// Start of the `nvs` partition (see partitions.csv).
pub const CONFIG_ADDR: u32 = 0x9000;
const MAGIC: &[u8; 4] = b"WBM1";
pub const MAX_NETS: usize = 4;

#[derive(Clone, Debug, PartialEq)]
pub struct Net {
    pub ssid: String,
    pub pass: String,
}

#[derive(Clone, Debug, PartialEq)]
pub struct Settings {
    /// mDNS host name (`<name>.local`) and AP SSID suffix.
    pub name: String,
    pub nets: Vec<Net>,
    pub swd_delay: u32,
    pub swd_drive: u8,
    pub swd_swap: bool,
    pub uart_baud: u32,
    /// Serial (production) mode: flash the stored image on every power-up, no Wi-Fi.
    pub serial_mode: bool,
    /// What the network COM port's DTR/RTS lines drive: 0 nothing,
    /// 1 STM32 (RTS -> NRST, DTR -> BOOT0), 2 Arduino (DTR edge -> reset pulse).
    pub com_ctl: u8,
    /// Target over-current trip, mA (0 = off), and the INA219 shunt, mΩ.
    pub ilimit_ma: u32,
    pub shunt_mohm: u32,
}

impl Settings {
    pub fn defaults(ssid: &str, pass: &str) -> Self {
        let mut nets = Vec::new();
        if !ssid.is_empty() {
            nets.push(Net { ssid: ssid.into(), pass: pass.into() });
        }
        Self { name: "wbmp".into(), nets, swd_delay: 2, swd_drive: 0, swd_swap: false, uart_baud: 115_200, serial_mode: false, com_ctl: 0, ilimit_ma: 0, shunt_mohm: 100 }
    }

    pub fn load(flash: &mut FlashStorage<'static>, fallback: Settings) -> Settings {
        let mut head = [0u8; 6];
        if flash.read(CONFIG_ADDR, &mut head).is_err() || &head[..4] != MAGIC {
            info!("config: none stored, using defaults");
            return fallback;
        }
        let len = u16::from_le_bytes([head[4], head[5]]) as usize;
        if len > 3000 {
            warn!("config: bad length");
            return fallback;
        }
        let mut body = alloc::vec![0u8; len + 4];
        if flash.read(CONFIG_ADDR + 6, &mut body).is_err() {
            return fallback;
        }
        let crc = u32::from_le_bytes(body[len..].try_into().unwrap());
        if crc32_update(0xFFFF_FFFF, &body[..len]) != crc {
            warn!("config: CRC mismatch, using defaults");
            return fallback;
        }
        let text = core::str::from_utf8(&body[..len]).unwrap_or("");
        let mut s = Settings { nets: Vec::new(), ..fallback.clone() };
        for line in text.lines() {
            let Some((k, v)) = line.split_once('=') else { continue };
            let v = url_decode(v);
            match k {
                "name" if !v.is_empty() => s.name = v,
                "net" => {
                    if let Some((ssid, pass)) = line[4..].split_once('&') {
                        s.nets.push(Net { ssid: url_decode(ssid), pass: url_decode(pass) });
                    }
                }
                "swd_delay" => s.swd_delay = v.parse().unwrap_or(s.swd_delay),
                "swd_drive" => s.swd_drive = v.parse().unwrap_or(s.swd_drive),
                "swd_swap" => s.swd_swap = v == "1",
                "uart_baud" => s.uart_baud = v.parse().unwrap_or(s.uart_baud),
                "serial_mode" => s.serial_mode = v == "1",
                "com_ctl" => s.com_ctl = v.parse().unwrap_or(0).min(2),
                "ilimit_ma" => s.ilimit_ma = v.parse().unwrap_or(0),
                "shunt_mohm" => s.shunt_mohm = v.parse().unwrap_or(100).max(1),
                _ => {}
            }
        }
        // The build-time network stays as a last resort.
        for n in fallback.nets {
            if !s.nets.iter().any(|x| x.ssid == n.ssid) && s.nets.len() < MAX_NETS {
                s.nets.push(n);
            }
        }
        info!("config: loaded, {} network(s)", s.nets.len());
        s
    }

    pub fn save(&self, flash: &mut FlashStorage<'static>) -> Result<(), &'static str> {
        let mut text = format!("name={}\n", url_encode(&self.name));
        for n in self.nets.iter().take(MAX_NETS) {
            text += &format!("net={}&{}\n", url_encode(&n.ssid), url_encode(&n.pass));
        }
        text += &format!(
            "swd_delay={}\nswd_drive={}\nswd_swap={}\nuart_baud={}\nserial_mode={}\ncom_ctl={}\nilimit_ma={}\nshunt_mohm={}\n",
            self.swd_delay, self.swd_drive, self.swd_swap as u8, self.uart_baud, self.serial_mode as u8, self.com_ctl,
            self.ilimit_ma, self.shunt_mohm
        );
        let body = text.as_bytes();
        let mut blob = Vec::with_capacity(body.len() + 10);
        blob.extend_from_slice(MAGIC);
        blob.extend_from_slice(&(body.len() as u16).to_le_bytes());
        blob.extend_from_slice(body);
        blob.extend_from_slice(&crc32_update(0xFFFF_FFFF, body).to_le_bytes());
        flash.write(CONFIG_ADDR, &blob).map_err(|_| "flash write failed")
    }
}

pub fn url_decode(s: &str) -> String {
    let b = s.as_bytes();
    let mut out = Vec::with_capacity(b.len());
    let mut i = 0;
    while i < b.len() {
        match b[i] {
            b'+' => out.push(b' '),
            b'%' if i + 2 < b.len() => {
                let h = core::str::from_utf8(&b[i + 1..i + 3]).ok().and_then(|x| u8::from_str_radix(x, 16).ok());
                match h {
                    Some(v) => {
                        out.push(v);
                        i += 2;
                    }
                    None => out.push(b'%'),
                }
            }
            c => out.push(c),
        }
        i += 1;
    }
    String::from_utf8(out).unwrap_or_default()
}

pub fn url_encode(s: &str) -> String {
    let mut out = String::new();
    for &c in s.as_bytes() {
        if c.is_ascii_alphanumeric() || b"-_.~".contains(&c) {
            out.push(c as char);
        } else {
            out += &format!("%{:02X}", c);
        }
    }
    out
}

pub fn json_str(s: &str) -> String {
    let mut out = String::from("\"");
    for c in s.chars() {
        match c {
            '"' => out.push_str("\\\""),
            '\\' => out.push_str("\\\\"),
            c if (c as u32) < 0x20 => out += &format!("\\u{:04x}", c as u32),
            c => out.push(c),
        }
    }
    out.push('"');
    out
}
