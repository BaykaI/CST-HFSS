//! Сторож лодки на Wio-E5 mini (плата-носитель v3).
//! LIS3DH по SPI2 через ADuM1201 (SCK PB13, MOSI PA10, MISO PB14, CS PB10, INT1 PA9), 100 кГц, mode 3.
//! Шлейф на ADC1 датчика: норма ≈ код 100, обрыв −508, КЗ +508.
//! Тревога: зуммер на A4 (PB4) и сообщение Meshtastic (EU_868, MEDIUM_FAST, канал MediumFast) через SubGHz.
//! Журнал: defmt по RTT и текст в USART2 (PA2, 115200). Светодиод PB5.
#![no_std]
#![no_main]

mod mesh;
mod radio;

use core::fmt::Write as _;

use defmt::{info, warn};
use embassy_executor::Spawner;
use embassy_stm32::gpio::{Input, Level, Output, Pull, Speed};
use embassy_stm32::spi::{self, Spi, MODE_3};
use embassy_stm32::time::Hertz;
use embassy_stm32::usart::{self, UartTx};
use embassy_stm32::{bind_interrupts, dma, peripherals, rng};
use embassy_sync::blocking_mutex::raw::CriticalSectionRawMutex;
use embassy_sync::signal::Signal;
use embassy_time::{Duration, Instant, Timer};
use heapless::String;
use {defmt_rtt as _, panic_probe as _};

bind_interrupts!(struct Irqs {
    DMA1_CHANNEL1 => dma::InterruptHandler<peripherals::DMA1_CH1>;
    DMA1_CHANNEL2 => dma::InterruptHandler<peripherals::DMA1_CH2>;
    RNG => rng::InterruptHandler<peripherals::RNG>;
});

// ---------- настройки ----------
const LORA: radio::LoraCfg = radio::LoraCfg {
    freq_hz: 869_525_000, // EU_868, один слот
    sf: 9,                // MEDIUM_FAST: SF9 / 250 кГц / 4:5
    bw: 0x05,
    cr: 0x01,
    preamble: 16,
    sync: 0x2B,
    power: 22,
};
const CHANNEL_NAME: &str = "Lodka";
/// Ключ закрытого канала «Lodka» (AES-256), тот же задан на узле-приёмнике. Лежит в channel_key.inc (вне git),
/// шаблон channel_key.inc.example; base64 для CLI в channel_Lodka.txt.
const CHANNEL_KEY: [u8; 32] = include!(concat!(env!("CARGO_MANIFEST_DIR"), "/channel_key.inc"));
const HOP_LIMIT: u8 = 3;
const NODE_LONG: &str = "Boat Guard";
const NODE_SHORT: &str = "BOAT";

const SHAKE_THS: u8 = 0x10;          // порог INT1, 16 mg/LSB → 250 mg
const SHAKE_EVENTS: u32 = 2;         // событий за окно (защёлка опрашивается каждые 50 мс)
const SHAKE_WINDOW_MS: u64 = 10_000;
const SHAKE_COOLDOWN_MS: u64 = 0;      // радио на каждую серию ударов, без паузы (по просьбе заказчика 18.10)
const LOOP_OPEN: i32 = -400;         // код ADC1 ниже → обрыв (напряжение выше 1,6 В)
const LOOP_SHORT: i32 = 400;         // код выше → КЗ
const LOOP_DEBOUNCE: u8 = 4;         // подряд отсчётов по 250 мс
const LOOP_REPEAT_MS: u64 = 300_000; // повтор тревоги шлейфа, пока не восстановлен
const BEEP_MS: u64 = 5_000;          // длительность сигнала зуммера на событие
const HEARTBEAT_MS: u64 = 3_600_000; // периодическое «на связи»
const TX_REPEAT: u8 = 2;             // каждое сообщение шлём дважды

const WHO_AM_I: u8 = 0x0F;

/// Узел пользователя (Heltec V3). Личные сообщения без PKI прошивка 2.5+ отбрасывает («legacy DM»),
/// поэтому тревоги идут широковещательно, но в закрытом канале CHANNEL_NAME со своим ключом.
#[allow(dead_code)]
const DEST_NODE: u32 = 0x09d4_388c;

/// Зуммер живёт в своей задаче, чтобы пищать ровно и во время передачи по радио.
static BEEP: Signal<CriticalSectionRawMutex, u64> = Signal::new();

#[embassy_executor::task]
async fn buzzer_task(mut pin: Output<'static>) {
    loop {
        let ms = BEEP.wait().await;
        let until = Instant::now() + Duration::from_millis(ms);
        while Instant::now() < until {
            pin.set_high();
            Timer::after_millis(250).await;
            pin.set_low();
            Timer::after_millis(250).await;
            if let Some(more) = BEEP.try_take() {
                let _ = more; // новое событие во время сигнала: просто продлеваем
            }
        }
        pin.set_low();
    }
}

