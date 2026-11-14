//! Wio-E5 mini: LIS3DH по SPI через изоляторы ADuM1201 (плата-носитель v3).
//! SPI2: SCK PB13, MOSI PA10, MISO PB14; CS = D10 (PB10); INT1 = D9 (PA9). LED PB5.
//! Вывод: defmt по RTT и текст в USART2 (PA2 -> CP2102, COM4, 115200).
#![no_std]
#![no_main]

use core::fmt::Write as _;

use defmt::{info, warn};
use embassy_executor::Spawner;
use embassy_stm32::gpio::{Input, Level, Output, Pull, Speed};
use embassy_stm32::spi::{self, Spi, MODE_3};
use embassy_stm32::time::Hertz;
use embassy_stm32::usart::{self, UartTx};
use embassy_time::{Duration, Timer};
use heapless::String;
use {defmt_rtt as _, panic_probe as _};

const WHO_AM_I: u8 = 0x0F;
/// Порог тряски для INT1, 16 mg/LSB при ±2g: 0x10 = 250 mg
const SHAKE_THS: u8 = 0x10;

struct Lis<'d> {
    spi: Spi<'d, embassy_stm32::mode::Blocking, spi::mode::Master>,
    cs: Output<'d>,
}

impl<'d> Lis<'d> {
    /// Чтение регистров: бит7 = чтение, бит6 = автоинкремент адреса.
    fn rd(&mut self, reg: u8, buf: &mut [u8]) -> Result<(), spi::Error> {
        let cmd = [0x80 | (if buf.len() > 1 { 0x40 } else { 0 }) | (reg & 0x3F)];
        self.cs.set_low();
        let r = self.spi.blocking_write(&cmd).and_then(|_| self.spi.blocking_read(buf));
        self.cs.set_high();
        r
    }
    fn rd1(&mut self, reg: u8) -> Result<u8, spi::Error> {
        let mut b = [0u8; 1];
        self.rd(reg, &mut b)?;
        Ok(b[0])
    }
    fn wr(&mut self, reg: u8, val: u8) -> Result<(), spi::Error> {
        self.cs.set_low();
        let r = self.spi.blocking_write(&[reg & 0x3F, val]);
        self.cs.set_high();
        r
    }
}

