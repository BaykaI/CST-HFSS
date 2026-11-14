//! wbmp — wireless Black-Magic-style SWD probe on ESP32-S3.
//!
//! Web UI on http://wbmp.local/ (flash from a phone), GDB server on TCP :2345,
//! discovery on UDP :2346 ("wbmp?" -> "wbmp <ip> 2345").
//! No known Wi-Fi network in reach -> access point `wbmp-setup` (password
//! `wbmp-setup`), page at http://192.168.4.1/ to add one.
//! Wiring (straight 4-wire cable to a Blue Pill SWD header, DevKitC-1 right
//! header bottom): G = GND, GPIO19 = SWCLK, GPIO20 = SWDIO, GPIO21 = target 3V3
//! sense (input only). Optional: GPIO6 = NRST, GPIO16 = SWO (from target TRACESWO).

#![no_std]
#![no_main]
#![deny(
    clippy::mem_forget,
    reason = "mem::forget is generally not safe to do with esp_hal types, especially those \
    holding buffers for the duration of a data transfer."
)]

use alloc::string::String;
use alloc::vec::Vec;
use core::sync::atomic::Ordering;

use embassy_executor::Spawner;
use embassy_futures::select::{Either, select};
use embassy_net::tcp::TcpSocket;
use embassy_net::udp::{PacketMetadata, UdpSocket};
use embassy_net::{Ipv4Address, Ipv4Cidr, Runner, Stack, StackResources, StaticConfigV4};
use embassy_time::{Duration, Timer};
use esp_backtrace as _;
use esp_hal::clock::CpuClock;
use esp_hal::gpio::Flex;
use esp_hal::rmt::{Rmt, TxChannelConfig, TxChannelCreator};
use esp_hal::gpio::{Input, InputConfig, Pull};
use esp_hal::rng::Rng;
use esp_hal::uart::Uart;
use esp_hal::Async;
use esp_hal::time::Rate;
use esp_hal::timer::timg::TimerGroup;
use esp_radio::wifi::ap::AccessPointConfig;
use esp_radio::wifi::sta::StationConfig;
use esp_radio::wifi::{AuthenticationMethodConfig, Config, Interface, WifiController};
use log::{info, warn};
use static_cell::{ConstStaticCell, StaticCell};
use wbmp::config::{Net, Settings};
use wbmp::gdb::{self, Target};
use wbmp::http::{self, Ctx};
use wbmp::netsvc::{self, AP_ON};
use wbmp::led::Led;
use wbmp::status;
use wbmp::swd::Swd;
use wbmp::{store, term};

extern crate alloc;

esp_bootloader_esp_idf::esp_app_desc!();

const BUILD_SSID: &str = env!("WIFI_SSID", "set WIFI_SSID (and WIFI_PASS) before building, see build.ps1");
const BUILD_PASS: Option<&str> = option_env!("WIFI_PASS");
const GDB_PORT: u16 = 2345;
const DISCOVERY_PORT: u16 = 2346;
const HTTP_STA_WORKERS: usize = 3;
const HTTP_AP_WORKERS: usize = 2;

