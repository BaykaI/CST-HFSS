//! Minimal HTTP/1.1 server: web UI for flashing from a phone.
//!
//!   GET  /             page (web/index.html)
//!   GET  /api/info     target status (does not halt the target)
//!   POST /api/flash?addr=0x08000000   body = raw image, streamed straight to flash
//!   GET  /api/read?addr=0x08000000&len=65536   raw memory dump (target keeps running)
//!   POST /api/swo?on=1&baud=2000000&cpu=8000000   ITM trace over the SWO pin (GPIO16)
//!   POST /api/write?addr=0x20000000   body = raw bytes -> RAM/peripherals (target keeps running)
//!   GET  /api/optbytes                 option bytes (F0/F1/F3)
//!   POST /api/optbytes                 body = 8 bytes RDP,USER,Data0,Data1,WRP0..3; programs + resets
//!   POST /api/reset    reset and run
//!   POST /api/erase    mass erase
//!   POST /api/ota      body = probe app image (espflash save-image), then reboot

use alloc::format;
use alloc::string::String;

use embassy_net::Stack;
use embassy_net::tcp::TcpSocket;
use embassy_sync::blocking_mutex::raw::CriticalSectionRawMutex;
use embassy_sync::mutex::Mutex;
use embassy_time::{Duration, Instant, Timer};
use embedded_io_async::Write as _;
use log::{info, warn};

use esp_bootloader_esp_idf::ota::OtaImageState;
use esp_bootloader_esp_idf::ota_updater::OtaUpdater;
use esp_bootloader_esp_idf::partitions::{FlashStorage, PARTITION_TABLE_MAX_LEN};

use crate::config::{self, Net, Settings, json_str};
use crate::gdb::{Target, crc32_update, json_escape};
use crate::netsvc::AP_ON;
use crate::swd::SwdError;

pub type SharedTarget = Mutex<CriticalSectionRawMutex, Target<'static>>;
pub type SharedFlash = Mutex<CriticalSectionRawMutex, FlashStorage<'static>>;

/// Everything the HTTP workers share.
pub struct Ctx {
    pub target: SharedTarget,
    pub flash: SharedFlash,
    pub settings: Mutex<CriticalSectionRawMutex, Settings>,
}

const PAGE: &[u8] = include_bytes!("../web/index.html");

pub const BUILD: &str = env!("WBMP_BUILD");

/// OTA trial at boot. A freshly written image (state New) runs "on trial":
/// it is marked PendingVerify and must call [`confirm_boot`] once it proved
/// itself (network up). If it crashes or hangs instead, the RTC watchdog
/// armed by the caller resets the chip, this function finds PendingVerify
/// again and switches back to the previous slot. Independent of whether the
/// second-stage bootloader was built with rollback support.
///
/// Returns true when this boot is a trial run.
pub fn ota_boot_check(flash: &mut FlashStorage<'static>) -> bool {
    let mut buf = [0u8; PARTITION_TABLE_MAX_LEN];
    let mut ota = match OtaUpdater::new(flash, &mut buf) {
        Ok(o) => o,
        Err(e) => {
            warn!("wbmp: no OTA partitions ({:?}) - flash once via USB with partitions.csv", e);
            return false;
        }
    };
    info!("wbmp: build {}, running slot {:?}", BUILD, ota.selected_partition());
    match ota.current_ota_state() {
        Ok(OtaImageState::New) => {
            let _ = ota.set_current_ota_state(OtaImageState::PendingVerify);
            info!("ota: new image on trial, confirmed once the network is up");
            true
        }
        Ok(OtaImageState::PendingVerify) => {
            warn!("ota: this image never confirmed itself - rolling back to the previous slot");
            let _ = ota.set_current_ota_state(OtaImageState::Invalid);
            if ota.activate_next_partition().is_ok() {
                let _ = ota.set_current_ota_state(OtaImageState::Valid);
                esp_hal::system::software_reset();
            }
            warn!("ota: rollback failed, keeping this image");
            false
        }
        _ => false,
    }
}

/// Mark the running image as good (ends an OTA trial).
pub fn confirm_boot(flash: &mut FlashStorage<'static>) {
    let mut buf = [0u8; PARTITION_TABLE_MAX_LEN];
    if let Ok(mut ota) = OtaUpdater::new(flash, &mut buf) {
        if let Ok(OtaImageState::New | OtaImageState::PendingVerify) = ota.current_ota_state() {
            match ota.set_current_ota_state(OtaImageState::Valid) {
                Ok(()) => info!("ota: image confirmed"),
                Err(e) => warn!("ota: confirm failed: {:?}", e),
            }
        }
    }
}

