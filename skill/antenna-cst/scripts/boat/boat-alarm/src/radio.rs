//! Минимальный драйвер SubGHz-радио STM32WL (ядро SX126x) только для передачи LoRa.
//! Управление NSS через PWR.SUBGHZSPICR, занятость через PWR.SR2.RFBUSYMS, сброс через RCC.CSR.RFRST.
//! Антенный переключатель Wio-E5: PA4 = RX_EN, PA5 = TX_EN (TX HP: PA4=0, PA5=1).
use embassy_stm32::gpio::Output;
use embassy_stm32::mode::Async;
use embassy_stm32::pac::{PWR, RCC};
use embassy_stm32::spi::{self, Spi};
use embassy_time::{Duration, Instant, Timer};

#[derive(Debug, defmt::Format)]
pub enum Error {
    Spi,
    Busy,
    TxTimeout,
    NoTxDone(u16),
}

impl From<spi::Error> for Error {
    fn from(_: spi::Error) -> Self {
        Error::Spi
    }
}

pub struct LoraCfg {
    pub freq_hz: u32,
    pub sf: u8,       // 5..12
    pub bw: u8,       // 0x04=125k 0x05=250k 0x06=500k
    pub cr: u8,       // 0x01=4/5 .. 0x04=4/8
    pub preamble: u16,
    pub sync: u8,     // 0x2B у Meshtastic
    pub power: i8,    // дБм, до +22
}

pub struct Radio<'d> {
    spi: Spi<'d, Async, spi::mode::Master>,
    rx_en: Output<'d>,
    tx_en: Output<'d>,
    preamble: u16,
}

impl<'d> Radio<'d> {
    pub async fn new(
        spi: Spi<'d, Async, spi::mode::Master>,
        rx_en: Output<'d>,
        tx_en: Output<'d>,
        cfg: &LoraCfg,
    ) -> Result<Self, Error> {
        let mut r = Radio { spi, rx_en, tx_en, preamble: cfg.preamble };
        r.rf_idle();
        r.reset().await?;
        r.init(cfg).await?;
        Ok(r)
    }

    fn rf_idle(&mut self) {
        self.rx_en.set_low();
        self.tx_en.set_low();
    }
    fn rf_tx(&mut self) {
        self.rx_en.set_low();
        self.tx_en.set_high();
    }

    async fn reset(&mut self) -> Result<(), Error> {
        RCC.csr().modify(|w| w.set_rfrst(true));
        Timer::after_millis(2).await;
        RCC.csr().modify(|w| w.set_rfrst(false));
        let t0 = Instant::now();
        while RCC.csr().read().rfrstf() {
            if t0.elapsed() > Duration::from_millis(100) {
                return Err(Error::Busy);
            }
        }
        PWR.subghzspicr().modify(|w| w.set_nss(true));
        PWR.cr3().modify(|w| w.set_ewrfbusy(true));
        PWR.scr().write(|w| w.set_cwrfbusyf(true));
        Timer::after_millis(20).await;
        let sr2 = PWR.sr2().read();
        defmt::info!("после сброса: rfbusys={} rfbusyms={} rfrstf={}", sr2.rfbusys(), sr2.rfbusyms(), RCC.csr().read().rfrstf());
        if sr2.rfbusys() {
            // радио могло уснуть: будим импульсом NSS
            PWR.subghzspicr().modify(|w| w.set_nss(false));
            Timer::after_micros(100).await;
            PWR.subghzspicr().modify(|w| w.set_nss(true));
            Timer::after_millis(5).await;
            let sr2 = PWR.sr2().read();
            defmt::info!("после импульса NSS: rfbusys={} rfbusyms={}", sr2.rfbusys(), sr2.rfbusyms());
        }
        let r = self.wait_busy(500).await;
        defmt::info!("сброс радио: {:?}", r);
        r
    }

    async fn wait_busy(&mut self, ms: u64) -> Result<(), Error> {
        let t0 = Instant::now();
        while PWR.sr2().read().rfbusys() {
            if t0.elapsed() > Duration::from_millis(ms) {
                return Err(Error::Busy);
            }
            Timer::after_micros(50).await;
        }
        Ok(())
    }

    /// Полнодуплексный обмен: буфер уходит в радио, на его место приходит ответ (байт 0 = статус).
    async fn xfer(&mut self, buf: &mut [u8]) -> Result<(), Error> {
        self.wait_busy(100).await?;
        PWR.subghzspicr().modify(|w| w.set_nss(false));
        let r = self.spi.blocking_transfer_in_place(buf);
        PWR.subghzspicr().modify(|w| w.set_nss(true));
        r?;
        Ok(())
    }

    async fn cmd(&mut self, bytes: &[u8]) -> Result<(), Error> {
        let mut b = [0u8; 24];
        let n = bytes.len();
        b[..n].copy_from_slice(bytes);
        let r = self.xfer(&mut b[..n]).await;
        if r.is_err() {
            defmt::warn!("команда {:#04x}: {:?}", bytes[0], r);
        } else {
            defmt::debug!("cmd {:#04x} status {:#04x}", bytes[0], b[0]);
        }
        r
    }

    async fn write_reg(&mut self, addr: u16, val: u8) -> Result<(), Error> {
        self.cmd(&[0x0D, (addr >> 8) as u8, addr as u8, val]).await
    }