#[esp_rtos::main]
async fn main(spawner: Spawner) -> ! {
    wbmp::stackmon::paint();
    esp_println::logger::init_logger_from_env();
    let config = esp_hal::Config::default().with_cpu_clock(CpuClock::_160MHz);
    let peripherals = esp_hal::init(config);
    let mut rtc = esp_hal::rtc_cntl::Rtc::new(peripherals.RTC_TIMER);

    // The radio's power-up inrush sags weak USB supplies just below the
    // bootloader's brown-out threshold and reboots the chip in a loop.
    // The dip is brief and the probe never writes its own flash at runtime,
    // so turn the brown-out *reset* off (keep the detector for diagnostics).
    esp_hal::peripherals::LPWR::regs().brown_out().modify(|_, w| {
        w.brown_out_rst_ena().clear_bit();
        w.brown_out_ana_rst_en().clear_bit();
        w.brown_out_pd_rf_ena().clear_bit()
    });

    esp_alloc::heap_allocator!(#[esp_hal::ram(reclaimed)] size: 73744);
    esp_alloc::heap_allocator!(size: 64 * 1024);

    let mut flash = esp_storage::FlashStorage::new(peripherals.FLASH).multicore_auto_park();
    let ota_trial = http::ota_boot_check(&mut flash);
    if ota_trial {
        // A crash or hang before confirm_boot() resets the chip; the next boot rolls back.
        rtc.rwdt.set_timeout(esp_hal::rtc_cntl::RwdtStage::Stage0, esp_hal::time::Duration::from_secs(120));
        rtc.rwdt.enable();
    }
    let settings = Settings::load(&mut flash, Settings::defaults(BUILD_SSID, BUILD_PASS.unwrap_or("")));

    let timg0 = TimerGroup::new(peripherals.TIMG0);
    esp_rtos::start(timg0.timer0, peripherals.FROM_CPU_INTR0);

    // GPIO19/20 are the native USB D-/D+: detach them from the USB-Serial-JTAG
    // PHY (and drop its D+ pull-up) so they behave as plain GPIOs.
    esp_hal::peripherals::USB_DEVICE::regs().conf0().modify(|_, w| {
        w.usb_pad_enable().clear_bit();
        w.pad_pull_override().set_bit();
        w.dp_pullup().clear_bit();
        w.dp_pulldown().clear_bit();
        w.dm_pullup().clear_bit();
        w.dm_pulldown().clear_bit()
    });

    let swd = Swd::new(
        Flex::new(peripherals.GPIO19),
        Flex::new(peripherals.GPIO20),
        Flex::new(peripherals.GPIO6),
        Flex::new(peripherals.GPIO21),
    );
    info!("wbmp: GND=G SWCLK=GPIO19 SWDIO=GPIO20 VTref=GPIO21 NRST=GPIO6 (target power: {})",
        if swd.target_powered() { "OK" } else { "absent" });
    let rmt = Rmt::new(peripherals.RMT, Rate::from_mhz(80)).expect("RMT");
    let led_cfg = TxChannelConfig::default().with_clk_divider(1).with_idle_output(true);
    let led = Led::new(
        rmt.channel0.configure_tx(&led_cfg).expect("RMT ch0").with_pin(peripherals.GPIO38),
        rmt.channel1.configure_tx(&led_cfg).expect("RMT ch1").with_pin(peripherals.GPIO48),
    );

    let mut target = Target::new(swd);
    target.apply_swd_settings(settings.swd_delay, settings.swd_drive, settings.swd_swap);
    let boot_btn = Input::new(peripherals.GPIO0, InputConfig::default().with_pull(Pull::Up));
    // Target BOOT0 on GPIO7, released (Hi-Z) until the network COM port asks for it.
    {
        let mut boot0 = Flex::new(peripherals.GPIO7);
        boot0.apply_input_config(&InputConfig::default());
        boot0.apply_output_config(&esp_hal::gpio::OutputConfig::default());
        boot0.set_input_enable(true);
        boot0.set_low();
        boot0.set_output_enable(false);
        term::BOOT0.lock(|b| *b.borrow_mut() = Some(boot0));
    }
    term::COM_CTL.store(settings.com_ctl, Ordering::Relaxed);

    let mut led = led;
    let mut settings = settings;
    if settings.serial_mode {
        if ota_trial {
            // No network to prove itself with: getting this far is the test.
            http::confirm_boot(&mut flash);
            rtc.rwdt.disable();
        }
        // Never returns: the radio stays off for the whole session.
        serial_loop(&mut target, &mut flash, &mut led, &boot_btn, &mut settings).await;
    }

    // Let the supply settle before the radio's inrush current.
    Timer::after(Duration::from_millis(500)).await;
    let mut controller = WifiController::new(peripherals.WIFI, Default::default())
        .expect("Wi-Fi controller init failed");
    // 11 dBm: plenty for a home router and gentler on weak USB supplies
    // (radio current peaks were tripping the brown-out detector at 15 dBm).
    if let Err(e) = controller.set_max_tx_power(44) {
        warn!("set_max_tx_power: {:?}", e);
    }

    let rng = Rng::new();
    let seed = (rng.random() as u64) << 32 | rng.random() as u64;
    // Big buffers live in ConstStaticCell: `StaticCell::init(value)` builds the
    // value in main's stack frame first, and those temporaries made the frame
    // ~17 KB of the 24 KB core-0 stack (OTA confirm then overflowed it).
    static STA_RES: ConstStaticCell<StackResources<10>> = ConstStaticCell::new(StackResources::new());
    let (stack, sta_runner) = embassy_net::new(
        Interface::station(),
        embassy_net::Config::dhcpv4(Default::default()),
        STA_RES.take(),
        seed,
    );
    static AP_RES: ConstStaticCell<StackResources<6>> = ConstStaticCell::new(StackResources::new());
    let (ap_stack, ap_runner) = embassy_net::new(
        Interface::access_point(),
        embassy_net::Config::ipv4_static(StaticConfigV4 {
            address: Ipv4Cidr::new(Ipv4Address::from(netsvc::AP_IP), 24),
            gateway: None,
            dns_servers: Default::default(),
        }),
        AP_RES.take(),
        seed ^ 0x5A5A_5A5A,
    );

    let (nets, name, baud) = (settings.nets.clone(), settings.name.clone(), settings.uart_baud);
    let (ilimit_ma, shunt_mohm) = (settings.ilimit_ma, settings.shunt_mohm);
    term::LINE.lock(|c| c.set(term::Line { baud, ..c.get() }));
    // Target console: ESP GPIO17 (TX) -> target RX (PA10), ESP GPIO18 (RX) <- target TX (PA9).
    let uart = Uart::new(peripherals.UART1, esp_hal::uart::Config::default().with_baudrate(baud))
        .expect("UART1")
        .with_tx(peripherals.GPIO17)
        .with_rx(peripherals.GPIO18)
        .into_async();
    // SWO trace input: target TRACESWO (PB3 on STM32) -> ESP GPIO16, UART2 RX only.
    let swo_uart = Uart::new(peripherals.UART2, esp_hal::uart::Config::default().with_baudrate(2_000_000))
        .expect("UART2")
        .with_rx(peripherals.GPIO16)
        .into_async();
    static CTX: StaticCell<Ctx> = StaticCell::new();
    let ctx: &'static Ctx = CTX.init(Ctx {
        target: http::SharedTarget::new(target),
        flash: http::SharedFlash::new(flash),
        settings: embassy_sync::mutex::Mutex::new(settings),
    });

    spawner.spawn(wifi_task(controller, nets).unwrap());
    spawner.spawn(led_task(led, ctx, stack).unwrap());
    spawner.spawn(uart_task(uart).unwrap());
    spawner.spawn(uart_tcp_task(stack).unwrap());
    spawner.spawn(rfc2217_task(stack, ctx).unwrap());
    spawner.spawn(swo_task(swo_uart).unwrap());
    spawner.spawn(rtt_task(ctx).unwrap());
    spawner.spawn(saver_task(ctx).unwrap());
    // Optional target power hardware: load switch on GPIO15, INA219 on I2C (SDA 4, SCL 5).
    wbmp::power::LIMIT_MA.store(ilimit_ma, Ordering::Relaxed);
    wbmp::power::SHUNT_MOHM.store(shunt_mohm, Ordering::Relaxed);
    let tpwr = esp_hal::gpio::Output::new(peripherals.GPIO15, esp_hal::gpio::Level::High, esp_hal::gpio::OutputConfig::default());
    let i2c = esp_hal::i2c::master::I2c::new(
        peripherals.I2C0,
        esp_hal::i2c::master::Config::default().with_frequency(Rate::from_khz(100)),
    )
    .expect("I2C0")
    .with_sda(peripherals.GPIO4)
    .with_scl(peripherals.GPIO5)
    .into_async();
    spawner.spawn(power_task(i2c, tpwr).unwrap());
    if ota_trial {
        spawner.spawn(ota_confirm_task(ctx, stack, rtc.rwdt).unwrap());
    }
    spawner.spawn(button_task(ctx, boot_btn).unwrap());
    spawner.spawn(net_task(sta_runner).unwrap());
    spawner.spawn(net_task(ap_runner).unwrap());
    spawner.spawn(discovery_task(stack).unwrap());
    spawner.spawn(mdns_task(stack, name).unwrap());
    spawner.spawn(dhcp_task(ap_stack).unwrap());
    spawner.spawn(dns_task(ap_stack).unwrap());
    for _ in 0..HTTP_STA_WORKERS {
        spawner.spawn(http_task(stack, ctx).unwrap());
    }
    for _ in 0..HTTP_AP_WORKERS {
        spawner.spawn(http_task(ap_stack, ctx).unwrap());
    }

    stack.wait_config_up().await;
    if let Some(cfg) = stack.config_v4() {
        let ip = cfg.address.address();
        info!("wbmp: IP {ip} - web: http://{ip}/ - gdb: target extended-remote {ip}:{GDB_PORT}");
    }

    static RX: ConstStaticCell<[u8; gdb::PACKET_SIZE + 512]> = ConstStaticCell::new([0; gdb::PACKET_SIZE + 512]);
    static TX: ConstStaticCell<[u8; 4096]> = ConstStaticCell::new([0; 4096]);
    let rx = RX.take();
    let tx = TX.take();

    loop {
        let mut sock = TcpSocket::new(stack, rx, tx);
        sock.set_timeout(None);
        sock.set_keep_alive(Some(Duration::from_secs(10)));
        sock.set_nagle_enabled(false);
        if let Err(e) = sock.accept(GDB_PORT).await {
            warn!("accept error: {:?}", e);
            Timer::after(Duration::from_millis(200)).await;
            continue;
        }
        info!("gdb client connected from {:?}", sock.remote_endpoint());
        {
            // The web UI answers "busy" while a GDB session holds the target.
            let mut t = ctx.target.lock().await;
            let _busy = status::Busy::new();
            gdb::serve(&mut sock, &mut t).await;
        }
        sock.close();
        let _ = embedded_io_async::Write::flush(&mut sock).await;
        sock.abort();
    }
}