/// One HTTP worker; run several so a new request is never refused while
/// another socket is closing.
pub async fn serve(stack: Stack<'static>, ctx: &'static Ctx) -> ! {
    let mut rx = [0u8; 4096];
    let mut tx = [0u8; 4096];
    loop {
        let mut sock = TcpSocket::new(stack, &mut rx, &mut tx);
        sock.set_timeout(Some(Duration::from_secs(20)));
        sock.set_nagle_enabled(false);
        if sock.accept(80).await.is_err() {
            Timer::after(Duration::from_millis(100)).await;
            continue;
        }
        if let Err(e) = handle(&mut sock, ctx).await {
            warn!("http: {}", e);
        }
        sock.close();
        let _ = sock.flush().await;
        Timer::after(Duration::from_millis(50)).await;
        sock.abort();
    }
}

struct Request<'a> {
    method: &'a str,
    path: &'a str,
    query: &'a str,
    content_length: usize,
}

fn parse_request(head: &str) -> Option<Request<'_>> {
    let mut lines = head.split("\r\n");
    let mut first = lines.next()?.split(' ');
    let method = first.next()?;
    let target = first.next()?;
    let (path, query) = target.split_once('?').unwrap_or((target, ""));
    let mut content_length = 0;
    for l in lines {
        if let Some((k, v)) = l.split_once(':') {
            if k.trim().eq_ignore_ascii_case("content-length") {
                content_length = v.trim().parse().ok()?;
            }
        }
    }
    Some(Request { method, path, query, content_length })
}

fn query_param<'a>(query: &'a str, key: &str) -> Option<&'a str> {
    query.split('&').find_map(|kv| {
        let (k, v) = kv.split_once('=')?;
        (k == key).then_some(v)
    })
}

fn parse_addr(s: &str) -> Option<u32> {
    let s = s.trim();
    let hex = s.strip_prefix("0x").or_else(|| s.strip_prefix("0X")).unwrap_or(s);
    u32::from_str_radix(hex, 16).ok()
}

