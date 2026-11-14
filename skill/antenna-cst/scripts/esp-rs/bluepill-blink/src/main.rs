//! Blue Pill (STM32F103C8) blink on PC13 via raw registers, HSI 8 MHz.
#![no_std]
#![no_main]

use core::ptr::{read_volatile, write_volatile};
use cortex_m_rt::entry;
use panic_halt as _;

const RCC_APB2ENR: *mut u32 = 0x4002_1018 as *mut u32;
const GPIOC_CRH: *mut u32 = 0x4001_1004 as *mut u32;
const GPIOC_BSRR: *mut u32 = 0x4001_1010 as *mut u32;
const GPIOB_CRL: *mut u32 = 0x4001_0C00 as *mut u32;
const GPIOB_BSRR: *mut u32 = 0x4001_0C10 as *mut u32;

#[entry]
fn main() -> ! {
    unsafe {
        write_volatile(RCC_APB2ENR, read_volatile(RCC_APB2ENR) | 1 << 4 | 1 << 3); // IOPCEN | IOPBEN
        // PC13: output push-pull 2 MHz (MODE=10, CNF=00)
        let crh = read_volatile(GPIOC_CRH) & !(0xF << 20);
        write_volatile(GPIOC_CRH, crh | 0x2 << 20);
        // PB2 (LED on WeAct BluePill Plus): output push-pull 2 MHz
        let crl = read_volatile(GPIOB_CRL) & !(0xF << 8);
        write_volatile(GPIOB_CRL, crl | 0x2 << 8);
    }
    // Heartbeat: three short flashes, then a pause (~1.2 s period at HSI 8 MHz).
    // LED on WeAct/Blue Pill is active-low on PC13; PB2 is driven the opposite way.
    let led = |on: bool| unsafe {
        write_volatile(GPIOC_BSRR, if on { 1 << (13 + 16) } else { 1 << 13 });
        write_volatile(GPIOB_BSRR, if on { 1 << 2 } else { 1 << (2 + 16) });
    };
    loop {
        for _ in 0..3 {
            led(true);
            cortex_m::asm::delay(800_000);
            led(false);
            cortex_m::asm::delay(1_200_000);
        }
        cortex_m::asm::delay(5_600_000);
    }
}