#[embassy_executor::task(pool_size = HTTP_STA_WORKERS + HTTP_AP_WORKERS)]
async fn http_task(stack: Stack<'static>, ctx: &'static Ctx) {
    http::serve(stack, ctx).await
}

fn sta_config(net: Option<&Net>) -> StationConfig {
    let Some(net) = net else { return StationConfig::default() };
    let auth = if net.pass.is_empty() {
        AuthenticationMethodConfig::Open
    } else {
        match net.pass.as_str().try_into() {
            Ok(p) => AuthenticationMethodConfig::Wpa2Personal(p),
            Err(_) => AuthenticationMethodConfig::Open,
        }
    };
    let cfg = StationConfig::default().with_authentication(auth);
    match net.ssid.as_str().try_into() {
        Ok(s) => cfg.with_ssid(s),
        Err(_) => cfg,
    }
}

/// Try the saved networks in turn; after two full rounds without success
/// (or with none saved) bring up the setup access point and keep trying the
/// station side in the background.
#[embassy_executor::task]
async fn wifi_task(mut controller: WifiController<'static>, nets: Vec<Net>) {
    let ap_cfg = AccessPointConfig::default()
        .with_ssid(netsvc::AP_SSID.try_into().unwrap())
        .with_authentication(AuthenticationMethodConfig::Wpa2Personal(netsvc::AP_PASS.try_into().unwrap()));
    let mut failed_rounds = 0u32;
    let mut ap = false;
    loop {
        if controller.is_connected() {
            let _ = controller.wait_for_disconnect_async().await;
            warn!("Wi-Fi disconnected");
            failed_rounds = 0;
            Timer::after(Duration::from_secs(2)).await;
        }
        if nets.is_empty() || failed_rounds >= 2 {
            if !ap {
                ap = true;
                AP_ON.store(true, Ordering::Relaxed);
                let cfg = if nets.is_empty() {
                    Config::AccessPoint(ap_cfg.clone())
                } else {
                    Config::AccessPointStation(sta_config(nets.first()), ap_cfg.clone())
                };
                match controller.set_config(&cfg) {
                    Ok(()) => info!("setup AP '{}' up at http://192.168.4.1/", netsvc::AP_SSID),
                    Err(e) => warn!("setup AP failed: {:?}", e),
                }
            }
            if nets.is_empty() {
                Timer::after(Duration::from_secs(3600)).await;
                continue;
            }
        }
        for net in &nets {
            let sta = sta_config(Some(net));
            let cfg = if ap { Config::AccessPointStation(sta, ap_cfg.clone()) } else { Config::Station(sta) };
            if let Err(e) = controller.set_config(&cfg) {
                warn!("Wi-Fi config '{}': {:?}", net.ssid, e);
                continue;
            }
            info!("connecting to '{}'...", net.ssid);
            match select(controller.connect_async(), Timer::after(Duration::from_secs(15))).await {
                Either::First(Ok(_)) => {
                    info!("Wi-Fi connected to '{}'", net.ssid);
                    break;
                }
                Either::First(Err(e)) => warn!("'{}': {:?}", net.ssid, e),
                Either::Second(()) => {
                    warn!("'{}': timeout", net.ssid);
                    let _ = controller.disconnect_async().await;
                }
            }
        }
        if !controller.is_connected() {
            failed_rounds += 1;
            Timer::after(Duration::from_secs(3)).await;
        }
    }
}

