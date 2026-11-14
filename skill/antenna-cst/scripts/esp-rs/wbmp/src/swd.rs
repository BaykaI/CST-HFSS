//! Bit-banged SWD physical layer and ADIv5 DP/AP access.

use core::hint::black_box;

use esp_hal::gpio::{DriveStrength, Flex, InputConfig, OutputConfig, Pull};

#[derive(Debug, Clone, Copy, PartialEq, Eq)]
pub enum SwdError {
    /// No ACK (line stuck high/low), target absent or unpowered.
    NoAck(u8),
    /// Target kept answering WAIT.
    Wait,
    /// FAULT answer; sticky errors were cleared.
    Fault,
    /// Parity mismatch on read data.
    Parity,
    /// Operation did not finish in time (e.g. flash busy, core not halting).
    Timeout,
    /// Target-level error (flash status error, unsupported operation).
    Target(&'static str),
}

pub type Result<T> = core::result::Result<T, SwdError>;

const ACK_OK: u8 = 0b001;
const ACK_WAIT: u8 = 0b010;
const ACK_FAULT: u8 = 0b100;

// DP register addresses (A[3:2]).
pub const DP_IDCODE: u8 = 0x0; // R
pub const DP_ABORT: u8 = 0x0; // W
pub const DP_CTRL_STAT: u8 = 0x4;
pub const DP_SELECT: u8 = 0x8; // W
pub const DP_RDBUFF: u8 = 0xC; // R

// MEM-AP registers.
const AP_CSW: u8 = 0x00;
const AP_TAR: u8 = 0x04;
const AP_DRW: u8 = 0x0C;
const AP_IDR: u8 = 0xFC;

const CSW_SIZE8: u32 = 0b000;
const CSW_SIZE16: u32 = 0b001;
const CSW_SIZE32: u32 = 0b010;
const CSW_ADDRINC_SINGLE: u32 = 0b01 << 4;

pub struct Swd<'d> {
    clk: Flex<'d>,
    dio: Flex<'d>,
    nrst: Flex<'d>,
    /// Target 3V3 sense (input only, never driven).
    vref: Flex<'d>,
    /// Busy-loop iterations per half clock period (0 = as fast as GPIO allows).
    pub half_period: u32,
    select_cache: Option<u32>,
    csw_base: u32,
    csw_cache: Option<u32>,
    pub dp_idcode: u32,
    pub ap_idr: u32,
    pub swapped: bool,
    /// SWD multidrop (ADIv5.2) target selector, e.g. RP2040 core 0 = 0x01002927.
    pub targetsel: Option<u32>,
    pub drive: u8,
}

impl<'d> Swd<'d> {
    pub fn new(mut clk: Flex<'d>, mut dio: Flex<'d>, mut nrst: Flex<'d>, mut vref: Flex<'d>) -> Self {
        vref.set_output_enable(false);
        vref.apply_input_config(&InputConfig::default().with_pull(Pull::Down));
        vref.set_input_enable(true);

        // 5 mA: soft edges. 20 mA (the default) rings on jumper wires and the
        // target sees extra clocks.
        let out = OutputConfig::default().with_drive_strength(DriveStrength::_5mA);
        clk.apply_output_config(&out);
        clk.set_low();
        clk.set_output_enable(true);

        dio.apply_input_config(&InputConfig::default().with_pull(Pull::Up));
        dio.apply_output_config(&out);
        dio.set_input_enable(true);
        dio.set_high();
        dio.set_output_enable(true);

        // NRST: released = Hi-Z with pull-up, asserted = driven low.
        nrst.apply_input_config(&InputConfig::default().with_pull(Pull::Up));
        nrst.apply_output_config(&OutputConfig::default());
        nrst.set_input_enable(true);
        nrst.set_low();
        nrst.set_output_enable(false);

        Self {
            clk,
            dio,
            nrst,
            vref,
            half_period: 2, // ~3.4 MHz at 160 MHz CPU (with 5 mA drive; 0 = ~4.9 MHz also works)
            select_cache: None,
            csw_base: 0x2300_0000,
            csw_cache: None,
            dp_idcode: 0,
            ap_idr: 0,
            swapped: false,
            targetsel: None,
            drive: 0,
        }
    }

    /// True when the target's 3V3 is present on the VTref pin.
    pub fn target_powered(&self) -> bool {
        self.vref.is_high()
    }

    pub fn set_nrst(&mut self, asserted: bool) {
        self.nrst.set_output_enable(asserted);
    }

    pub fn nrst_is_low(&self) -> bool {
        self.nrst.is_low()
    }