async fn respond(sock: &mut TcpSocket<'_>, status: &str, ctype: &str, body: &[u8]) -> Result<(), &'static str> {
    let head = format!(
        "HTTP/1.1 {}\r\nContent-Type: {}\r\nContent-Length: {}\r\nCache-Control: no-store\r\nConnection: close\r\n\r\n",
        status,
        ctype,
        body.len()
    );
    sock.write_all(head.as_bytes()).await.map_err(|_| "write")?;
    sock.write_all(body).await.map_err(|_| "write")?;
    sock.flush().await.map_err(|_| "flush")
}

async fn json(sock: &mut TcpSocket<'_>, status: &str, body: &str) -> Result<(), &'static str> {
    respond(sock, status, "application/json", body.as_bytes()).await
}

fn err_json(e: SwdError) -> String {
    crate::status::fail();
    format!("{{\"ok\":false,\"error\":\"{}\"}}", json_escape(&format!("{:?}", e)))
}

async fn handle(
    sock: &mut TcpSocket<'_>,
    ctx: &'static Ctx,
) -> Result<(), &'static str> {
    let (target, flash) = (&ctx.target, &ctx.flash);
    // Read the header block; whatever follows it is the start of the body.
    let mut buf = [0u8; 2048];
    let mut len = 0;
    let head_end = loop {
        if len == buf.len() {
            return respond(sock, "431 Request Header Fields Too Large", "text/plain", b"").await;
        }
        let n = sock.read(&mut buf[len..]).await.map_err(|_| "read")?;
        if n == 0 {
            return Ok(());
        }
        len += n;
        if let Some(p) = buf[..len].windows(4).position(|w| w == b"\r\n\r\n") {
            break p + 4;
        }
    };
    let head = core::str::from_utf8(&buf[..head_end]).map_err(|_| "utf8")?;
    let Some(req) = parse_request(head) else {
        return respond(sock, "400 Bad Request", "text/plain", b"bad request").await;
    };
    let (method, path, query, content_length) = (req.method, req.path, req.query, req.content_length);
    let (path, query) = (String::from(path), String::from(query));
    let body_start = head_end;

    match (method, path.as_str()) {
        ("GET", "/") | ("GET", "/index.html") => respond(sock, "200 OK", "text/html; charset=utf-8", PAGE).await,
        ("GET", "/favicon.ico") => respond(sock, "204 No Content", "text/plain", b"").await,
        ("GET", "/api/info") => {
            let Ok(mut t) = lock_wait(target).await else {
                return json(sock, "409 Conflict", "{\"busy\":true}").await;
            };
            let mut body = t.info_json();
            drop(t);
            body.pop(); // '}'
            let (stack_used, stack_size) = crate::stackmon::usage();
            body.push_str(&format!(",\"build\":{},\"stack_used\":{},\"stack_size\":{}}}", BUILD, stack_used, stack_size));
            json(sock, "200 OK", &body).await
        }
        ("GET", "/api/read") => {
            let addr = query_param(&query, "addr").and_then(parse_addr);
            let len = query_param(&query, "len").and_then(|v| v.parse::<u32>().ok().or_else(|| parse_addr(v)));
            match (addr, len) {
                (Some(a), Some(l)) if l > 0 && l <= MAX_READ => read_memory(sock, target, a, l).await,
                _ => json(sock, "400 Bad Request", "{\"ok\":false,\"error\":\"need addr=0x.. and len=1..4194304\"}").await,
            }
        }
        ("POST", "/api/write") => {
            let Some(addr) = query_param(&query, "addr").and_then(parse_addr) else {
                return json(sock, "400 Bad Request", "{\"ok\":false,\"error\":\"need addr=0x..\"}").await;
            };
            if content_length == 0 || content_length > 4096 {
                return json(sock, "400 Bad Request", "{\"ok\":false,\"error\":\"body must be 1..4096 bytes\"}").await;
            }
            let mut body = alloc::vec![0u8; content_length];
            let already = (len - body_start).min(content_length);
            body[..already].copy_from_slice(&buf[body_start..body_start + already]);
            read_exact(sock, &mut body[already..]).await?;
            let Ok(mut t) = lock_wait(target).await else {
                return json(sock, "409 Conflict", "{\"ok\":false,\"error\":\"busy (GDB session)\"}").await;
            };
            let r = t.write_live(addr, &body);
            drop(t);
            json(sock, "200 OK", &r.map(|_| format!("{{\"ok\":true,\"bytes\":{}}}", content_length)).unwrap_or_else(err_json)).await
        }
        ("GET", "/api/optbytes") => {
            let Ok(mut t) = lock_wait(target).await else {
                return json(sock, "409 Conflict", "{\"ok\":false,\"error\":\"busy (GDB session)\"}").await;
            };
            let r = t.option_bytes_json();
            drop(t);
            json(sock, "200 OK", &r.unwrap_or_else(err_json)).await
        }
        ("POST", "/api/optbytes") => {
            if content_length != 8 {
                return json(sock, "400 Bad Request", "{\"ok\":false,\"error\":\"body must be exactly 8 bytes\"}").await;
            }
            let mut body = [0u8; 8];
            let already = (len - body_start).min(8);
            body[..already].copy_from_slice(&buf[body_start..body_start + already]);
            read_exact(sock, &mut body[already..]).await?;
            let Ok(mut t) = lock_wait(target).await else {
                return json(sock, "409 Conflict", "{\"ok\":false,\"error\":\"busy (GDB session)\"}").await;
            };
            info!("option bytes <- {:02x?}", body);
            let _busy = crate::status::Busy::new();
            let r = t.option_bytes_write(&body);
            drop(t);
            json(sock, "200 OK", &r.map(|_| String::from("{\"ok\":true}")).unwrap_or_else(err_json)).await
        }
        ("POST", "/api/reset") => {
            let Ok(mut t) = lock_wait(target).await else {
                return json(sock, "409 Conflict", "{\"ok\":false,\"error\":\"busy (GDB session)\"}").await;
            };
            let r = t.reset_run();
            drop(t);
            json(sock, "200 OK", &r.map(|_| String::from("{\"ok\":true}")).unwrap_or_else(err_json)).await
        }
        ("POST", "/api/erase") => {
            let Ok(mut t) = lock_wait(target).await else {
                return json(sock, "409 Conflict", "{\"ok\":false,\"error\":\"busy (GDB session)\"}").await;
            };
            let t0 = Instant::now();
            let _busy = crate::status::Busy::new();
            let r = t.mass_erase();
            drop(t);
            let body = match r {
                Ok(()) => format!("{{\"ok\":true,\"ms\":{}}}", t0.elapsed().as_millis()),
                Err(e) => err_json(e),
            };
            json(sock, "200 OK", &body).await
        }
        ("POST", "/api/flash") => {
            let addr = query_param(&query, "addr").and_then(parse_addr).unwrap_or(0x0800_0000);
            let already = len - body_start;
            let mut first = [0u8; 2048];
            first[..already].copy_from_slice(&buf[body_start..len]);
            flash_target(sock, target, addr, content_length, &first[..already]).await
        }
        ("POST", "/api/ota") => {
            let already = len - body_start;
            let mut first = [0u8; 2048];
            first[..already].copy_from_slice(&buf[body_start..len]);
            let Ok(mut f) = lock_wait(flash).await else {
                return json(sock, "409 Conflict", "{\"ok\":false,\"error\":\"update already in progress\"}").await;
            };
            ota(sock, &mut f, content_length, &first[..already]).await
        }
        ("GET", "/api/settings") => {
            let s = ctx.settings.lock().await;
            let nets: alloc::vec::Vec<String> = s.nets.iter().map(|n| json_str(&n.ssid)).collect();
            let body = format!(
                "{{\"name\":{},\"nets\":[{}],\"swd_delay\":{},\"swd_drive\":{},\"swd_swap\":{},\"uart_baud\":{},\"serial_mode\":{},\"com_ctl\":{},\"ilimit_ma\":{},\"shunt_mohm\":{},\"ap\":{}}}",
                json_str(&s.name),
                nets.join(","),
                s.swd_delay,
                s.swd_drive,
                s.swd_swap,
                s.uart_baud,
                s.serial_mode,
                s.com_ctl,
                s.ilimit_ma,
                s.shunt_mohm,
                AP_ON.load(core::sync::atomic::Ordering::Relaxed)
            );
            drop(s);
            json(sock, "200 OK", &body).await
        }
        ("POST", "/api/settings") => {
            if content_length > 1024 {
                return json(sock, "413 Payload Too Large", "{\"ok\":false}").await;
            }
            let mut body = alloc::vec![0u8; content_length];
            let already = (len - body_start).min(content_length);
            body[..already].copy_from_slice(&buf[body_start..body_start + already]);
            read_exact(sock, &mut body[already..]).await?;
            let form = core::str::from_utf8(&body).unwrap_or("");
            settings_post(sock, ctx, form).await
        }
        ("GET", "/api/term") => {
            let since: u32 = query_param(&query, "since").and_then(|v| v.parse().ok()).unwrap_or(0);
            let ch = match query_param(&query, "ch") {
                Some("rtt") => &crate::term::RTT,
                Some("swo") => &crate::term::SWO,
                _ => &crate::term::UART,
            };
            let mut out = alloc::vec::Vec::new();
            let next = ch.since(since, &mut out, 4096);
            let head = format!(
                "HTTP/1.1 200 OK\r\nContent-Type: application/octet-stream\r\nContent-Length: {}\r\nX-Next: {}\r\nX-Rtt: {}\r\nCache-Control: no-store\r\nConnection: close\r\n\r\n",
                out.len(),
                next,
                crate::term::rtt_enabled() as u8
            );
            sock.write_all(head.as_bytes()).await.map_err(|_| "write")?;
            sock.write_all(&out).await.map_err(|_| "write")?;
            sock.flush().await.map_err(|_| "flush")
        }
        ("POST", "/api/term") => {
            let rtt = query_param(&query, "ch") == Some("rtt");
            if content_length > 1024 {
                return json(sock, "413 Payload Too Large", "{\"ok\":false}").await;
            }
            let mut body = alloc::vec![0u8; content_length];
            let already = (len - body_start).min(content_length);
            body[..already].copy_from_slice(&buf[body_start..body_start + already]);
            read_exact(sock, &mut body[already..]).await?;
            if rtt {
                crate::term::RTT_TX.lock(|p| p.borrow_mut().extend_from_slice(&body));
            } else {
                crate::term::UART_TX.write_all(&body).await;
            }
            json(sock, "200 OK", "{\"ok\":true}").await
        }
        ("GET", "/api/power") => json(sock, "200 OK", &crate::power::json()).await,
        ("POST", "/api/power") => {
            use core::sync::atomic::Ordering::Relaxed;
            if let Some(v) = query_param(&query, "on") {
                crate::power::WANT_ON.store(v == "1", Relaxed);
            }
            if query_param(&query, "peak") == Some("0") {
                crate::power::PEAK_UA.store(0, Relaxed);
            }
            // Let the power task apply it before answering.
            Timer::after(Duration::from_millis(120)).await;
            json(sock, "200 OK", &crate::power::json()).await
        }
        ("GET", "/api/prof") => json(sock, "200 OK", &crate::swo::prof_json()).await,
        ("POST", "/api/prof") => {
            let on = query_param(&query, "on") == Some("1");
            if query_param(&query, "reset") == Some("1") {
                crate::swo::prof_reset();
            }
            let Ok(mut t) = lock_wait(&ctx.target).await else {
                return json(sock, "409 Conflict", "{\"ok\":false,\"error\":\"busy (GDB session)\"}").await;
            };
            let r = crate::swo::prof_enable(&mut t, on);
            drop(t);
            let body = match r {
                Ok(rate) => format!("{{\"ok\":true,\"on\":{},\"rate\":{}}}", on, rate),
                Err(e) => err_json(e),
            };
            json(sock, "200 OK", &body).await
        }
        ("GET", "/api/swo") => json(sock, "200 OK", &crate::swo::status_json()).await,
        ("POST", "/api/swo") => {
            let on = query_param(&query, "on") == Some("1");
            let baud = query_param(&query, "baud").and_then(|v| v.parse::<u32>().ok()).unwrap_or(2_000_000);
            let cpu = query_param(&query, "cpu").and_then(|v| v.parse::<u32>().ok()).unwrap_or(0);
            let Ok(mut t) = lock_wait(&ctx.target).await else {
                return json(sock, "409 Conflict", "{\"ok\":false,\"error\":\"busy (GDB session)\"}").await;
            };
            let r = if on { crate::swo::enable(&mut t, cpu, baud).map(Some) } else { crate::swo::disable(&mut t).map(|_| None) };
            drop(t);
            let body = match r {
                Ok(Some(actual)) => format!("{{\"ok\":true,\"on\":true,\"baud\":{},\"actual\":{}}}", baud, actual),
                Ok(None) => String::from("{\"ok\":true,\"on\":false}"),
                Err(e) => err_json(e),
            };
            json(sock, "200 OK", &body).await
        }
        ("POST", "/api/rtt") => {
            let on = query_param(&query, "on") == Some("1");
            crate::term::RTT_ON.store(on, core::sync::atomic::Ordering::Relaxed);
            json(sock, "200 OK", &format!("{{\"ok\":true,\"on\":{}}}", on)).await
        }
        ("POST", "/api/uart_baud") => {
            let Some(b) = query_param(&query, "b").and_then(|v| v.parse::<u32>().ok()).filter(|b| (300..=3_000_000).contains(b)) else {
                return json(sock, "400 Bad Request", "{\"ok\":false,\"error\":\"b=300..3000000\"}").await;
            };
            crate::term::UART_BAUD.signal(b);
            let mut s = ctx.settings.lock().await;
            s.uart_baud = b;
            if let Ok(mut f) = lock_wait(&ctx.flash).await {
                let _ = s.save(&mut f);
            }
            json(sock, "200 OK", "{\"ok\":true}").await
        }
        ("GET", "/api/store") => {
            let Ok(mut f) = lock_wait(&ctx.flash).await else {
                return json(sock, "409 Conflict", "{\"ok\":false}").await;
            };
            let body = match crate::store::header(&mut f) {
                Some(st) => format!("{{\"stored\":true,\"addr\":{},\"len\":{}}}", st.addr, st.len),
                None => String::from("{\"stored\":false}"),
            };
            json(sock, "200 OK", &body).await
        }
        ("POST", "/api/serial/run") => {
            // One serial-mode step over Wi-Fi: flash the stored image only if the target differs.
            let (Ok(mut t), Ok(mut f)) = (lock_wait(&ctx.target).await, lock_wait(&ctx.flash).await) else {
                return json(sock, "409 Conflict", "{\"ok\":false,\"error\":\"busy\"}").await;
            };
            let _busy = crate::status::Busy::new();
            let t0 = Instant::now();
            let r = crate::serial::run_once(&mut t, &mut f);
            drop((t, f));
            let ms = t0.elapsed().as_millis();
            let body = match r {
                crate::serial::Outcome::Flashed => format!("{{\"ok\":true,\"result\":\"flashed\",\"ms\":{}}}", ms),
                crate::serial::Outcome::UpToDate => format!("{{\"ok\":true,\"result\":\"up_to_date\",\"ms\":{}}}", ms),
                crate::serial::Outcome::NoImage => String::from("{\"ok\":false,\"error\":\"no image stored on the probe\"}"),
                crate::serial::Outcome::NoTarget(e) | crate::serial::Outcome::Failed(e) => err_json(e),
            };
            json(sock, "200 OK", &body).await
        }
        ("POST", "/api/store/flash") => {
            let (Ok(mut t), Ok(mut f)) = (lock_wait(&ctx.target).await, lock_wait(&ctx.flash).await) else {
                return json(sock, "409 Conflict", "{\"ok\":false,\"error\":\"busy\"}").await;
            };
            let _busy = crate::status::Busy::new();
            let r = crate::store::flash_to_target(&mut t, &mut f);
            drop((t, f));
            let body = match r {
                Ok(st) => format!("{{\"ok\":true,\"addr\":{},\"len\":{}}}", st.addr, st.len),
                Err(e) => err_json(e),
            };
            json(sock, "200 OK", &body).await
        }
        ("GET", "/api/dbg") => {
            let Ok(mut t) = lock_wait(target).await else {
                return json(sock, "409 Conflict", "{\"busy\":true}").await;
            };
            let body = t.dbg_state_json();
            drop(t);
            json(sock, "200 OK", &body).await
        }
        ("POST", "/api/dbg") => {
            let op = query_param(&query, "op").unwrap_or("");
            let Ok(mut t) = lock_wait(target).await else {
                return json(sock, "409 Conflict", "{\"ok\":false,\"error\":\"busy (GDB session)\"}").await;
            };
            let r = t.dbg_op(op);
            let body = match r {
                Ok(()) => t.dbg_state_json(),
                Err(e) => err_json(e),
            };
            drop(t);
            json(sock, "200 OK", &body).await
        }
        ("POST", "/api/dbg/bp") => {
            let addr = query_param(&query, "addr").and_then(parse_addr);
            let on = query_param(&query, "on") != Some("0");
            let Some(addr) = addr else {
                return json(sock, "400 Bad Request", "{\"ok\":false,\"error\":\"addr=0x..\"}").await;
            };
            let Ok(mut t) = lock_wait(target).await else {
                return json(sock, "409 Conflict", "{\"ok\":false,\"error\":\"busy (GDB session)\"}").await;
            };
            let body = match t.dbg_breakpoint(addr, on) {
                Ok(true) => t.dbg_state_json(),
                Ok(false) => String::from("{\"ok\":false,\"error\":\"no free hardware breakpoint (or address outside the code region)\"}"),
                Err(e) => err_json(e),
            };
            drop(t);
            json(sock, "200 OK", &body).await
        }
        ("POST", "/api/reboot") => {
            json(sock, "200 OK", "{\"ok\":true}").await?;
            reboot_soon(sock).await
        }
        // Captive-portal probes (generate_204, hotspot-detect, ...) and stray
        // paths: send the browser to the probe's page.
        ("GET", _) => {
            let head = "HTTP/1.1 302 Found\r\nLocation: /\r\nContent-Length: 0\r\nConnection: close\r\n\r\n";
            sock.write_all(head.as_bytes()).await.map_err(|_| "write")?;
            sock.flush().await.map_err(|_| "flush")
        }
        _ => respond(sock, "404 Not Found", "text/plain", b"not found").await,
    }
}

const MAX_READ: u32 = 4 * 1024 * 1024;

/// Wait up to 3 s for a shared resource instead of answering "busy" at once
/// (the page polls while a flash or the background image copy is running).
async fn lock_wait<T>(
    m: &'static Mutex<CriticalSectionRawMutex, T>,
) -> Result<embassy_sync::mutex::MutexGuard<'static, CriticalSectionRawMutex, T>, embassy_time::TimeoutError> {
    embassy_time::with_timeout(Duration::from_secs(3), m.lock()).await
}