#[embassy_executor::main]
async fn main(_spawner: Spawner) {
    let mut p = embassy_stm32::init(Default::default());
    let mut led = Output::new(p.PB5, Level::High, Speed::Low);

    let mut ucfg = usart::Config::default();
    ucfg.baudrate = 115_200;
    let mut tx = UartTx::new_blocking(p.USART2, p.PA2, ucfg).unwrap();

    let mut scfg = spi::Config::default();
    scfg.mode = MODE_3;
    scfg.frequency = Hertz(100_000);          // через два изолятора туда и обратно: не спешим
    scfg.miso_pull = Pull::Up;
    let miso_dn = Input::new(p.PB14.reborrow(), Pull::Down).is_high() as u8;
    let miso_up = Input::new(p.PB14.reborrow(), Pull::Up).is_high() as u8;
    let nss_dn = Input::new(p.PB9.reborrow(), Pull::Down).is_high() as u8;
    let nss_up = Input::new(p.PB9.reborrow(), Pull::Up).is_high() as u8;
    let int1 = Input::new(p.PA9, Pull::Down);                     // D9 = INT1 от LIS через ADuM

    let say = |tx: &mut UartTx<'_, embassy_stm32::mode::Blocking>, s: &str| {
        let _ = tx.blocking_write(s.as_bytes());
    };
    say(&mut tx, "\r\n=== Wio-E5 LIS3DH SPI via ADuM (board v3) ===\r\n");
    // Диагностика линий: 1 при подтяжке вниз = линию активно держит ADuM (или подтяжка модуля)
    {
        let mut d: String<96> = String::new();
        let _ = write!(d, "diag: MISO(PB14) dn={} up={}  NSS(PB9) dn={} up={}  INT1(PA9) dn={}\r\n",
            miso_dn, miso_up, nss_dn, nss_up, int1.is_high() as u8);
        say(&mut tx, &d);
        info!("{}", d.as_str());
    }
    info!("LIS3DH SPI test: SPI2 PB13/PA10/PB14, CS PB10, INT1 PA9, mode 3, 250 kHz");
    // Проба WHO_AM_I коротко живущим SPI; при неудаче статический тест линий для мультиметра
    let mut line: String<160> = String::new();
    loop {
        let mut got = 0u8;
        {
            let spi = Spi::new_blocking(p.SPI2.reborrow(), p.PB13.reborrow(), p.PA10.reborrow(), p.PB14.reborrow(), scfg.clone());
            let cs = Output::new(p.PB10.reborrow(), Level::High, Speed::Low);
            let mut l = Lis { spi, cs };
            for _ in 0..3 {
                if let Ok(v) = l.rd1(WHO_AM_I) {
                    got = v;
                    if v == 0x33 || v == 0x3F { break; }
                }
                Timer::after(Duration::from_millis(20)).await;
            }
        }
        if got == 0x33 || got == 0x3F {
            info!("проба: WHO_AM_I = {:#04x}, переходим к работе", got);
            break;
        }
        line.clear();
        let _ = write!(line, "WHO_AM_I = 0x{:02X}: датчика нет. Тест линий, 1,25 с на шаг, цикл 5 с, мерить на гребёнке LIS\r\n", got);
        say(&mut tx, &line);
        warn!("WHO_AM_I = {:#04x}. Тест линий: мерить CS/SCL/SDA на гребёнке LIS; SDO или INT1 замкнуть на VCC и смотреть MISO/INT1", got);
        let steps: [(&str, Level, Level, Level); 4] = [
            ("A: CS=1 SCL=1 SDA=1 (всё 3,3 В)", Level::High, Level::High, Level::High),
            ("B: CS=0                (CS 0 В, путь U3 VIB->VOB)", Level::Low, Level::High, Level::High),
            ("C: SCL=0               (SCL 0 В, путь U2 VIB->VOB + J4)", Level::High, Level::Low, Level::High),
            ("D: SDA=0               (SDA 0 В, путь U1 VIB->VOB)", Level::High, Level::High, Level::Low),
        ];
        {
            let mut cs = Output::new(p.PB10.reborrow(), Level::High, Speed::Low);
            let mut sck = Output::new(p.PB13.reborrow(), Level::High, Speed::Low);
            let mut mosi = Output::new(p.PA10.reborrow(), Level::High, Speed::Low);
            let miso = Input::new(p.PB14.reborrow(), Pull::Down);
            for (name, c, k, m) in steps.iter() {
                cs.set_level(*c); sck.set_level(*k); mosi.set_level(*m);
                for t in 0..5 {
                    led.toggle();
                    Timer::after(Duration::from_millis(250)).await;
                    if t == 4 {
                        line.clear();
                        let _ = write!(line, "  {}  | обратно: MISO={} INT1={}\r\n", name, miso.is_high() as u8, int1.is_high() as u8);
                        say(&mut tx, &line);
                        info!("{}", line.as_str());
                    }
                }
            }
        }
        // Фаза E: 2,5 с непрерывных чтений WHO_AM_I настоящим SPI. Мультиметр на гребёнке LIS:
        // SCL ~1,6 В (меандр), CS ~0,1 В, SDA ~1,5–2 В. Константа 3,3 на SCL = SPI не доходит.
        {
            let spi = Spi::new_blocking(p.SPI2.reborrow(), p.PB13.reborrow(), p.PA10.reborrow(), p.PB14.reborrow(), scfg.clone());
            let cs = Output::new(p.PB10.reborrow(), Level::High, Speed::Low);
            let mut l = Lis { spi, cs };
            let mut hist = [0u32; 4];   // 0xFF, 0x00, 0x33/0x3F, прочее
            let mut last = 0u8;
            let mut n = 0u32;
            let t0 = embassy_time::Instant::now();
            while t0.elapsed() < Duration::from_millis(2500) {
                match l.rd1(WHO_AM_I) {
                    Ok(v) => { last = v; hist[match v { 0xFF => 0, 0x00 => 1, 0x33 | 0x3F => 2, _ => 3 }] += 1; }
                    Err(_) => hist[3] += 1,
                }
                n += 1;
            }
            line.clear();
            let _ = write!(line, "  E: SPI {} чтений за 2,5 с: FF={} 00={} ID={} иное={} последнее=0x{:02X}\r\n", n, hist[0], hist[1], hist[2], hist[3], last);
            say(&mut tx, &line);
            info!("{}", line.as_str());
        }
    }
    let spi = Spi::new_blocking(p.SPI2, p.PB13, p.PA10, p.PB14, scfg);
    let cs = Output::new(p.PB10, Level::High, Speed::Low);       // D10 = CS
    let mut lis = Lis { spi, cs };
    Timer::after(Duration::from_millis(20)).await;

    // 1. WHO_AM_I с повторами (первые байты через изоляторы могут быть мусором)
    let mut id = 0u8;
    for attempt in 0..5 {
        match lis.rd1(WHO_AM_I) {
            Ok(v) => {
                id = v;
                info!("WHO_AM_I = {:#04x} (попытка {})", v, attempt + 1);
                if v == 0x33 || v == 0x3F {
                    break;
                }
            }
            Err(e) => warn!("SPI error {:?}", e),
        }
        Timer::after(Duration::from_millis(50)).await;
    }
    line.clear();
    let _ = write!(line, "WHO_AM_I = 0x{:02X}  ({})\r\n", id, if id == 0x33 { "LIS3DH OK" } else if id == 0x3F { "LIS3DSH (без АЦП)" } else { "НЕТ ОТВЕТА" });
    say(&mut tx, &line);
    if id != 0x33 && id != 0x3F {
        warn!("LIS3DH не отвечает. Проверить: питание 3V3_ISO, CS на LIS (U3 VOB), SCK (U2 VOB), SDA (U1 VOB), SDO (U1 VIA).");
        loop {
            led.toggle();
            Timer::after(Duration::from_millis(100)).await;
            if let Ok(v) = lis.rd1(WHO_AM_I) {
                if v == 0x33 || v == 0x3F {
                    id = v;
                    info!("датчик появился, WHO_AM_I = {:#04x}", v);
                    break;
                }
            }
        }
    }

    // 2. Настройка: 100 Hz, XYZ, HR, BDU; ADC включён (ADC1 = шлейф)
    let dsh = id == 0x3F;
    if dsh {
        let _ = lis.wr(0x20, 0x67);   // LIS3DSH CTRL_REG4: 100 Hz, BDU, XYZ
        let _ = lis.wr(0x24, 0x00);   // LIS3DSH CTRL_REG5: ±2g
    } else {
        let _ = lis.wr(0x20, 0x57);   // CTRL_REG1: 100 Hz, XYZ
        let _ = lis.wr(0x21, 0x01);   // CTRL_REG2: ФВЧ только на прерывание IA1 (убирает 1 g)
        let _ = lis.wr(0x22, 0x40);   // CTRL_REG3: IA1 -> вывод INT1
        let _ = lis.wr(0x23, 0x88);   // CTRL_REG4: BDU, HR, ±2g (порог 16 mg/LSB)
        let _ = lis.wr(0x24, 0x08);   // CTRL_REG5: защёлка INT1 (LIR_INT1), сброс чтением INT1_SRC
        let _ = lis.wr(0x1F, 0x80);   // TEMP_CFG_REG: ADC_EN
        let _ = lis.wr(0x32, SHAKE_THS); // INT1_THS
        let _ = lis.wr(0x33, 0x00);   // INT1_DURATION: без задержки
        let _ = lis.rd1(0x26);        // REFERENCE: сброс ФВЧ
        let _ = lis.wr(0x30, 0x2A);   // INT1_CFG: OR по XH, YH, ZH
    }
    let r20 = lis.rd1(0x20).unwrap_or(0xEE);
    let r23 = lis.rd1(0x23).unwrap_or(0xEE);
    let r1f = lis.rd1(0x1F).unwrap_or(0xEE);
    info!("readback 0x20={:#04x} 0x23={:#04x} 0x1F={:#04x}", r20, r23, r1f);
    line.clear();
    let _ = write!(line, "readback 20={:02X} 23={:02X} 1F={:02X}\r\n", r20, r23, r1f);
    say(&mut tx, &line);
    Timer::after(Duration::from_millis(50)).await;

    // 3. Цикл: ускорения, ADC1, INT1
    let mut n: u32 = 0;
    let mut shakes: u32 = 0;
    loop {
        led.toggle();
        let mut acc = [0u8; 6];
        let mut adc = [0u8; 6];
        let ok = lis.rd(0x28, &mut acc).is_ok() && lis.rd(0x08, &mut adc).is_ok();
        if !ok {
            warn!("SPI read error");
            Timer::after(Duration::from_millis(500)).await;
            continue;
        }
        // LIS3DH HR: 12 бит, 1 mg/LSB; LIS3DSH: 16 бит, 0,06 mg/LSB
        let cv = |lo: u8, hi: u8| { let v = i16::from_le_bytes([lo, hi]) as i32; if dsh { v * 6 / 100 } else { v >> 4 } };
        let x = cv(acc[0], acc[1]);
        let y = cv(acc[2], acc[3]);
        let z = cv(acc[4], acc[5]);
        let a1 = i16::from_le_bytes([adc[0], adc[1]]) as i32 >> 6;
        let a2 = i16::from_le_bytes([adc[2], adc[3]]) as i32 >> 6;
        let a3 = i16::from_le_bytes([adc[4], adc[5]]) as i32 >> 6;
        let mv = |a: i32| 1270 - a * 400 / 512;   // калибровано 18.10: код 100 = 1192 мВ
        let int = int1.is_high();
        if int {
            let src = lis.rd1(0x31).unwrap_or(0);     // INT1_SRC: чтение снимает защёлку
            shakes += 1;
            info!("ТРЯСКА #{} INT1_SRC={:#04x} (ZH={} YH={} XH={})", shakes, src, (src >> 5) & 1, (src >> 3) & 1, (src >> 1) & 1);
            line.clear();
            let _ = write!(line, "*** ТРЯСКА #{} src={:02X}\r\n", shakes, src);
            say(&mut tx, &line);
        }
        let loop_state = if a1 < -400 { "ОБРЫВ" } else if a1 > 400 { "КЗ" } else { "норма" };
        n += 1;
        if n % 2 == 0 {
            info!("acc mg {} {} {} | ADC1 raw {} ~{} mV {} (ADC2 {} ADC3 {}) | тряски {}", x, y, z, a1, mv(a1), loop_state, a2, a3, shakes);
        }
        line.clear();
        let _ = write!(line, "acc mg: {:5} {:5} {:5} | ADC1: {:4} ~{:4} mV {} | тряски {}\r\n", x, y, z, a1, mv(a1), loop_state, shakes);
        say(&mut tx, &line);
        Timer::after(Duration::from_millis(250)).await;
    }
}