    #[inline(always)]
    fn delay(&self) {
        for i in 0..self.half_period {
            black_box(i);
        }
    }

    #[inline(always)]
    fn clock(&mut self) {
        self.clk.set_high();
        self.delay();
        self.clk.set_low();
        self.delay();
    }

    #[inline(always)]
    fn write_bits(&mut self, mut value: u32, count: u32) {
        for _ in 0..count {
            if value & 1 != 0 {
                self.dio.set_high();
            } else {
                self.dio.set_low();
            }
            value >>= 1;
            self.clock();
        }
    }

    #[inline(always)]
    fn read_bits(&mut self, count: u32) -> u32 {
        let mut value = 0u32;
        for i in 0..count {
            if self.dio.is_high() {
                value |= 1 << i;
            }
            self.clock();
        }
        value
    }

    fn turnaround_to_input(&mut self) {
        self.dio.set_output_enable(false);
        self.clock();
    }

    fn turnaround_to_output(&mut self) {
        self.clock();
        self.dio.set_output_enable(true);
    }

    /// Swap SWCLK/SWDIO roles (for crossed wires). Returns true if now swapped.
    pub fn swap_pins(&mut self) -> bool {
        core::mem::swap(&mut self.clk, &mut self.dio);
        self.clk.set_low();
        self.clk.set_output_enable(true);
        self.clk.apply_input_config(&InputConfig::default());
        self.dio.apply_input_config(&InputConfig::default().with_pull(Pull::Up));
        self.dio.set_input_enable(true);
        self.dio.set_high();
        self.dio.set_output_enable(true);
        self.swapped = !self.swapped;
        self.swapped
    }

    /// Diagnostics: line reset, IDCODE read request, return 40 raw bits
    /// (3 ACK + 32 data + parity + spare), LSB = first bit on the wire.
    pub fn raw_idcode_bits(&mut self) -> u64 {
        self.line_reset_and_switch();
        self.dio.set_output_enable(true);
        self.write_bits(0xA5, 8); // start, DP, read, A=0, parity, stop, park
        self.turnaround_to_input();
        let lo = self.read_bits(32) as u64;
        let hi = self.read_bits(8) as u64;
        self.turnaround_to_output();
        self.write_bits(0, 8);
        lo | hi << 32
    }

    /// Output drive strength for SWCLK/SWDIO: 0 = 5 mA (softest edges) .. 3 = 40 mA.
    pub fn set_drive(&mut self, level: u8) {
        let ds = match level {
            0 => DriveStrength::_5mA,
            1 => DriveStrength::_10mA,
            2 => DriveStrength::_20mA,
            _ => DriveStrength::_40mA,
        };
        let cfg = OutputConfig::default().with_drive_strength(ds);
        self.clk.apply_output_config(&cfg);
        self.dio.apply_output_config(&cfg);
        self.drive = level.min(3);
    }

    /// Diagnostics: drive each line high/low and read the pad back.
    /// Returns [clk_hi, clk_lo, dio_hi, dio_lo] as read from the pads.
    pub fn pad_readback(&mut self) -> [bool; 4] {
        let d = esp_hal::delay::Delay::new();
        self.clk.set_input_enable(true);
        self.clk.set_high();
        d.delay_micros(50);
        let clk_hi = self.clk.is_high();
        self.clk.set_low();
        d.delay_micros(50);
        let clk_lo = self.clk.is_high();
        self.dio.set_output_enable(true);
        self.dio.set_high();
        d.delay_micros(50);
        let dio_hi = self.dio.is_high();
        self.dio.set_low();
        d.delay_micros(50);
        let dio_lo = self.dio.is_high();
        self.dio.set_high();
        [clk_hi, clk_lo, dio_hi, dio_lo]
    }

    /// Diagnostics: SWDIO level when released, with the ESP pull-up and pull-down.
    pub fn dio_levels(&mut self) -> (bool, bool, bool) {
        self.dio.set_output_enable(false);
        let with_up = self.dio.is_high();
        self.dio.apply_input_config(&InputConfig::default().with_pull(Pull::Down));
        esp_hal::delay::Delay::new().delay_micros(200);
        let with_down = self.dio.is_high();
        self.dio.apply_input_config(&InputConfig::default().with_pull(Pull::None));
        esp_hal::delay::Delay::new().delay_micros(200);
        let floating = self.dio.is_high();
        self.dio.apply_input_config(&InputConfig::default().with_pull(Pull::Up));
        self.dio.set_high();
        self.dio.set_output_enable(true);
        (with_up, with_down, floating)
    }