async fn read_exact(sock: &mut TcpSocket<'_>, mut buf: &mut [u8]) -> Result<(), &'static str> {
    while !buf.is_empty() {
        let n = sock.read(buf).await.map_err(|_| "read body")?;
        if n == 0 {
            return Err("client closed during upload");
        }
        buf = &mut buf[n..];
    }
    Ok(())
}

/// Stream target memory as application/octet-stream. Reads go through the
/// MEM-AP, so the core is not halted (RAM and peripherals show live values).
async fn read_memory(sock: &mut TcpSocket<'_>, target: &'static SharedTarget, addr: u32, len: u32) -> Result<(), &'static str> {
    let Ok(mut t) = lock_wait(target).await else {
        return json(sock, "409 Conflict", "{\"ok\":false,\"error\":\"busy (GDB session)\"}").await;
    };
    let mut chunk = [0u8; 1024];
    // Connect and read the first chunk before committing to a 200 response.
    let first = (len as usize).min(chunk.len());
    // A debugger session already owns the link; reconnecting would disturb it.
    let conn = if t.attached { Ok(0) } else { t.swd.connect() };
    if let Err(e) = conn.and_then(|_| t.swd.read_mem(addr, &mut chunk[..first])) {
        return json(sock, "200 OK", &err_json(e)).await;
    }
    let head = format!(
        "HTTP/1.1 200 OK\r\nContent-Type: application/octet-stream\r\nContent-Length: {}\r\nCache-Control: no-store\r\nConnection: close\r\n\r\n",
        len
    );
    sock.write_all(head.as_bytes()).await.map_err(|_| "write")?;
    sock.write_all(&chunk[..first]).await.map_err(|_| "write")?;
    let mut off = first as u32;
    while off < len {
        let n = ((len - off) as usize).min(chunk.len());
        if let Err(e) = t.swd.read_mem(addr + off, &mut chunk[..n]) {
            warn!("read @0x{:08x}: {:?}", addr + off, e);
            return Err("target read failed mid-stream");
        }
        sock.write_all(&chunk[..n]).await.map_err(|_| "write")?;
        off += n as u32;
    }
    sock.flush().await.map_err(|_| "flush")
}

