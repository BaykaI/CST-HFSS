//! Wio-E5 mini (STM32WLE5JC): опрос акселерометра LIS3DH / LIS3DSH по I2C2.
//! SCL = PB15, SDA = PA15 (гребёнка Wio-E5 mini: SCL, SDA). LED = PB5.
//! Вывод: defmt по RTT (probe-rs run) и текстом в USART2 (PA2 -> CP2102, 115200).
#![no_std]
#![no_main]

use core::fmt::Write as _;

use defmt::{info, warn};
use embassy_executor::Spawner;
use embassy_stm32::gpio::{Level, Output, Speed};
use embassy_stm32::i2c::{self, I2c};
use embassy_stm32::time::Hertz;
use embassy_stm32::usart::{self, UartTx};
use embassy_time::{Duration, Timer};
use heapless::String;
use {defmt_rtt as _, panic_probe as _};

const WHO_AM_I: u8 = 0x0F;
const ID_LIS3DH: u8 = 0x33;
const ID_LIS3DSH: u8 = 0x3F;

#[derive(Clone, Copy, PartialEq, defmt::Format)]
enum Chip {
    Lis3dh,
    Lis3dsh,
    Unknown(u8),
}

struct Bus<'d> {
    i2c: I2c<'d, embassy_stm32::mode::Blocking, i2c::Master>,
    tx: UartTx<'d, embassy_stm32::mode::Blocking>,
}

impl<'d> Bus<'d> {
    fn rd(&mut self, addr: u8, reg: u8, buf: &mut [u8]) -> Result<(), i2c::Error> {
        match self.i2c.blocking_write_read(addr, &[reg], buf) {
            Ok(()) => Ok(()),
            Err(e1) => {
                // Запасной путь: запись адреса регистра со STOP, потом отдельное чтение.
                match self.i2c.blocking_write(addr, &[reg]).and_then(|_| self.i2c.blocking_read(addr, buf)) {
                    Ok(()) => {
                        warn!("write_read failed ({:?}), split transfer OK", e1);
                        Ok(())
                    }
                    Err(e2) => {
                        warn!("reg 0x{:02X} @0x{:02X}: write_read {:?}, split {:?}", reg, addr, e1, e2);
                        Err(e2)
                    }
                }
            }
        }
    }
    fn rd1(&mut self, addr: u8, reg: u8) -> Result<u8, i2c::Error> {
        let mut b = [0u8; 1];
        self.rd(addr, reg, &mut b)?;
        Ok(b[0])
    }
    fn wr(&mut self, addr: u8, reg: u8, val: u8) -> Result<(), i2c::Error> {
        self.i2c.blocking_write(addr, &[reg, val])
    }
    fn say(&mut self, s: &str) {
        let _ = self.tx.blocking_write(s.as_bytes());
    }
}