    /// Measure the SWCLK frequency produced by the current delay setting.
    pub fn measure_khz(&mut self) -> u32 {
        self.dio.set_output_enable(true);
        let t0 = esp_hal::time::Instant::now();
        self.write_bits(0, 32 * 100);
        self.write_bits(0, 0);
        let us = t0.elapsed().as_micros().max(1) as u32;
        let bits = 32 * 100;
        (bits * 1000 / us).max(1)
    }

    /// Line reset, JTAG-to-SWD switch, line reset, idle.
    pub fn line_reset_and_switch(&mut self) {
        self.dio.set_output_enable(true);
        self.write_bits(0xFFFF_FFFF, 32);
        self.write_bits(0xFFFF_FFFF, 28);
        self.write_bits(0xE79E, 16);
        self.write_bits(0xFFFF_FFFF, 32);
        self.write_bits(0xFFFF_FFFF, 28);
        self.write_bits(0, 8);
        self.select_cache = None;
        self.csw_cache = None;
    }

    /// Dormant-to-SWD wakeup (ADIv6 / multidrop parts), then line reset.
    pub fn dormant_wakeup(&mut self) {
        self.dio.set_output_enable(true);
        self.write_bits(0xFF, 8);
        // Selection alert sequence (128 bits), LSB first.
        for w in [0x6209_F392u32, 0x8685_2D95, 0xE3DD_AFE9, 0x19BC_0EA2] {
            self.write_bits(w, 32);
        }
        self.write_bits(0, 4);
        self.write_bits(0x1A, 8); // SWD activation code
        self.line_reset_and_switch();
    }

    /// Write DP TARGETSEL: the ACK phase is not driven by any target, so the
    /// host just clocks through it and sends the data.
    fn write_targetsel(&mut self, value: u32) {
        let _ = self.request(false, false, 0xC);
        self.turnaround_to_output();
        self.write_bits(value, 32);
        self.write_bits(value.count_ones() & 1, 1);
        self.write_bits(0, 8);
        self.select_cache = None;
        self.csw_cache = None;
    }

    /// Line reset and, on multidrop targets, re-select the target.
    fn resync(&mut self) {
        self.line_reset_and_switch();
        if let Some(t) = self.targetsel {
            self.write_targetsel(t);
        }
    }

    fn request(&mut self, ap: bool, read: bool, addr: u8) -> u8 {
        let a2 = (addr >> 2) & 1;
        let a3 = (addr >> 3) & 1;
        let parity = (ap as u8 + read as u8 + a2 + a3) & 1;
        let req: u32 = 1
            | (ap as u32) << 1
            | (read as u32) << 2
            | (a2 as u32) << 3
            | (a3 as u32) << 4
            | (parity as u32) << 5
            | 0 << 6
            | 1 << 7;
        self.dio.set_output_enable(true);
        self.write_bits(req, 8);
        self.turnaround_to_input();
        self.read_bits(3) as u8
    }

    fn raw_read(&mut self, ap: bool, addr: u8) -> Result<u32> {
        for _ in 0..1000 {
            let ack = self.request(ap, true, addr);
            match ack {
                ACK_OK => {
                    let data = self.read_bits(32);
                    let parity = self.read_bits(1);
                    self.turnaround_to_output();
                    self.write_bits(0, 8);
                    if parity != data.count_ones() & 1 {
                        return Err(SwdError::Parity);
                    }
                    return Ok(data);
                }
                ACK_WAIT => {
                    self.turnaround_to_output();
                    self.write_bits(0, 2);
                }
                ACK_FAULT => {
                    self.turnaround_to_output();
                    self.write_bits(0, 2);
                    self.clear_sticky();
                    return Err(SwdError::Fault);
                }
                other => {
                    // Clock out the would-be data phase so the line recovers.
                    self.read_bits(33);
                    self.turnaround_to_output();
                    self.resync();
                    return Err(SwdError::NoAck(other));
                }
            }
        }
        self.dap_abort();
        Err(SwdError::Wait)
    }

    fn raw_write(&mut self, ap: bool, addr: u8, data: u32) -> Result<()> {
        for _ in 0..1000 {
            let ack = self.request(ap, false, addr);
            self.turnaround_to_output();
            match ack {
                ACK_OK => {
                    self.write_bits(data, 32);
                    self.write_bits(data.count_ones() & 1, 1);
                    self.write_bits(0, 8);
                    return Ok(());
                }
                ACK_WAIT => self.write_bits(0, 2),
                ACK_FAULT => {
                    self.write_bits(0, 2);
                    self.clear_sticky();
                    return Err(SwdError::Fault);
                }
                other => {
                    self.write_bits(0, 33);
                    self.resync();
                    return Err(SwdError::NoAck(other));
                }
            }
        }
        self.dap_abort();
        Err(SwdError::Wait)
    }