async fn flash_target(
    sock: &mut TcpSocket<'_>,
    target: &'static SharedTarget,
    addr: u32,
    total: usize,
    first: &[u8],
) -> Result<(), &'static str> {
    let Ok(mut t) = lock_wait(target).await else {
        return json(sock, "409 Conflict", "{\"ok\":false,\"error\":\"busy (GDB session)\"}").await;
    };
    if total == 0 {
        return json(sock, "400 Bad Request", "{\"ok\":false,\"error\":\"empty image\"}").await;
    }
    let t0 = Instant::now();
    let prep = t.prepare_flash().and_then(|_| match t.flash_range() {
        Some((lo, hi)) if addr >= lo && addr as u64 + total as u64 <= hi as u64 => Ok(()),
        _ => Err(SwdError::Target("image does not fit into flash")),
    });
    if let Err(e) = prep {
        return json(sock, "200 OK", &err_json(e)).await;
    }
    info!("web flash: {} bytes @0x{:08x}", total, addr);
    let _busy = crate::status::Busy::new();
    if let Err(e) = t.flash_erase(addr, total as u32) {
        return json(sock, "200 OK", &err_json(e)).await;
    }
    let t_erase = t0.elapsed().as_millis();

    // Stream the body into flash; TCP back-pressure paces the sender.
    let mut crc = crc32_update(0xFFFF_FFFF, first);
    let mut off = 0usize;
    if !first.is_empty() {
        if let Err(e) = t.flash_write(addr, first) {
            return json(sock, "200 OK", &err_json(e)).await;
        }
        off = first.len();
    }
    let mut chunk = [0u8; 2048];
    while off < total {
        let want = (total - off).min(chunk.len());
        let n = sock.read(&mut chunk[..want]).await.map_err(|_| "read body")?;
        if n == 0 {
            return Err("client closed during upload");
        }
        crc = crc32_update(crc, &chunk[..n]);
        if let Err(e) = t.flash_write(addr + off as u32, &chunk[..n]) {
            return json(sock, "200 OK", &err_json(e)).await;
        }
        off += n;
    }
    if let Err(e) = t.finish_flash() {
        return json(sock, "200 OK", &err_json(e)).await;
    }
    let t_write = t0.elapsed().as_millis() - t_erase;
    let verify = t.crc32(addr, total as u32);
    let t_total = t0.elapsed().as_millis();
    drop(t);
    if matches!(verify, Ok(c) if c == crc) {
        crate::store::SAVE_REQ.signal((addr, total as u32));
    }
    let body = match verify {
        Ok(c) => format!(
            "{{\"ok\":{},\"bytes\":{},\"erase_ms\":{},\"write_ms\":{},\"total_ms\":{},\"verify\":\"{}\"}}",
            c == crc,
            total,
            t_erase,
            t_write,
            t_total,
            if c == crc { "OK" } else { "MISMATCH" }
        ),
        Err(e) => err_json(e),
    };
    info!("web flash done: {}", body);
    json(sock, "200 OK", &body).await
}

