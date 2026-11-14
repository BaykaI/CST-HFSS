//! Blue Pill test program for the wbmp console features:
//! LED blink, a `TICKS` counter for the live-variable view, "tick N" lines on
//! USART1 (PA9 TX / PA10 RX, 115200 8N1) and on SEGGER RTT channel 0, and an
//! echo of whatever arrives on the UART or the RTT down channel.
#![no_std]
#![no_main]

use core::ptr::{addr_of, addr_of_mut, read_volatile, write_volatile};
use cortex_m_rt::entry;
use panic_halt as _;

const RCC_APB2ENR: *mut u32 = 0x4002_1018 as *mut u32;
const GPIOA_CRH: *mut u32 = 0x4001_0804 as *mut u32;
const GPIOC_CRH: *mut u32 = 0x4001_1004 as *mut u32;
const GPIOC_BSRR: *mut u32 = 0x4001_1010 as *mut u32;
const GPIOB_CRL: *mut u32 = 0x4001_0C00 as *mut u32;
const GPIOB_BSRR: *mut u32 = 0x4001_0C10 as *mut u32;
const USART1_SR: *mut u32 = 0x4001_3800 as *mut u32;
const USART1_DR: *mut u32 = 0x4001_3804 as *mut u32;
const USART1_BRR: *mut u32 = 0x4001_3808 as *mut u32;
const USART1_CR1: *mut u32 = 0x4001_380C as *mut u32;

/// Counter for the live-variable view.
#[no_mangle]
pub static mut TICKS: u32 = 0;
/// A float that changes too (tests the f32 view).
#[no_mangle]
pub static mut PHASE: f32 = 0.0;

// ---------------- minimal SEGGER RTT (1 up, 1 down) ----------------
#[repr(C)]
struct RttBuf {
    name: *const u8,
    buf: *mut u8,
    size: u32,
    wr: u32,
    rd: u32,
    flags: u32,
}
#[repr(C)]
struct RttCb {
    id: [u8; 16],
    max_up: i32,
    max_down: i32,
    up: RttBuf,
    down: RttBuf,
}
static mut UP_BUF: [u8; 1024] = [0; 1024];
static mut DOWN_BUF: [u8; 64] = [0; 64];
#[no_mangle]
static mut _SEGGER_RTT: RttCb = RttCb {
    id: [0; 16],
    max_up: 1,
    max_down: 1,
    up: RttBuf { name: core::ptr::null(), buf: core::ptr::null_mut(), size: 0, wr: 0, rd: 0, flags: 0 },
    down: RttBuf { name: core::ptr::null(), buf: core::ptr::null_mut(), size: 0, wr: 0, rd: 0, flags: 0 },
};

unsafe fn rtt_init() {
    let cb = addr_of_mut!(_SEGGER_RTT);
    (*cb).up.name = b"Terminal\0".as_ptr();
    (*cb).up.buf = addr_of_mut!(UP_BUF) as *mut u8;
    (*cb).up.size = 1024;
    (*cb).down.name = b"Terminal\0".as_ptr();
    (*cb).down.buf = addr_of_mut!(DOWN_BUF) as *mut u8;
    (*cb).down.size = 64;
    // ID last, so a debugger never finds a half-initialised block.
    let id = b"SEGGER RTT\0\0\0\0\0\0";
    for (i, &b) in id.iter().enumerate() {
        write_volatile(addr_of_mut!((*cb).id[i]), b);
    }
}

unsafe fn rtt_write(s: &[u8]) {
    let cb = addr_of_mut!(_SEGGER_RTT);
    for &b in s {
        let wr = read_volatile(addr_of!((*cb).up.wr));
        let next = (wr + 1) % 1024;
        if next == read_volatile(addr_of!((*cb).up.rd)) {
            return; // host not reading: drop (non-blocking mode)
        }
        write_volatile((*cb).up.buf.add(wr as usize), b);
        write_volatile(addr_of_mut!((*cb).up.wr), next);
    }
}

unsafe fn rtt_read() -> Option<u8> {
    let cb = addr_of_mut!(_SEGGER_RTT);
    let rd = read_volatile(addr_of!((*cb).down.rd));
    if rd == read_volatile(addr_of!((*cb).down.wr)) {
        return None;
    }
    let b = read_volatile((*cb).down.buf.add(rd as usize));
    write_volatile(addr_of_mut!((*cb).down.rd), (rd + 1) % 64);
    Some(b)
}

