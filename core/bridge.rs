#![no_std]
#[panic_handler]
fn panic(_: &core::panic::PanicInfo) -> ! {
    extern "C" {
        fn abort() -> !;
    }
    unsafe { abort() }
}
mod policy {
    include!("policy.rs");
}
// Zig borrows immutable slices only for the duration of a call.
unsafe fn bytes<'a>(p: *const u8, n: usize) -> &'a [u8] {
    if n == 0 {
        &[]
    } else {
        core::slice::from_raw_parts(p, n)
    }
}
#[no_mangle]
pub unsafe extern "C" fn io_wildcard(p0: *const u8, n0: usize, p1: *const u8, n1: usize) -> bool {
    policy::wildcard(bytes(p0, n0), bytes(p1, n1))
}
#[no_mangle]
pub unsafe extern "C" fn io_valid(p0: *const u8, n0: usize) -> bool {
    policy::valid(bytes(p0, n0))
}
#[no_mangle]
pub unsafe extern "C" fn io_command(p0: *const u8, n0: usize, p1: *const u8, n1: usize) -> bool {
    policy::command(bytes(p0, n0), bytes(p1, n1))
}
#[no_mangle]
pub unsafe extern "C" fn io_substitution(p0: *const u8, n0: usize) -> bool {
    policy::substitution(bytes(p0, n0))
}
#[no_mangle]
pub unsafe extern "C" fn io_redirect(p0: *const u8, n0: usize) -> bool {
    policy::redirect(bytes(p0, n0))
}
#[no_mangle]
pub unsafe extern "C" fn io_tokens(x0: usize) -> i64 {
    policy::tokens(x0)
}
#[no_mangle]
pub unsafe extern "C" fn io_limit(x0: i64, x1: i64, x2: i64) -> i64 {
    policy::limit(x0, x1, x2)
}
#[no_mangle]
pub unsafe extern "C" fn io_fits(x0: i64, x1: i64, x2: i64) -> bool {
    policy::fits(x0, x1, x2)
}
#[no_mangle]
pub unsafe extern "C" fn io_keep(x0: i64, x1: i64) -> i64 {
    policy::keep(x0, x1)
}

// No unwinding across the C boundary. Prebuilt core references this symbol
// even in panic=abort builds. Abort if a foreign unwinder ever enters it.
#[no_mangle]
pub extern "C" fn rust_eh_personality() -> ! {
    extern "C" {
        fn abort() -> !;
    }
    unsafe { abort() }
}