struct Lis<'d> {
    spi: Spi<'d, embassy_stm32::mode::Blocking, spi::mode::Master>,
    cs: Output<'d>,
}

impl<'d> Lis<'d> {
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
    fn setup(&mut self) {
        let _ = self.wr(0x20, 0x57); // 100 Гц, XYZ
        let _ = self.wr(0x21, 0x01); // ФВЧ на IA1
        let _ = self.wr(0x22, 0x40); // IA1 → INT1
        let _ = self.wr(0x23, 0x88); // BDU, HR, ±2g
        let _ = self.wr(0x24, 0x08); // защёлка INT1
        let _ = self.wr(0x1F, 0x80); // ADC_EN
        let _ = self.wr(0x32, SHAKE_THS);
        let _ = self.wr(0x33, 0x00);
        let _ = self.rd1(0x26);      // REFERENCE → сброс ФВЧ
        let _ = self.wr(0x30, 0x2A); // OR по XH, YH, ZH
    }
}

#[derive(Clone, Copy, PartialEq)]
enum LoopState {
    Unknown,
    Ok,
    Open,
    Short,
}
impl LoopState {
    fn of(code: i32) -> Self {
        if code < LOOP_OPEN {
            LoopState::Open
        } else if code > LOOP_SHORT {
            LoopState::Short
        } else {
            LoopState::Ok
        }
    }
    fn name(self) -> &'static str {
        match self {
            LoopState::Unknown => "?",
            LoopState::Ok => "норма",
            LoopState::Open => "ОБРЫВ",
            LoopState::Short => "КЗ",
        }
    }
}

fn node_num() -> u32 {
    let u = embassy_stm32::uid::uid();
    let mut n = 0u32;
    for (i, b) in u.iter().enumerate() {
        n ^= (*b as u32) << ((i % 4) * 8);
    }
    n = n.rotate_left(7) ^ 0xB0A7_0000;
    if n == 0 || n == 0xFFFF_FFFF || n < 16 {
        n = 0xB0A7_1234;
    }
    n
}

struct Mesh<'d> {
    radio: radio::Radio<'d>,
    me: u32,
    ids: mesh::IdGen,
    hash: u8,
    buf: [u8; 256],
}

impl<'d> Mesh<'d> {
    async fn tx(&mut self, data: &[u8]) -> Result<(), radio::Error> {
        let mut last = Ok(());
        let id = self.ids.next(); // один id на все повторы: приёмник отбросит дубль сам
        for k in 0..TX_REPEAT {
            let n = mesh::build_packet(&mut self.buf, mesh::BROADCAST, self.me, id, HOP_LIMIT, self.hash, &CHANNEL_KEY, data);
            match self.radio.send(&self.buf[..n]).await {
                Ok(ms) => info!("LoRa TX id={:#010x} повтор {} {} байт за {} мс", id, k + 1, n, ms),
                Err(e) => {
                    warn!("LoRa TX ошибка {:?}", e);
                    last = Err(e);
                }
            }
            if k + 1 < TX_REPEAT {
                Timer::after_millis(1500 + (id % 1500) as u64).await;
            }
        }
        last
    }
    async fn text(&mut self, s: &str) -> Result<(), radio::Error> {
        let mut d = [0u8; 240];
        let n = mesh::encode_text(&mut d, s);
        self.tx(&d[..n]).await
    }
    async fn nodeinfo(&mut self) -> Result<(), radio::Error> {
        let mut id: String<12> = String::new();
        let _ = write!(id, "!{:08x}", self.me);
        let mut d = [0u8; 160];
        let n = mesh::encode_nodeinfo(&mut d, &id, NODE_LONG, NODE_SHORT);
        self.tx(&d[..n]).await
    }
}