/// RGB status: blue blink = setup AP, blue = looking for Wi-Fi, yellow = busy,
/// red = last operation failed, green = ready, magenta = ready but no target power.
#[embassy_executor::task]
async fn led_task(mut led: Led, ctx: &'static Ctx, stack: Stack<'static>) {
    let mut tick = 0u32;
    let mut powered = false;
    loop {
        tick = tick.wrapping_add(1);
        status::STA_UP.store(stack.config_v4().is_some(), Ordering::Relaxed);
        if tick % 10 == 0 {
            if let Ok(t) = ctx.target.try_lock() {
                powered = t.swd.target_powered();
            }
        }
        let on = tick % 10 < 5;
        let (r, g, b) = if status::is_busy() {
            (24, 16, 0)
        } else if status::recent_error(5) {
            (32, 0, 0)
        } else if !status::STA_UP.load(Ordering::Relaxed) {
            if AP_ON.load(Ordering::Relaxed) && !on { (0, 0, 0) } else { (0, 0, 24) }
        } else if powered {
            (0, 16, 0)
        } else {
            (12, 0, 16)
        };
        led.set(r, g, b);
        Timer::after(Duration::from_millis(100)).await;
    }
}

/// UART bridge: target TX -> term::UART ring; term::UART_TX pipe -> target RX.
///
/// The UART is kept whole (not split): in esp-hal 1.2 only `Uart::apply_config`
/// changes the baud rate, the RX/TX halves only touch their FIFO settings.
#[embassy_executor::task]
async fn uart_task(mut uart: Uart<'static, Async>) {
    use embassy_futures::select::{Either4, select4};
    let mut rbuf = [0u8; 256];
    let mut tbuf = [0u8; 256];
    loop {
        let ev = select4(
            uart.read_async(&mut rbuf),
            term::UART_TX.read(&mut tbuf),
            term::UART_BAUD.wait(),
            term::UART_LINE.wait(),
        )
        .await;
        let want = match ev {
            Either4::First(Ok(n)) => {
                term::UART.push(&rbuf[..n]);
                None
            }
            Either4::First(Err(e)) => {
                warn!("uart rx: {:?}", e);
                Timer::after(Duration::from_millis(10)).await;
                None
            }
            Either4::Second(n) => {
                let _ = uart.write_async(&tbuf[..n]).await;
                None
            }
            Either4::Third(b) => Some(term::Line { baud: b, ..term::line() }),
            Either4::Fourth(l) => Some(l),
        };
        if let Some(l) = want {
            match uart_config(l) {
                Some(cfg) => match uart.apply_config(&cfg) {
                    Ok(()) => {
                        term::LINE.lock(|c| c.set(l));
                        info!("uart: {:?}", l);
                    }
                    Err(e) => warn!("uart: {:?} rejected: {:?}", l, e),
                },
                None => warn!("uart: unsupported line settings {:?}", l),
            }
        }
    }
}