// ---------------- USART1 ----------------
unsafe fn uart_putc(b: u8) {
    while read_volatile(USART1_SR) & (1 << 7) == 0 {} // TXE
    write_volatile(USART1_DR, b as u32);
}
unsafe fn uart_getc() -> Option<u8> {
    (read_volatile(USART1_SR) & (1 << 5) != 0).then(|| read_volatile(USART1_DR) as u8) // RXNE
}

const ITM_STIM0: *mut u32 = 0xE000_0000 as *mut u32;
const ITM_TER: *const u32 = 0xE000_0E00 as *const u32;
const ITM_TCR: *const u32 = 0xE000_0E80 as *const u32;

/// ITM stimulus port 0 (SWO). Silent unless the debugger enabled ITM and port 0.
unsafe fn itm_write(s: &[u8]) {
    if read_volatile(ITM_TCR) & 1 == 0 || read_volatile(ITM_TER) & 1 == 0 {
        return;
    }
    for &b in s {
        let mut spins = 0u32;
        while read_volatile(ITM_STIM0) == 0 {
            spins += 1;
            if spins > 100_000 {
                return; // FIFO never drained: trace sink gone
            }
        }
        write_volatile(ITM_STIM0 as *mut u8, b);
    }
}

fn out(s: &[u8]) {
    unsafe {
        for &b in s {
            uart_putc(b);
        }
        rtt_write(s);
        itm_write(s);
    }
}

fn fmt_u32(mut n: u32, buf: &mut [u8; 10]) -> &[u8] {
    let mut i = buf.len();
    loop {
        i -= 1;
        buf[i] = b'0' + (n % 10) as u8;
        n /= 10;
        if n == 0 {
            return &buf[i..];
        }
    }
}

/// Test hook for the probe's fault analysis: read from an address with no
/// memory behind it -> precise BusFault -> HardFault (handler loops forever).
#[inline(never)]
fn crash() {
    out(b"crashing on purpose...\r\n");
    unsafe {
        let _ = read_volatile(0x5000_0000 as *const u32);
    }
}

#[entry]
fn main() -> ! {
    unsafe {
        // AFIO, IOPA, IOPB, IOPC, USART1
        write_volatile(RCC_APB2ENR, read_volatile(RCC_APB2ENR) | 1 | 1 << 2 | 1 << 3 | 1 << 4 | 1 << 14);
        // PA9: AF push-pull 50 MHz (0xB); PA10: input floating (0x4).
        let crh = read_volatile(GPIOA_CRH) & !(0xFF << 4);
        write_volatile(GPIOA_CRH, crh | 0xB << 4 | 0x4 << 8);
        // PC13 / PB2 LEDs: output push-pull 2 MHz.
        write_volatile(GPIOC_CRH, read_volatile(GPIOC_CRH) & !(0xF << 20) | 0x2 << 20);
        write_volatile(GPIOB_CRL, read_volatile(GPIOB_CRL) & !(0xF << 8) | 0x2 << 8);
        // 8 MHz HSI / 115200 = 69.4 -> BRR 69
        write_volatile(USART1_BRR, 69);
        write_volatile(USART1_CR1, 1 << 13 | 1 << 3 | 1 << 2); // UE | TE | RE
        rtt_init();
    }
    out(b"\r\nwbmp console test: USART1 115200 + RTT\r\n");
    let mut led = false;
    let mut spin = 0u32;
    let mut num = [0u8; 10];
    loop {
        // Echo UART / RTT input.
        unsafe {
            if let Some(c) = uart_getc() {
                out(b"[uart] ");
                out(&[c]);
                out(b"\r\n");
                if c == b'F' {
                    crash();
                }
            }
            if let Some(c) = rtt_read() {
                out(b"[rtt] ");
                out(&[c]);
                out(b"\r\n");
                if c == b'F' {
                    crash();
                }
            }
        }
        spin += 1;
        if spin < 200_000 {
            continue;
        }
        spin = 0;
        led = !led;
        unsafe {
            write_volatile(GPIOC_BSRR, if led { 1 << (13 + 16) } else { 1 << 13 });
            write_volatile(GPIOB_BSRR, if led { 1 << 2 } else { 1 << (2 + 16) });
            let t = read_volatile(addr_of!(TICKS)).wrapping_add(1);
            write_volatile(addr_of_mut!(TICKS), t);
            write_volatile(addr_of_mut!(PHASE), (t % 100) as f32 * 0.0628);
            out(b"tick ");
            out(fmt_u32(t, &mut num));
            out(b"\r\n");
        }
    }
}