    /// Cancel a stalled AP transaction (DAPABORT) and clear sticky flags.
    fn dap_abort(&mut self) {
        let _ = self.request(false, false, DP_ABORT);
        self.turnaround_to_output();
        self.write_bits(0x1F, 32);
        self.write_bits(0x1F_u32.count_ones() & 1, 1);
        self.write_bits(0, 8);
    }

    fn clear_sticky(&mut self) {
        // ORUNERRCLR | WDERRCLR | STKERRCLR | STKCMPCLR; ignore result.
        let _ = self.request(false, false, DP_ABORT);
        self.turnaround_to_output();
        self.write_bits(0x1E, 32);
        self.write_bits(0x1E_u32.count_ones() & 1, 1);
        self.write_bits(0, 8);
    }

    pub fn dp_read(&mut self, addr: u8) -> Result<u32> {
        self.raw_read(false, addr)
    }

    pub fn dp_write(&mut self, addr: u8, data: u32) -> Result<()> {
        self.raw_write(false, addr, data)
    }

    fn select(&mut self, apsel: u8, addr: u8) -> Result<()> {
        let sel = (apsel as u32) << 24 | (addr as u32 & 0xF0);
        if self.select_cache != Some(sel) {
            self.dp_write(DP_SELECT, sel)?;
            self.select_cache = Some(sel);
        }
        Ok(())
    }

    pub fn ap_read(&mut self, apsel: u8, addr: u8) -> Result<u32> {
        self.select(apsel, addr)?;
        self.raw_read(true, addr & 0x0C)?; // posted
        self.dp_read(DP_RDBUFF)
    }

    pub fn ap_write(&mut self, apsel: u8, addr: u8, data: u32) -> Result<()> {
        self.select(apsel, addr)?;
        self.raw_write(true, addr & 0x0C, data)
    }

    /// Full connect: wake SWD, read IDCODE, power up debug domain, find MEM-AP 0.
    /// Connect to a multidrop target (dormant wake-up + TARGETSEL) and remember it.
    pub fn connect_multidrop(&mut self, targetsel: u32) -> Result<u32> {
        self.targetsel = Some(targetsel);
        match self.connect() {
            Ok(id) => Ok(id),
            Err(e) => {
                self.targetsel = None;
                Err(e)
            }
        }
    }

    pub fn connect(&mut self) -> Result<u32> {
        let id = if let Some(t) = self.targetsel {
            self.dormant_wakeup();
            self.write_targetsel(t);
            self.dp_read(DP_IDCODE)?
        } else {
            self.line_reset_and_switch();
            match self.dp_read(DP_IDCODE) {
                Ok(id) => id,
                Err(_) => {
                    self.dormant_wakeup();
                    self.dp_read(DP_IDCODE)?
                }
            }
        };
        self.dp_idcode = id;
        self.dp_write(DP_ABORT, 0x1F)?; // DAPABORT + clear sticky errors
        self.dp_write(DP_SELECT, 0)?;
        self.select_cache = Some(0);
        self.dp_write(DP_CTRL_STAT, 0x5000_0000)?; // CSYSPWRUPREQ | CDBGPWRUPREQ
        let mut ok = false;
        for _ in 0..100 {
            if self.dp_read(DP_CTRL_STAT)? & 0xA000_0000 == 0xA000_0000 {
                ok = true;
                break;
            }
        }
        if !ok {
            return Err(SwdError::Target("debug power-up not acknowledged"));
        }
        self.ap_idr = self.ap_read(0, AP_IDR)?;
        let csw = self.ap_read(0, AP_CSW)?;
        self.csw_base = match csw & 0xFF00_0000 {
            0 => 0x2300_0000,
            hi => hi,
        };
        self.csw_cache = None;
        Ok(id)
    }

    fn set_csw(&mut self, size: u32) -> Result<()> {
        let csw = self.csw_base | CSW_ADDRINC_SINGLE | size;
        if self.csw_cache != Some(csw) {
            self.ap_write(0, AP_CSW, csw)?;
            self.csw_cache = Some(csw);
        }
        Ok(())
    }

    pub fn read32(&mut self, addr: u32) -> Result<u32> {
        self.set_csw(CSW_SIZE32)?;
        self.ap_write(0, AP_TAR, addr)?;
        self.ap_read(0, AP_DRW)
    }

    pub fn write32(&mut self, addr: u32, data: u32) -> Result<()> {
        self.set_csw(CSW_SIZE32)?;
        self.ap_write(0, AP_TAR, addr)?;
        self.ap_write(0, AP_DRW, data)
    }