async fn ota(
    sock: &mut TcpSocket<'_>,
    flash: &mut FlashStorage<'static>,
    total: usize,
    first: &[u8],
) -> Result<(), &'static str> {
    macro_rules! fail {
        ($msg:expr) => {
            return json(sock, "200 OK", &format!("{{\"ok\":false,\"error\":\"{}\"}}", json_escape(&$msg))).await
        };
    }
    // The headers may arrive in a segment of their own: fetch the start of
    // the body before checking the image magic.
    let mut head = [0u8; 512];
    let first: &[u8] = if first.is_empty() && total > 0 {
        match sock.read(&mut head).await {
            Ok(n) if n > 0 => &head[..n],
            _ => return Err("read body"),
        }
    } else {
        first
    };
    if total < 1024 || first.first() != Some(&0xE9) {
        fail!(String::from("not an ESP app image (use wbmp-ota.bin from build.ps1 -Ota)"));
    }
    let t0 = Instant::now();
    let _busy = crate::status::Busy::new();
    let mut pt = [0u8; PARTITION_TABLE_MAX_LEN];
    let mut updater = match OtaUpdater::new(flash, &mut pt) {
        Ok(u) => u,
        Err(e) => fail!(format!("no OTA slots ({:?}); flash once via USB with partitions.csv", e)),
    };
    let slot;
    {
        let (mut region, next) = match updater.next_partition() {
            Ok(r) => r,
            Err(e) => fail!(format!("{:?}", e)),
        };
        slot = next;
        if total > region.capacity() {
            fail!(String::from("image larger than OTA slot"));
        }
        info!("ota: {} bytes -> {:?}", total, slot);
        // Stream into the slot one 4 KiB flash sector at a time.
        let mut sector = [0xFFu8; 4096];
        let mut fill = first.len();
        sector[..fill].copy_from_slice(first);
        let mut off = 0u32;
        let mut received = first.len();
        loop {
            while fill < sector.len() && received < total {
                let want = (sector.len() - fill).min(total - received);
                let n = sock.read(&mut sector[fill..fill + want]).await.map_err(|_| "read body")?;
                if n == 0 {
                    return Err("client closed during OTA upload");
                }
                fill += n;
                received += n;
            }
            if fill == 0 {
                break;
            }
            sector[fill..].fill(0xFF);
            if let Err(e) = region.erase(off, off + 4096).and_then(|_| region.write(off, &sector)) {
                fail!(format!("flash: {:?}", e));
            }
            off += 4096;
            fill = 0;
            if received >= total {
                break;
            }
        }
    }
    if let Err(e) = updater.activate_next_partition().and_then(|_| updater.set_current_ota_state(OtaImageState::New)) {
        fail!(format!("activate: {:?}", e));
    }
    let body = format!("{{\"ok\":true,\"bytes\":{},\"ms\":{},\"slot\":\"{:?}\"}}", total, t0.elapsed().as_millis(), slot);
    info!("ota done: {}, rebooting", body);
    json(sock, "200 OK", &body).await?;
    sock.close();
    let _ = sock.flush().await;
    Timer::after(Duration::from_millis(500)).await;
    esp_hal::system::software_reset()
}

