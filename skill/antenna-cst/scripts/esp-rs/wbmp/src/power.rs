//! Target power: a load switch on GPIO15 (high = target powered) and an
//! INA219 current/voltage monitor on I2C (SDA GPIO4, SCL GPIO5, address 0x40).
//!
//! Both are optional hardware. Without an INA219 the readings report
//! `ina: false`; without a switch GPIO15 simply toggles an unconnected pin.

use core::sync::atomic::{AtomicBool, AtomicI32, AtomicU32, Ordering};

/// Target power switch state (what GPIO15 drives).
pub static ON: AtomicBool = AtomicBool::new(true);
/// Requested switch state; the power task applies it.
pub static WANT_ON: AtomicBool = AtomicBool::new(true);
/// INA219 answered on the bus.
pub static INA: AtomicBool = AtomicBool::new(false);
/// Last bus voltage, mV.
pub static BUS_MV: AtomicU32 = AtomicU32::new(0);
/// Last current, µA (signed: back-feed shows negative).
pub static CUR_UA: AtomicI32 = AtomicI32::new(0);
/// Peak current since the last reset, µA.
pub static PEAK_UA: AtomicI32 = AtomicI32::new(0);
/// Over-current trip limit, mA (0 = off) and shunt, mΩ (from the settings).
pub static LIMIT_MA: AtomicU32 = AtomicU32::new(0);
pub static SHUNT_MOHM: AtomicU32 = AtomicU32::new(100);
/// Set when the limit switched the target off.
pub static TRIPPED: AtomicBool = AtomicBool::new(false);

pub const INA219_ADDR: u8 = 0x40;
pub const REG_CONFIG: u8 = 0x00;
pub const REG_SHUNT: u8 = 0x01;
pub const REG_BUS: u8 = 0x02;
/// 32 V range, PGA /8 (±320 mV shunt), 12-bit, continuous shunt + bus.
pub const INA219_CONFIG: u16 = 0x399F;

/// Convert raw INA219 registers: (bus mV, current µA).
pub fn convert(shunt_raw: u16, bus_raw: u16) -> (u32, i32) {
    let shunt_uv = (shunt_raw as i16) as i32 * 10; // 10 µV per LSB
    let bus_mv = ((bus_raw >> 3) as u32) * 4; // 4 mV per LSB
    let r = SHUNT_MOHM.load(Ordering::Relaxed).max(1) as i32;
    // I[µA] = U[µV] / R[mΩ] * 1000
    (bus_mv, shunt_uv * 1000 / r)
}

pub fn json() -> alloc::string::String {
    alloc::format!(
        "{{\"on\":{},\"ina\":{},\"mv\":{},\"ua\":{},\"peak_ua\":{},\"limit_ma\":{},\"tripped\":{}}}",
        ON.load(Ordering::Relaxed),
        INA.load(Ordering::Relaxed),
        BUS_MV.load(Ordering::Relaxed),
        CUR_UA.load(Ordering::Relaxed),
        PEAK_UA.load(Ordering::Relaxed),
        LIMIT_MA.load(Ordering::Relaxed),
        TRIPPED.load(Ordering::Relaxed)
    )
}