    async fn read_reg(&mut self, addr: u16) -> Result<u8, Error> {
        let mut b = [0x1D, (addr >> 8) as u8, addr as u8, 0x00, 0x00];
        self.xfer(&mut b).await?;
        Ok(b[4])
    }

    pub async fn status(&mut self) -> Result<u8, Error> {
        let mut b = [0xC0, 0x00];
        self.xfer(&mut b).await?;
        Ok(b[1])
    }

    async fn irq_status(&mut self) -> Result<u16, Error> {
        let mut b = [0x12, 0x00, 0x00, 0x00];
        self.xfer(&mut b).await?;
        Ok(((b[2] as u16) << 8) | b[3] as u16)
    }

    async fn clear_irq(&mut self) -> Result<(), Error> {
        self.cmd(&[0x02, 0x03, 0xFF]).await
    }

    pub async fn device_errors(&mut self) -> Result<u16, Error> {
        let mut b = [0x17, 0x00, 0x00, 0x00];
        self.xfer(&mut b).await?;
        Ok(((b[2] as u16) << 8) | b[3] as u16)
    }

    async fn init(&mut self, cfg: &LoraCfg) -> Result<(), Error> {
        let st = self.status().await?;
        defmt::info!("GetStatus до инициализации: {:#04x} (режим {})", st, (st >> 4) & 7);
        self.cmd(&[0x80, 0x00]).await?;                      // SetStandby RC
        Timer::after_millis(2).await;
        let st = self.status().await?;
        defmt::info!("GetStatus после SetStandby: {:#04x} (режим {})", st, (st >> 4) & 7);
        self.cmd(&[0x96, 0x01]).await?;                      // SetRegulatorMode DC-DC
        self.cmd(&[0x97, 0x01, 0x00, 0x01, 0x40]).await?;    // DIO3 = TCXO 1,7 В, задержка 5 мс
        self.cmd(&[0x89, 0x7F]).await?;                      // Calibrate всё
        Timer::after_millis(10).await;
        self.wait_busy(200).await?;
        self.cmd(&[0x07, 0x00, 0x00]).await?;                // ClearDeviceErrors (после калибровки с TCXO бывает XOSC_START_ERR)
        self.cmd(&[0x98, 0xD7, 0xDB]).await?;                // CalibrateImage 863..870
        self.cmd(&[0x8A, 0x01]).await?;                      // PacketType LoRa
        let f = ((cfg.freq_hz as u64) << 25) / 32_000_000;
        self.cmd(&[0x86, (f >> 24) as u8, (f >> 16) as u8, (f >> 8) as u8, f as u8]).await?;
        self.cmd(&[0x95, 0x04, 0x07, 0x00, 0x01]).await?;    // PaConfig: HP PA, +22 дБм
        self.write_reg(0x08E7, 0x38).await?;                 // OCP 140 мА
        let p = cfg.power.clamp(-9, 22) as u8;
        self.cmd(&[0x8E, p, 0x04]).await?;                   // TxParams, ramp 200 мкс
        self.cmd(&[0x8F, 0x00, 0x00]).await?;                // буферы с нуля
        let ldro = if cfg.sf >= 11 || (cfg.sf == 10 && cfg.bw <= 0x04) { 1 } else { 0 };
        self.cmd(&[0x8B, cfg.sf, cfg.bw, cfg.cr, ldro]).await?;
        self.write_reg(0x0740, (cfg.sync & 0xF0) | 0x04).await?;
        self.write_reg(0x0741, ((cfg.sync & 0x0F) << 4) | 0x04).await?;
        let q = self.read_reg(0x0889).await?;                // errata: качество модуляции при BW<500
        self.write_reg(0x0889, q | 0x04).await?;
        self.cmd(&[0x08, 0x02, 0x01, 0x02, 0x01, 0x00, 0x00, 0x00, 0x00]).await?; // IRQ: TxDone|Timeout на DIO1
        self.preamble = cfg.preamble;
        Ok(())
    }

    /// Передать пакет и дождаться TxDone (опрос флага).
    pub async fn send(&mut self, data: &[u8]) -> Result<u32, Error> {
        let n = data.len().min(255) as u8;
        let pre = self.preamble;
        self.cmd(&[0x8C, (pre >> 8) as u8, pre as u8, 0x00, n, 0x01, 0x00]).await?; // явный заголовок, CRC, IQ норм.
        let mut b = [0u8; 2 + 255];
        b[0] = 0x0E;
        b[1] = 0x00;
        b[2..2 + n as usize].copy_from_slice(&data[..n as usize]);
        self.xfer(&mut b[..2 + n as usize]).await?;
        self.clear_irq().await?;
        self.rf_tx();
        let t0 = Instant::now();
        self.cmd(&[0x83, 0x03, 0xE8, 0x00]).await?;          // SetTx, таймаут 4 с (0x03E800 * 15,625 мкс)
        let res = loop {
            Timer::after_millis(5).await;
            let irq = self.irq_status().await?;
            if irq & 0x0001 != 0 {
                break Ok(t0.elapsed().as_millis() as u32);
            }
            if irq & 0x0200 != 0 {
                break Err(Error::TxTimeout);
            }
            if t0.elapsed() > Duration::from_millis(5000) {
                break Err(Error::NoTxDone(irq));
            }
        };
        self.clear_irq().await?;
        self.rf_idle();
        self.cmd(&[0x80, 0x00]).await?;
        res
    }
}