fn uart_config(l: term::Line) -> Option<esp_hal::uart::Config> {
    use esp_hal::uart::{DataBits, Parity, StopBits};
    let bits = match l.data_bits {
        5 => DataBits::_5,
        6 => DataBits::_6,
        7 => DataBits::_7,
        8 => DataBits::_8,
        _ => return None,
    };
    let parity = match l.parity {
        1 => Parity::None,
        2 => Parity::Odd,
        3 => Parity::Even,
        _ => return None,
    };
    let stop = match l.stop {
        1 => StopBits::_1,
        2 => StopBits::_2,
        3 => StopBits::_1p5,
        _ => return None,
    };
    Some(
        esp_hal::uart::Config::default()
            .with_baudrate(l.baud)
            .with_data_bits(bits)
            .with_parity(parity)
            .with_stop_bits(stop),
    )
}

/// SWO listener: ITM byte stream from GPIO16 -> decoded text in term::SWO.
#[embassy_executor::task]
async fn swo_task(mut rx: Uart<'static, Async>) {
    use embassy_futures::select::{Either, select};
    let mut dec = wbmp::swo::ItmDecoder::default();
    let mut rbuf = [0u8; 512];
    let mut text = Vec::new();
    let mut baud = 0u32;
    loop {
        let b = if baud == 0 {
            // Idle until someone turns SWO on.
            Some(term::SWO_BAUD.wait().await)
        } else {
            let ev = select(rx.read_async(&mut rbuf), term::SWO_BAUD.wait()).await;
            match ev {
                Either::First(Ok(n)) => {
                    wbmp::swo::RX_BYTES.fetch_add(n as u32, core::sync::atomic::Ordering::Relaxed);
                    text.clear();
                    dec.feed(&rbuf[..n], &mut text);
                    term::SWO.push(&text);
                    None
                }
                Either::First(Err(e)) => {
                    wbmp::swo::RX_ERRORS.fetch_add(1, core::sync::atomic::Ordering::Relaxed);
                    warn!("swo rx: {:?}", e);
                    Timer::after(Duration::from_millis(10)).await;
                    None
                }
                Either::Second(b) => Some(b),
            }
        };
        if let Some(b) = b {
            baud = b;
            if b != 0 {
                dec = Default::default();
                match rx.apply_config(&esp_hal::uart::Config::default().with_baudrate(b)) {
                    Ok(()) => term::SWO.push(alloc::format!("\r\n[wbmp: SWO listening at {} baud]\r\n", b).as_bytes()),
                    Err(e) => term::SWO.push(alloc::format!("\r\n[wbmp: SWO baud {} rejected: {:?}]\r\n", b, e).as_bytes()),
                }
            } else {
                term::SWO.push(b"\r\n[wbmp: SWO off]\r\n");
            }
        }
    }
}

/// Raw TCP bridge to the target UART on :2347 (e.g. `nc wbmp.local 2347`, PuTTY raw).
#[embassy_executor::task]
async fn uart_tcp_task(stack: Stack<'static>) {
    use embassy_futures::select::{Either, select};
    use embedded_io_async::Write as _;
    let mut rx = [0u8; 1024];
    let mut tx = [0u8; 2048];
    loop {
        let mut sock = TcpSocket::new(stack, &mut rx, &mut tx);
        sock.set_keep_alive(Some(Duration::from_secs(10)));
        if sock.accept(2347).await.is_err() {
            Timer::after(Duration::from_millis(200)).await;
            continue;
        }
        info!("uart bridge client connected");
        let mut seq = term::UART.head();
        let mut buf = [0u8; 256];
        'conn: loop {
            let mut out = Vec::new();
            seq = term::UART.since(seq, &mut out, 1024);
            if !out.is_empty() && sock.write_all(&out).await.is_err() {
                break 'conn;
            }
            // `new_data` wakes one waiter only; the timer keeps several bridges going.
            let wake = select(term::UART.new_data.wait(), Timer::after(Duration::from_millis(20)));
            match select(sock.read(&mut buf), wake).await {
                Either::First(Ok(0)) | Either::First(Err(_)) => break 'conn,
                Either::First(Ok(n)) => term::UART_TX.write_all(&buf[..n]).await,
                Either::Second(_) => {}
            }
        }
        sock.close();
        let _ = sock.flush().await;
        sock.abort();
    }
}

