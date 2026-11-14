//! Core-0 stack high-water mark.
//!
//! The ProCpu stack (~24 KB) runs every embassy task, interrupt handlers and
//! the ROM flash routines. At boot the free part is filled with a pattern;
//! later the first overwritten word shows the deepest the stack ever got.
//! A probe that crashed with "write to the stack guard value" after a change
//! is the reason this exists: the margin is now visible on the web page.

const PAINT: u32 = 0xA5A5_A5A5;
/// Bytes kept untouched above the stack bottom: esp-hal's stack guard word
/// lives there.
const GUARD_SKIP: u32 = 256;

unsafe extern "C" {
    static _stack_end_cpu0: u32;
    static _stack_start_cpu0: u32;
}

fn bounds() -> (u32, u32) {
    // Linker symbols: only their addresses are used.
    (&raw const _stack_end_cpu0 as u32, &raw const _stack_start_cpu0 as u32)
}

/// Fill the unused stack with the pattern. Call once, early in main.
#[inline(never)]
pub fn paint() {
    let marker = 0u32;
    let sp = core::hint::black_box(&marker) as *const u32 as u32;
    let (end, _) = bounds();
    let lo = end + GUARD_SKIP;
    // Leave 512 bytes below the current frame alone.
    let hi = (sp - 512) & !3;
    critical_section::with(|_| {
        let mut a = lo;
        while a < hi {
            // SAFETY: [lo, hi) is the unused part of our own stack, below the
            // live frames, and interrupts are off while we write it.
            unsafe { core::ptr::write_volatile(a as *mut u32, PAINT) };
            a += 4;
        }
    });
}

/// (deepest use in bytes, total stack size in bytes).
pub fn usage() -> (u32, u32) {
    let (end, start) = bounds();
    let lo = end + GUARD_SKIP;
    let mut a = lo;
    while a < start {
        // SAFETY: reading our own stack region.
        if unsafe { core::ptr::read_volatile(a as *const u32) } != PAINT {
            break;
        }
        a += 4;
    }
    (start - a, start - end)
}