    pub fn write16(&mut self, addr: u32, data: u16) -> Result<()> {
        self.set_csw(CSW_SIZE16)?;
        self.ap_write(0, AP_TAR, addr)?;
        self.ap_write(0, AP_DRW, (data as u32) << ((addr & 2) * 8))
    }

    pub fn write8(&mut self, addr: u32, data: u8) -> Result<()> {
        self.set_csw(CSW_SIZE8)?;
        self.ap_write(0, AP_TAR, addr)?;
        self.ap_write(0, AP_DRW, (data as u32) << ((addr & 3) * 8))
    }

    pub fn read8(&mut self, addr: u32) -> Result<u8> {
        let w = self.read32(addr & !3)?;
        Ok((w >> ((addr & 3) * 8)) as u8)
    }

    /// Word-aligned block read with TAR auto-increment (re-armed every 1 KiB).
    pub fn read_block32(&mut self, addr: u32, out: &mut [u32]) -> Result<()> {
        self.set_csw(CSW_SIZE32)?;
        let mut i = 0;
        while i < out.len() {
            let a = addr + (i as u32) * 4;
            let chunk = (((0x400 - (a & 0x3FF)) / 4) as usize).min(out.len() - i);
            self.ap_write(0, AP_TAR, a)?;
            self.select(0, AP_DRW)?;
            self.raw_read(true, AP_DRW)?; // prime
            for j in 0..chunk {
                out[i + j] = if j + 1 < chunk {
                    self.raw_read(true, AP_DRW)?
                } else {
                    self.dp_read(DP_RDBUFF)?
                };
            }
            i += chunk;
        }
        Ok(())
    }

    /// Word-aligned block write with TAR auto-increment.
    pub fn write_block32(&mut self, addr: u32, data: &[u32]) -> Result<()> {
        self.set_csw(CSW_SIZE32)?;
        let mut i = 0;
        while i < data.len() {
            let a = addr + (i as u32) * 4;
            let chunk = (((0x400 - (a & 0x3FF)) / 4) as usize).min(data.len() - i);
            self.ap_write(0, AP_TAR, a)?;
            self.select(0, AP_DRW)?;
            for j in 0..chunk {
                self.raw_write(true, AP_DRW, data[i + j])?;
            }
            i += chunk;
        }
        Ok(())
    }

    /// Half-word block write (needed by STM32F0/F1/F3 flash programming).
    pub fn write_block16(&mut self, addr: u32, data: &[u16]) -> Result<()> {
        self.set_csw(CSW_SIZE16)?;
        let mut i = 0;
        while i < data.len() {
            let a = addr + (i as u32) * 2;
            let chunk = (((0x400 - (a & 0x3FF)) / 2) as usize).min(data.len() - i);
            self.ap_write(0, AP_TAR, a)?;
            self.select(0, AP_DRW)?;
            for j in 0..chunk {
                let aa = a + (j as u32) * 2;
                self.raw_write(true, AP_DRW, (data[i + j] as u32) << ((aa & 2) * 8))?;
            }
            i += chunk;
        }
        Ok(())
    }

    /// Arbitrary byte read.
    pub fn read_mem(&mut self, addr: u32, out: &mut [u8]) -> Result<()> {
        let start = addr & !3;
        let end = (addr + out.len() as u32 + 3) & !3;
        let mut words = [0u32; 64];
        let mut a = start;
        let mut o = 0usize;
        while a < end {
            let n = (((end - a) / 4) as usize).min(words.len());
            self.read_block32(a, &mut words[..n])?;
            for w in &words[..n] {
                for b in w.to_le_bytes() {
                    if a >= addr && o < out.len() {
                        out[o] = b;
                        o += 1;
                    }
                    a += 1;
                }
            }
        }
        Ok(())
    }

    /// Arbitrary byte write (RAM / peripherals).
    pub fn write_mem(&mut self, mut addr: u32, mut data: &[u8]) -> Result<()> {
        while !data.is_empty() && addr & 3 != 0 {
            self.write8(addr, data[0])?;
            addr += 1;
            data = &data[1..];
        }
        let mut words = [0u32; 64];
        while data.len() >= 4 {
            let n = (data.len() / 4).min(words.len());
            for (i, w) in words[..n].iter_mut().enumerate() {
                *w = u32::from_le_bytes(data[i * 4..i * 4 + 4].try_into().unwrap());
            }
            self.write_block32(addr, &words[..n])?;
            addr += n as u32 * 4;
            data = &data[n * 4..];
        }
        for &b in data {
            self.write8(addr, b)?;
            addr += 1;
        }
        Ok(())
    }
}