/// RFC 2217 network COM port on :2217 (target UART, line settings from the PC).
#[embassy_executor::task]
async fn rfc2217_task(stack: Stack<'static>, ctx: &'static Ctx) {
    use embassy_futures::select::{Either, select};
    use embedded_io_async::Write as _;
    use wbmp::rfc2217::Telnet;
    let mut rx = [0u8; 1024];
    let mut tx = [0u8; 2048];
    loop {
        let mut sock = TcpSocket::new(stack, &mut rx, &mut tx);
        sock.set_keep_alive(Some(Duration::from_secs(10)));
        sock.set_nagle_enabled(false);
        if sock.accept(2217).await.is_err() {
            Timer::after(Duration::from_millis(200)).await;
            continue;
        }
        info!("rfc2217 client connected from {:?}", sock.remote_endpoint());
        let mut tn = Telnet::new(term::line());
        let mut prev_dtr = false;
        let mut seq = term::UART.head();
        let mut buf = [0u8; 256];
        let mut reply = Vec::new();
        let mut data = Vec::new();
        let mut out = Vec::new();
        if sock.write_all(&tn.greeting()).await.is_err() {
            sock.abort();
            continue;
        }
        'conn: loop {
            let mut fresh = Vec::new();
            seq = term::UART.since(seq, &mut fresh, 1024);
            if !fresh.is_empty() {
                out.clear();
                Telnet::escape(&fresh, &mut out);
                if sock.write_all(&out).await.is_err() {
                    break 'conn;
                }
            }
            let wake = select(term::UART.new_data.wait(), Timer::after(Duration::from_millis(20)));
            match select(sock.read(&mut buf), wake).await {
                Either::First(Ok(0)) | Either::First(Err(_)) => break 'conn,
                Either::First(Ok(n)) => {
                    data.clear();
                    reply.clear();
                    tn.feed(&buf[..n], &mut data, &mut reply);
                    if tn.line_changed {
                        tn.line_changed = false;
                        term::UART_LINE.signal(tn.line);
                    }
                    if tn.purge {
                        tn.purge = false;
                        seq = term::UART.head();
                    }
                    if tn.ctl_changed {
                        tn.ctl_changed = false;
                        com_control(ctx, tn.dtr, tn.rts, &mut prev_dtr).await;
                    }
                    if !data.is_empty() {
                        term::UART_TX.write_all(&data).await;
                    }
                    if !reply.is_empty() && sock.write_all(&reply).await.is_err() {
                        break 'conn;
                    }
                }
                Either::Second(_) => {}
            }
        }
        info!("rfc2217 client disconnected");
        // Never leave the target held in reset or in its bootloader.
        if term::COM_CTL.load(Ordering::Relaxed) != term::COM_CTL_OFF {
            set_nrst(ctx, false).await;
            term::set_boot0(false);
        }
        sock.close();
        let _ = sock.flush().await;
        sock.abort();
    }
}

/// Target power switch and INA219 monitor (both optional hardware).
#[embassy_executor::task]
async fn power_task(mut i2c: esp_hal::i2c::master::I2c<'static, Async>, mut sw: esp_hal::gpio::Output<'static>) {
    use wbmp::power as pw;
    let mut ina_ok = false;
    let mut retry = 0u32;
    loop {
        let want = pw::WANT_ON.load(Ordering::Relaxed);
        if want != pw::ON.load(Ordering::Relaxed) {
            if want {
                sw.set_high();
                pw::TRIPPED.store(false, Ordering::Relaxed);
                pw::PEAK_UA.store(0, Ordering::Relaxed);
            } else {
                sw.set_low();
            }
            pw::ON.store(want, Ordering::Relaxed);
            info!("target power {}", if want { "on" } else { "off" });
        }
        if !ina_ok {
            if retry == 0 {
                let c = pw::INA219_CONFIG.to_be_bytes();
                ina_ok = i2c.write_async(pw::INA219_ADDR, &[pw::REG_CONFIG, c[0], c[1]]).await.is_ok();
                pw::INA.store(ina_ok, Ordering::Relaxed);
                if ina_ok {
                    info!("INA219 found at 0x{:02x}", pw::INA219_ADDR);
                }
                retry = 100; // look again in ~5 s
            } else {
                retry -= 1;
            }
        } else {
            let mut s = [0u8; 2];
            let mut b = [0u8; 2];
            let rs = i2c.write_read_async(pw::INA219_ADDR, &[pw::REG_SHUNT], &mut s).await;
            let rb = i2c.write_read_async(pw::INA219_ADDR, &[pw::REG_BUS], &mut b).await;
            if rs.is_ok() && rb.is_ok() {
                let (mv, ua) = pw::convert(u16::from_be_bytes(s), u16::from_be_bytes(b));
                pw::BUS_MV.store(mv, Ordering::Relaxed);
                pw::CUR_UA.store(ua, Ordering::Relaxed);
                pw::PEAK_UA.fetch_max(ua, Ordering::Relaxed);
                let lim = pw::LIMIT_MA.load(Ordering::Relaxed) as i32;
                if lim > 0 && ua > lim * 1000 && pw::ON.load(Ordering::Relaxed) {
                    sw.set_low();
                    pw::ON.store(false, Ordering::Relaxed);
                    pw::WANT_ON.store(false, Ordering::Relaxed);
                    pw::TRIPPED.store(true, Ordering::Relaxed);
                    warn!("target over-current: {} uA > {} mA, power cut", ua, lim);
                }
            } else {
                ina_ok = false;
                pw::INA.store(false, Ordering::Relaxed);
                warn!("INA219 stopped answering");
            }
        }
        Timer::after(Duration::from_millis(50)).await;
    }
}