#[embassy_executor::main]
async fn main(spawner: Spawner) {
    let mut cfg = embassy_stm32::Config::default();
    cfg.rcc.mux.rngsel = embassy_stm32::rcc::mux::Rngsel::MSI; // ГСЧ по умолчанию тактируется от выключенной PLL
    let p = embassy_stm32::init(cfg);
    let mut led = Output::new(p.PB5, Level::High, Speed::Low);
    spawner.spawn(buzzer_task(Output::new(p.PB4, Level::Low, Speed::Low)).unwrap()); // A4

    let mut ucfg = usart::Config::default();
    ucfg.baudrate = 115_200;
    let mut tx = UartTx::new_blocking(p.USART2, p.PA2, ucfg).unwrap();
    let say = |tx: &mut UartTx<'_, embassy_stm32::mode::Blocking>, s: &str| {
        let _ = tx.blocking_write(s.as_bytes());
    };
    let mut line: String<200> = String::new();
    say(&mut tx, "\r\n=== Boat Guard (Wio-E5, плата v3) ===\r\n");

    // ---- датчик
    let mut scfg = spi::Config::default();
    scfg.mode = MODE_3;
    scfg.frequency = Hertz(100_000); // через ADuM1201 выше 100 кГц не идёт
    scfg.miso_pull = Pull::Up;
    let spi = Spi::new_blocking(p.SPI2, p.PB13, p.PA10, p.PB14, scfg);
    let cs = Output::new(p.PB10, Level::High, Speed::Low);
    let int1 = Input::new(p.PA9, Pull::Down);
    let mut lis = Lis { spi, cs };
    let mut id = 0u8;
    loop {
        if let Ok(v) = lis.rd1(WHO_AM_I) {
            id = v;
            if v == 0x33 {
                break;
            }
        }
        warn!("LIS3DH не отвечает (WHO_AM_I={:#04x})", id);
        for _ in 0..10 {
            led.toggle();
            Timer::after_millis(100).await;
        }
    }
    lis.setup();
    info!("LIS3DH готов");

    // ---- радио
    let me = node_num();
    let sub_spi = Spi::new_subghz(p.SUBGHZSPI, p.DMA1_CH1, p.DMA1_CH2, Irqs);
    let rx_en = Output::new(p.PA4, Level::Low, Speed::Low);
    let tx_en = Output::new(p.PA5, Level::Low, Speed::Low);
    let radio = match radio::Radio::new(sub_spi, rx_en, tx_en, &LORA).await {
        Ok(r) => r,
        Err(e) => {
            defmt::panic!("радио не инициализировалось: {:?}", e);
        }
    };
    let hash = mesh::channel_hash(CHANNEL_NAME, &CHANNEL_KEY);
    // Зерно для id пакетов из аппаратного ГСЧ: после перезагрузки id не должны повторяться,
    // иначе приёмник отбрасывает их как дубликаты (так было с детерминированным зерном).
    let mut hw_rng = rng::Rng::new(p.RNG, Irqs);
    let seed = hw_rng.next_u32() ^ me;
    let mut mesh = Mesh { radio, me, ids: mesh::IdGen::new(seed), hash, buf: [0u8; 256] };
    let errs = mesh.radio.device_errors().await.unwrap_or(0xFFFF);
    info!("радио готово: узел !{:08x}, канал {} hash={:#04x}, 869,525 МГц SF9/250k, ошибки={:#06x}", me, CHANNEL_NAME, hash, errs);
    line.clear();
    let _ = write!(line, "node !{:08x} ch {} hash {:02X} radio errs {:04X}\r\n", me, CHANNEL_NAME, hash, errs);
    say(&mut tx, &line);

    let _ = mesh.nodeinfo().await;
    let _ = mesh.text("ЛОДКА: сторож включён").await;

    // ---- основной цикл
    let mut loop_state = LoopState::Unknown;
    let mut cand = LoopState::Unknown;
    let mut cand_n: u8 = 0;
    let mut last_loop_alarm: Option<Instant> = None;
    let mut shake_times: heapless::Vec<Instant, 8> = heapless::Vec::new();
    let mut last_shake_alarm: Option<Instant> = None;
    let mut shakes_total: u32 = 0;
    let mut last_heartbeat = Instant::now();
    let mut n: u32 = 0;
    let mut msg: String<120> = String::new();

    let mut tick: u32 = 0;
    let mut acc = [0u8; 6];
    let mut adc = [0u8; 2];
    loop {
        let now = Instant::now();
        // защёлку INT1 смотрим каждые 50 мс, чтобы короткая встряска давала несколько ударов
        if tick % 5 != 0 {
            tick += 1;
            if int1.is_high() {
                let src = lis.rd1(0x31).unwrap_or(0);
                shakes_total += 1;
                if shake_times.is_full() {
                    shake_times.remove(0);
                }
                let _ = shake_times.push(now);
                info!("удар #{} src={:#04x} t={} с", shakes_total, src, now.as_secs());
            }
            Timer::after_millis(50).await;
            continue;
        }
        tick += 1;
        if lis.rd(0x28, &mut acc).is_err() || lis.rd(0x08, &mut adc).is_err() {
            warn!("SPI LIS: ошибка чтения");
            Timer::after_millis(500).await;
            continue;
        }
        let x = i16::from_le_bytes([acc[0], acc[1]]) as i32 >> 4;
        let y = i16::from_le_bytes([acc[2], acc[3]]) as i32 >> 4;
        let z = i16::from_le_bytes([acc[4], acc[5]]) as i32 >> 4;
        let a1 = i16::from_le_bytes([adc[0], adc[1]]) as i32 >> 6;
        let mv = 1270 - a1 * 400 / 512;

        // --- шлейф с антидребезгом
        let s = LoopState::of(a1);
        if s == cand {
            cand_n = cand_n.saturating_add(1);
        } else {
            cand = s;
            cand_n = 1;
        }
        let mut event: Option<&str> = None;
        if cand_n >= LOOP_DEBOUNCE && cand != loop_state {
            let prev = loop_state;
            loop_state = cand;
            match loop_state {
                LoopState::Open => event = Some("ЛОДКА: ТРЕВОГА, обрыв шлейфа"),
                LoopState::Short => event = Some("ЛОДКА: ТРЕВОГА, замыкание шлейфа"),
                LoopState::Ok => {
                    if prev != LoopState::Unknown {
                        event = Some("ЛОДКА: шлейф восстановлен");
                    }
                }
                LoopState::Unknown => {}
            }
            info!("шлейф: {} → {} (код {})", prev.name(), loop_state.name(), a1);
        }
        if let Some(t) = last_loop_alarm {
            if (loop_state == LoopState::Open || loop_state == LoopState::Short) && now - t > Duration::from_millis(LOOP_REPEAT_MS) && event.is_none() {
                event = Some(if loop_state == LoopState::Open { "ЛОДКА: шлейф всё ещё оборван" } else { "ЛОДКА: шлейф всё ещё замкнут" });
            }
        }

        // --- тряска
        if int1.is_high() {
            let src = lis.rd1(0x31).unwrap_or(0);
            shakes_total += 1;
            if shake_times.is_full() {
                shake_times.remove(0);
            }
            let _ = shake_times.push(now);
            info!("удар #{} src={:#04x} t={} с, в окне {}", shakes_total, src, now.as_secs(), shake_times.len());
        }
        shake_times.retain(|t| now - *t < Duration::from_millis(SHAKE_WINDOW_MS));
        // Зуммер на каждую серию ударов, радио не чаще раза в SHAKE_COOLDOWN_MS
        let mut shake_event = false;
        if shake_times.len() as u32 >= SHAKE_EVENTS {
            shake_times.clear();
            BEEP.signal(BEEP_MS);
            let cool = last_shake_alarm.map_or(true, |t| now - t > Duration::from_millis(SHAKE_COOLDOWN_MS));
            if cool {
                shake_event = true;
                last_shake_alarm = Some(now);
            } else {
                info!("тряска: зуммер, радио в паузе");
            }
        }

        // --- действия
        if let Some(text) = event {
            let alarm = loop_state != LoopState::Ok;
            msg.clear();
            let _ = write!(msg, "{} (код {}, {} мВ)", text, a1, mv);
            info!("СОБЫТИЕ: {}", msg.as_str());
            line.clear();
            let _ = write!(line, "*** {}\r\n", msg.as_str());
            say(&mut tx, &line);
            if alarm {
                last_loop_alarm = Some(now);
                BEEP.signal(BEEP_MS);
            } else {
                last_loop_alarm = None;
            }
            let _ = mesh.text(&msg).await;
        }
        if shake_event {
            msg.clear();
            let _ = write!(msg, "ЛОДКА: ТРЕВОГА, тряска (удары {})", shakes_total);
            info!("СОБЫТИЕ: {}", msg.as_str());
            line.clear();
            let _ = write!(line, "*** {}\r\n", msg.as_str());
            say(&mut tx, &line);
            let _ = mesh.text(&msg).await;
            let _ = lis.rd1(0x31); // снять защёлку, накопившуюся за время передачи
        }
        if now - last_heartbeat > Duration::from_millis(HEARTBEAT_MS) {
            last_heartbeat = now;
            msg.clear();
            let _ = write!(msg, "ЛОДКА: на связи, шлейф {}, код {}, ударов {}", loop_state.name(), a1, shakes_total);
            let _ = mesh.text(&msg).await;
            let _ = mesh.nodeinfo().await;
        }

        n += 1;
        if n % 8 == 0 {
            led.toggle();
            info!("acc {} {} {} | шлейф {} код {} ~{} мВ | ударов {}", x, y, z, loop_state.name(), a1, mv, shakes_total);
            line.clear();
            let _ = write!(line, "acc {:5} {:5} {:5} | {} {:4} ~{:4} mV | hits {}\r\n", x, y, z, loop_state.name(), a1, mv, shakes_total);
            say(&mut tx, &line);
        }
        Timer::after_millis(50).await;
    }
}