async fn reboot_soon(sock: &mut TcpSocket<'_>) -> Result<(), &'static str> {
    sock.close();
    let _ = sock.flush().await;
    Timer::after(Duration::from_millis(500)).await;
    esp_hal::system::software_reset()
}

/// Apply a form-encoded settings change, persist it, and optionally reboot.
/// Fields: name, add_ssid + add_pass, del (ssid), swd_delay, swd_drive,
/// swd_swap, uart_baud, reboot=1.
async fn settings_post(sock: &mut TcpSocket<'_>, ctx: &'static Ctx, form: &str) -> Result<(), &'static str> {
    let field = |k: &str| {
        form.split('&').find_map(|kv| {
            let (a, b) = kv.split_once('=')?;
            (a == k).then(|| config::url_decode(b))
        })
    };
    let mut s = ctx.settings.lock().await;
    let mut err: Option<&str> = None;
    if let Some(n) = field("name") {
        let ok = !n.is_empty() && n.len() <= 24 && n.bytes().all(|c| c.is_ascii_alphanumeric() || c == b'-');
        if ok { s.name = n } else { err = Some("name: 1..24 of a-z 0-9 -") }
    }
    if let Some(ssid) = field("add_ssid") {
        let pass = field("add_pass").unwrap_or_default();
        if ssid.is_empty() || ssid.len() > 32 || pass.len() > 64 || (!pass.is_empty() && pass.len() < 8) {
            err = Some("SSID 1..32 bytes, password empty or 8..64");
        } else {
            s.nets.retain(|n| n.ssid != ssid);
            s.nets.insert(0, Net { ssid, pass });
            s.nets.truncate(config::MAX_NETS);
        }
    }
    if let Some(ssid) = field("del") {
        s.nets.retain(|n| n.ssid != ssid);
    }
    if let Some(v) = field("swd_delay").and_then(|v| v.parse().ok()) {
        s.swd_delay = v;
    }
    if let Some(v) = field("swd_drive").and_then(|v| v.parse().ok()) {
        s.swd_drive = v;
    }
    if let Some(v) = field("swd_swap") {
        s.swd_swap = v == "1";
    }
    if let Some(v) = field("uart_baud").and_then(|v| v.parse().ok()) {
        s.uart_baud = v;
    }
    if let Some(v) = field("serial_mode") {
        s.serial_mode = v == "1";
    }
    if let Some(v) = field("ilimit_ma").and_then(|v| v.parse::<u32>().ok()) {
        s.ilimit_ma = v.min(5000);
        crate::power::LIMIT_MA.store(s.ilimit_ma, core::sync::atomic::Ordering::Relaxed);
    }
    if let Some(v) = field("shunt_mohm").and_then(|v| v.parse::<u32>().ok()) {
        s.shunt_mohm = v.clamp(1, 100_000);
        crate::power::SHUNT_MOHM.store(s.shunt_mohm, core::sync::atomic::Ordering::Relaxed);
    }
    if let Some(v) = field("com_ctl").and_then(|v| v.parse::<u8>().ok()) {
        s.com_ctl = v.min(2);
        crate::term::COM_CTL.store(s.com_ctl, core::sync::atomic::Ordering::Relaxed);
    }
    if let Some(e) = err {
        return json(sock, "200 OK", &format!("{{\"ok\":false,\"error\":{}}}", json_str(e))).await;
    }
    // Apply the SWD settings immediately (if the target is not in use).
    if let Ok(mut t) = lock_wait(&ctx.target).await {
        t.apply_swd_settings(s.swd_delay, s.swd_drive, s.swd_swap);
    }
    let saved = {
        let Ok(mut f) = lock_wait(&ctx.flash).await else {
            return json(sock, "409 Conflict", "{\"ok\":false,\"error\":\"flash busy\"}").await;
        };
        s.save(&mut f)
    };
    drop(s);
    match saved {
        Ok(()) => {
            json(sock, "200 OK", "{\"ok\":true}").await?;
            if field("reboot").as_deref() == Some("1") {
                reboot_soon(sock).await
            } else {
                Ok(())
            }
        }
        Err(e) => json(sock, "200 OK", &format!("{{\"ok\":false,\"error\":{}}}", json_str(e))).await,
    }
}