/// Apply the COM port's DTR/RTS to the target per the configured mode.
async fn com_control(ctx: &'static Ctx, dtr: bool, rts: bool, prev_dtr: &mut bool) {
    match term::COM_CTL.load(Ordering::Relaxed) {
        term::COM_CTL_STM32 => {
            // BOOT0 first, so a reset release samples it.
            term::set_boot0(dtr);
            set_nrst(ctx, rts).await;
            info!("com: DTR={} -> BOOT0, RTS={} -> NRST", dtr, rts);
        }
        term::COM_CTL_ARDUINO => {
            if dtr && !*prev_dtr {
                set_nrst(ctx, true).await;
                Timer::after(Duration::from_millis(50)).await;
                set_nrst(ctx, false).await;
                info!("com: DTR asserted -> reset pulse");
            }
        }
        _ => {}
    }
    *prev_dtr = dtr;
}

/// Drive NRST (needs the target lock: waits up to 1 s for a web / GDB user).
async fn set_nrst(ctx: &'static Ctx, asserted: bool) {
    match embassy_time::with_timeout(Duration::from_secs(1), ctx.target.lock()).await {
        Ok(mut t) => t.swd.set_nrst(asserted),
        Err(_) => warn!("com: target busy, NRST unchanged"),
    }
}

/// Poll SEGGER RTT while the web page has it enabled.
#[embassy_executor::task]
async fn rtt_task(ctx: &'static Ctx) {
    let mut st = term::RttState::default();
    let mut last_err: Option<&'static str> = None;
    loop {
        if !term::rtt_enabled() {
            st.reset();
            last_err = None;
            Timer::after(Duration::from_millis(200)).await;
            continue;
        }
        let r = match ctx.target.try_lock() {
            Ok(mut t) => term::rtt_poll(&mut t, &mut st),
            Err(_) => Ok(()),
        };
        match r {
            Ok(()) => {
                last_err = None;
                Timer::after(Duration::from_millis(40)).await;
            }
            Err(e) => {
                let msg = match e {
                    wbmp::swd::SwdError::Target(m) => m,
                    _ => "SWD error",
                };
                if last_err != Some(msg) {
                    term::RTT.push(alloc::format!("\r\n[wbmp: {}]\r\n", msg).as_bytes());
                    last_err = Some(msg);
                }
                st.reset();
                Timer::after(Duration::from_millis(1000)).await;
            }
        }
    }
}

/// End an OTA trial: the new image is kept once it has an IP address and has
/// kept running for a while; until then the RTC watchdog stays armed.
#[embassy_executor::task]
async fn ota_confirm_task(ctx: &'static Ctx, stack: Stack<'static>, mut rwdt: esp_hal::rtc_cntl::Rwdt) {
    stack.wait_config_up().await;
    Timer::after(Duration::from_secs(20)).await;
    {
        let mut f = ctx.flash.lock().await;
        http::confirm_boot(&mut f);
    }
    rwdt.disable();
}

/// Copy each successfully web-flashed image into the ESP (for the BOOT button).
#[embassy_executor::task]
async fn saver_task(ctx: &'static Ctx) {
    loop {
        let (addr, len) = store::SAVE_REQ.wait().await;
        Timer::after(Duration::from_millis(300)).await; // let the page's reset go first
        let mut t = ctx.target.lock().await;
        let mut f = ctx.flash.lock().await;
        match store::save_from_target(&mut t, &mut f, addr, len) {
            Ok(st) => info!("store: kept {} bytes @0x{:08x} for the BOOT button", st.len, st.addr),
            Err(e) => warn!("store: {}", e),
        }
    }
}