#[embassy_executor::main]
async fn main(_spawner: Spawner) {
    let p = embassy_stm32::init(Default::default());

    let mut led = Output::new(p.PB5, Level::High, Speed::Low);

    let mut ucfg = usart::Config::default();
    ucfg.baudrate = 115_200;
    let tx = UartTx::new_blocking(p.USART2, p.PA2, ucfg).unwrap();

    let mut icfg = i2c::Config::default();
    icfg.frequency = Hertz::khz(100);
    icfg.timeout = Duration::from_millis(20);
    let i2c = I2c::new_blocking(p.I2C2, p.PB15, p.PA15, icfg);

    let mut bus = Bus { i2c, tx };
    let mut line: String<160> = String::new();

    bus.say("\r\n=== Wio-E5 LIS test ===\r\n");
    info!("Wio-E5 LIS test: I2C2 PB15/PA15, 100 kHz");

    // 1. Сканирование шины.
    let mut found: heapless::Vec<u8, 8> = heapless::Vec::new();
    for addr in 0x08u8..0x78 {
        let mut b = [0u8; 1];
        if bus.i2c.blocking_read(addr, &mut b).is_ok() {
            let _ = found.push(addr);
        }
    }
    line.clear();
    let _ = write!(line, "I2C scan: {} device(s):", found.len());
    for a in &found {
        let _ = write!(line, " 0x{:02X}", a);
    }
    let _ = write!(line, "\r\n");
    bus.say(&line);
    info!("I2C scan: {:?}", &found[..]);

    // 2. Поиск акселерометра по WHO_AM_I (LIS3DH: 0x18/0x19, LIS3DSH: 0x1D/0x1E).
    let mut dev: Option<(u8, Chip)> = None;
    for &addr in &found {
        if let Ok(id) = bus.rd1(addr, WHO_AM_I) {
            let chip = match id {
                ID_LIS3DH => Chip::Lis3dh,
                ID_LIS3DSH => Chip::Lis3dsh,
                x => Chip::Unknown(x),
            };
            line.clear();
            let name = match chip {
                Chip::Lis3dh => "LIS3DH (ADC present)",
                Chip::Lis3dsh => "LIS3DSH (no ADC)",
                Chip::Unknown(_) => "not a LIS",
            };
            let _ = write!(line, "  0x{:02X}: WHO_AM_I = 0x{:02X} -> {}\r\n", addr, id, name);
            bus.say(&line);
            info!("addr 0x{:02X}: WHO_AM_I=0x{:02X} {}", addr, id, chip);
            if dev.is_none() && !matches!(chip, Chip::Unknown(_)) {
                dev = Some((addr, chip));
            }
        }
    }

    let Some((addr, chip)) = dev else {
        warn!("LIS not found. Check VCC=3V3, GND, SCL->SCL, SDA->SDA, CS->3V3");
        bus.say("LIS not found. Check VCC, GND, SCL, SDA, CS->3V3\r\n");
        loop {
            led.toggle();
            Timer::after(Duration::from_millis(100)).await;
        }
    };

    // 3. Настройка.
    match chip {
        Chip::Lis3dh => {
            // CTRL_REG1: ODR=100 Hz, XYZ on, normal mode. CTRL_REG4: BDU, HR, ±2g.
            // TEMP_CFG_REG: ADC_EN (бит 7), TEMP_EN выкл, чтобы ADC3 был свободен.
            let _ = bus.wr(addr, 0x20, 0x57);
            let _ = bus.wr(addr, 0x23, 0x88);
            let _ = bus.wr(addr, 0x1F, 0xC0); // ADC_PD + TEMP_EN: температура через канал 3 того же АЦП
        }
        Chip::Lis3dsh => {
            // CTRL_REG4 (0x20): ODR=100 Hz (0110), BDU, XYZ on.
            let _ = bus.wr(addr, 0x20, 0x6F);
            // CTRL_REG5 (0x24): ±2g, антиалиасинг 800 Hz.
            let _ = bus.wr(addr, 0x24, 0x00);
        }
        Chip::Unknown(_) => unreachable!(),
    }
    Timer::after(Duration::from_millis(50)).await;
    // Контроль: читаем настройки обратно.
    {
        let r1f = bus.rd1(addr, 0x1F).unwrap_or(0xEE);
        let r20 = bus.rd1(addr, 0x20).unwrap_or(0xEE);
        let r23 = bus.rd1(addr, 0x23).unwrap_or(0xEE);
        let r24 = bus.rd1(addr, 0x24).unwrap_or(0xEE);
        info!("readback: 0x1F={:#04x} 0x20={:#04x} 0x23={:#04x} 0x24={:#04x}", r1f, r20, r23, r24);
        line.clear();
        let _ = write!(line, "readback 1F={:02X} 20={:02X} 23={:02X} 24={:02X}\r\n", r1f, r20, r23, r24);
        bus.say(&line);
    }

    // 4. Цикл опроса.
    loop {
        led.toggle();
        let mut acc = [0u8; 6];
        // Бит 7 адреса регистра = автоинкремент (у обоих чипов при I2C).
        let r = bus.rd(addr, 0x28 | 0x80, &mut acc);
        if r.is_err() {
            warn!("I2C read error {:?}", r);
            bus.say("I2C read error\r\n");
            Timer::after(Duration::from_millis(500)).await;
            continue;
        }
        let x = i16::from_le_bytes([acc[0], acc[1]]);
        let y = i16::from_le_bytes([acc[2], acc[3]]);
        let z = i16::from_le_bytes([acc[4], acc[5]]);

        line.clear();
        match chip {
            Chip::Lis3dh => {
                // HR, ±2g: 12 бит слева, 1 mg/LSB.
                let (xm, ym, zm) = (x as i32 >> 4, y as i32 >> 4, z as i32 >> 4);
                let mut adc = [0u8; 6];
                let _ = bus.rd(addr, 0x08 | 0x80, &mut adc);
                let st = bus.rd1(addr, 0x07).unwrap_or(0xEE);
                info!("STATUS_AUX={:#04x} adc raw {:#04x} {:#04x} {:#04x} {:#04x} {:#04x} {:#04x}", st, adc[0], adc[1], adc[2], adc[3], adc[4], adc[5]);
                let a1 = i16::from_le_bytes([adc[0], adc[1]]) as i32 >> 6;
                let a2 = i16::from_le_bytes([adc[2], adc[3]]) as i32 >> 6;
                let a3 = i16::from_le_bytes([adc[4], adc[5]]) as i32 >> 6;
                // Диапазон АЦП 1,2 В ± 0,4 В, 10 бит; у ST больший код = меньшее напряжение.
                let mv = |a: i32| 1200 - a * 400 / 512;
                let _ = write!(
                    line,
                    "acc mg: {:5} {:5} {:5} | ADC raw: {:4} {:4} {:4} | ~mV: {:4} {:4} {:4}\r\n",
                    xm, ym, zm, a1, a2, a3, mv(a1), mv(a2), mv(a3)
                );
                info!(
                    "acc mg {} {} {} | adc {} {} {} | ~mV {} {} {}",
                    xm, ym, zm, a1, a2, a3, mv(a1), mv(a2), mv(a3)
                );
            }
            Chip::Lis3dsh => {
                // ±2g: 0,06 mg/LSB -> mg = raw * 6 / 100.
                let (xm, ym, zm) = (x as i32 * 6 / 100, y as i32 * 6 / 100, z as i32 * 6 / 100);
                let t = bus.rd1(addr, 0x0C).unwrap_or(0) as i8 as i32 + 25;
                let _ = write!(line, "acc mg: {:5} {:5} {:5} | T = {} C\r\n", xm, ym, zm, t);
                info!("acc mg {} {} {} | T {} C", xm, ym, zm, t);
            }
            Chip::Unknown(_) => {}
        }
        bus.say(&line);
        Timer::after(Duration::from_millis(250)).await;
    }
}