/// Serial (production) mode, entered at power-up when enabled in the settings.
///
/// LED: yellow = working, green = flashed and verified, cyan = the board
/// already had this image, red = failed, red blinking = no image stored.
/// BOOT short press = run again; BOOT held 3 s = leave serial mode (reboots
/// into the normal Wi-Fi mode). BOOT cannot be used at power-up itself: GPIO0
/// low at reset selects the ESP32 ROM download mode.
async fn serial_loop(
    t: &mut Target<'static>,
    flash: &mut esp_storage::FlashStorage<'static>,
    led: &mut Led,
    btn: &Input<'static>,
    settings: &mut wbmp::config::Settings,
) -> ! {
    use wbmp::serial::{Outcome, run_once};
    info!("serial mode: flashing the stored image (BOOT 3 s = leave serial mode)");
    loop {
        led.set(24, 16, 0);
        // The target powers up together with the probe: give SWD a moment.
        let mut outcome = run_once(t, flash);
        for _ in 0..15 {
            if !matches!(outcome, Outcome::NoTarget(_)) {
                break;
            }
            Timer::after(Duration::from_millis(100)).await;
            outcome = run_once(t, flash);
        }
        match &outcome {
            Outcome::Flashed => info!("serial: flashed and verified"),
            Outcome::UpToDate => info!("serial: board already has this image"),
            o => warn!("serial: {:?}", o),
        }
        // Show the result until BOOT is pressed.
        let mut tick = 0u32;
        loop {
            tick = tick.wrapping_add(1);
            let on = tick % 10 < 5;
            let (r, g, b) = match outcome {
                Outcome::Flashed => (0, 24, 0),
                Outcome::UpToDate => (0, 16, 16),
                Outcome::NoImage => if on { (32, 0, 0) } else { (0, 0, 0) },
                _ => (32, 0, 0),
            };
            led.set(r, g, b);
            Timer::after(Duration::from_millis(100)).await;
            if btn.is_low() {
                break;
            }
        }
        // Measure the press: short = again, 3 s = leave serial mode.
        let mut held = 0u32;
        while btn.is_low() {
            Timer::after(Duration::from_millis(20)).await;
            held += 20;
            if held >= 3000 {
                led.set(0, 0, 32);
                settings.serial_mode = false;
                match settings.save(flash) {
                    Ok(()) => info!("serial mode off, rebooting into normal mode"),
                    Err(e) => warn!("serial mode off: {}", e),
                }
                while btn.is_low() {
                    Timer::after(Duration::from_millis(20)).await;
                }
                Timer::after(Duration::from_millis(300)).await;
                esp_hal::system::software_reset();
            }
        }
        if held < 50 {
            continue; // bounce: keep showing the same result
        }
    }
}

/// BOOT button: re-flash the stored image (LED yellow while working, green/red after).
#[embassy_executor::task]
async fn button_task(ctx: &'static Ctx, btn: Input<'static>) {
    loop {
        Timer::after(Duration::from_millis(30)).await;
        if btn.is_high() {
            continue;
        }
        Timer::after(Duration::from_millis(50)).await;
        if btn.is_high() {
            continue; // bounce
        }
        while btn.is_low() {
            Timer::after(Duration::from_millis(20)).await;
        }
        info!("BOOT pressed: re-flashing the stored image");
        let _busy = status::Busy::new();
        let mut t = ctx.target.lock().await;
        let mut f = ctx.flash.lock().await;
        match store::flash_to_target(&mut t, &mut f) {
            Ok(st) => info!("BOOT re-flash OK: {} bytes @0x{:08x}", st.len, st.addr),
            Err(e) => {
                warn!("BOOT re-flash failed: {:?}", e);
                status::fail();
            }
        }
    }
}

#[embassy_executor::task(pool_size = 2)]
async fn net_task(mut runner: Runner<'static, Interface>) {
    runner.run().await
}

#[embassy_executor::task]
async fn mdns_task(stack: Stack<'static>, name: String) {
    netsvc::mdns_responder(stack, name).await
}

#[embassy_executor::task]
async fn dhcp_task(stack: Stack<'static>) {
    netsvc::dhcp_server(stack).await
}

#[embassy_executor::task]
async fn dns_task(stack: Stack<'static>) {
    netsvc::captive_dns(stack).await
}

#[embassy_executor::task]
async fn discovery_task(stack: Stack<'static>) {
    let mut rx_meta = [PacketMetadata::EMPTY; 4];
    let mut tx_meta = [PacketMetadata::EMPTY; 4];
    let mut rx = [0u8; 256];
    let mut tx = [0u8; 256];
    let mut sock = UdpSocket::new(stack, &mut rx_meta, &mut rx, &mut tx_meta, &mut tx);
    sock.bind(DISCOVERY_PORT).unwrap();
    let mut buf = [0u8; 64];
    loop {
        let Ok((n, meta)) = sock.recv_from(&mut buf).await else { continue };
        if buf[..n].starts_with(b"wbmp?") {
            if let Some(cfg) = stack.config_v4() {
                let reply = alloc::format!("wbmp {} {}", cfg.address.address(), GDB_PORT);
                let _ = sock.send_to(reply.as_bytes(), meta.endpoint).await;
            }
        }
    }
}
