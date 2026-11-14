//! Small network services:
//! * DHCP server and catch-all DNS for the setup access point (192.168.4.1),
//!   so a phone joining `wbmp-setup` gets an address and its captive-portal
//!   check lands on the probe's page;
//! * mDNS responder so the probe answers as `<name>.local` on the home network.

use alloc::string::String;
use alloc::vec::Vec;
use core::sync::atomic::AtomicBool;

use embassy_net::udp::{PacketMetadata, UdpMetadata, UdpSocket};
use embassy_net::{IpEndpoint, Ipv4Address, Stack};
use log::{info, warn};

/// True while the setup access point is up.
pub static AP_ON: AtomicBool = AtomicBool::new(false);

pub const AP_IP: [u8; 4] = [192, 168, 4, 1];
pub const AP_SSID: &str = "wbmp-setup";
pub const AP_PASS: &str = "wbmp-setup";

// ---------------------------------------------------------------- DHCP server

const DHCP_FIRST: u8 = 10;
const DHCP_LAST: u8 = 40;

fn dhcp_option(opts: &[u8], code: u8) -> Option<&[u8]> {
    let mut i = 0;
    while i < opts.len() {
        match opts[i] {
            0 => i += 1,
            255 => return None,
            c => {
                let len = *opts.get(i + 1)? as usize;
                let val = opts.get(i + 2..i + 2 + len)?;
                if c == code {
                    return Some(val);
                }
                i += 2 + len;
            }
        }
    }
    None
}

pub async fn dhcp_server(stack: Stack<'static>) -> ! {
    let mut rx_meta = [PacketMetadata::EMPTY; 4];
    let mut tx_meta = [PacketMetadata::EMPTY; 4];
    let mut rx = [0u8; 1024];
    let mut tx = [0u8; 1024];
    let mut sock = UdpSocket::new(stack, &mut rx_meta, &mut rx, &mut tx_meta, &mut tx);
    sock.bind(67).unwrap();
    let mut leases: Vec<([u8; 6], u8)> = Vec::new();
    let mut buf = [0u8; 600];
    loop {
        let Ok((n, _)) = sock.recv_from(&mut buf).await else { continue };
        let p = &buf[..n];
        if n < 240 || p[0] != 1 || p[236..240] != [99, 130, 83, 99] {
            continue;
        }
        let opts = &p[240..];
        let Some(&[kind]) = dhcp_option(opts, 53) else { continue };
        let mac: [u8; 6] = p[28..34].try_into().unwrap();
        let host = match leases.iter().find(|(m, _)| *m == mac) {
            Some(&(_, h)) => h,
            None => {
                let used = |h: u8| leases.iter().any(|&(_, x)| x == h);
                let Some(h) = (DHCP_FIRST..=DHCP_LAST).find(|&h| !used(h)) else {
                    leases.remove(0);
                    continue;
                };
                leases.push((mac, h));
                h
            }
        };
        let reply_type = match kind {
            1 => 2, // DISCOVER -> OFFER
            3 => 5, // REQUEST  -> ACK
            _ => continue,
        };
        let mut r = [0u8; 300];
        r[0] = 2; // BOOTREPLY
        r[1] = p[1];
        r[2] = p[2];
        r[4..8].copy_from_slice(&p[4..8]); // xid
        r[10..12].copy_from_slice(&p[10..12]); // flags
        r[16..20].copy_from_slice(&[AP_IP[0], AP_IP[1], AP_IP[2], host]); // yiaddr
        r[20..24].copy_from_slice(&AP_IP); // siaddr
        r[28..44].copy_from_slice(&p[28..44]); // chaddr
        r[236..240].copy_from_slice(&[99, 130, 83, 99]);
        let o = [
            53, 1, reply_type,
            54, 4, AP_IP[0], AP_IP[1], AP_IP[2], AP_IP[3],
            51, 4, 0, 0, 0x0E, 0x10, // lease 3600 s
            1, 4, 255, 255, 255, 0,
            3, 4, AP_IP[0], AP_IP[1], AP_IP[2], AP_IP[3],
            6, 4, AP_IP[0], AP_IP[1], AP_IP[2], AP_IP[3],
            255,
        ];
        r[240..240 + o.len()].copy_from_slice(&o);
        let dst = IpEndpoint::new(Ipv4Address::new(255, 255, 255, 255).into(), 68);
        if let Err(e) = sock.send_to(&r, dst).await {
            warn!("dhcp send: {:?}", e);
        } else if reply_type == 5 {
            info!("dhcp: {:02x?} -> 192.168.4.{}", mac, host);
        }
    }
}

// ---------------------------------------------------------------- DNS helpers

/// Parse the first question: returns (lowercased dotted name, qtype, end offset).
fn dns_question(p: &[u8]) -> Option<(String, u16, usize)> {
    if p.len() < 12 || u16::from_be_bytes([p[4], p[5]]) == 0 {
        return None;
    }
    let mut i = 12;
    let mut name = String::new();
    loop {
        let l = *p.get(i)? as usize;
        if l == 0 {
            i += 1;
            break;
        }
        if l & 0xC0 != 0 {
            return None; // no compression expected in the first question
        }
        let label = p.get(i + 1..i + 1 + l)?;
        if !name.is_empty() {
            name.push('.');
        }
        for &c in label {
            name.push(c.to_ascii_lowercase() as char);
        }
        i += 1 + l;
    }
    let qtype = u16::from_be_bytes([*p.get(i)?, *p.get(i + 1)?]);
    Some((name, qtype, i + 4))
}

/// Catch-all DNS for the setup AP: every A query resolves to 192.168.4.1.
pub async fn captive_dns(stack: Stack<'static>) -> ! {
    let mut rx_meta = [PacketMetadata::EMPTY; 4];
    let mut tx_meta = [PacketMetadata::EMPTY; 4];
    let mut rx = [0u8; 1024];
    let mut tx = [0u8; 1024];
    let mut sock = UdpSocket::new(stack, &mut rx_meta, &mut rx, &mut tx_meta, &mut tx);
    sock.bind(53).unwrap();
    let mut buf = [0u8; 512];
    loop {
        let Ok((n, meta)) = sock.recv_from(&mut buf).await else { continue };
        let Some((_, qtype, qend)) = dns_question(&buf[..n]) else { continue };
        let mut r: Vec<u8> = Vec::with_capacity(qend + 16);
        r.extend_from_slice(&buf[0..2]); // id
        r.extend_from_slice(&[0x81, 0x80]); // response, RD, RA
        r.extend_from_slice(&[0, 1, 0, (qtype == 1) as u8, 0, 0, 0, 0]);
        r.extend_from_slice(&buf[12..qend]);
        if qtype == 1 {
            r.extend_from_slice(&[0xC0, 0x0C, 0, 1, 0, 1, 0, 0, 0, 60, 0, 4]);
            r.extend_from_slice(&AP_IP);
        }
        let _ = sock.send_to(&r, meta).await;
    }
}

// ---------------------------------------------------------------- mDNS

pub async fn mdns_responder(stack: Stack<'static>, name: String) -> ! {
    let group = Ipv4Address::new(224, 0, 0, 251);
    stack.wait_config_up().await;
    if let Err(e) = stack.join_multicast_group(group) {
        warn!("mdns: join failed: {:?}", e);
    }
    let fqdn = alloc::format!("{}.local", name.to_ascii_lowercase());
    info!("mdns: answering as {}", fqdn);
    let mut rx_meta = [PacketMetadata::EMPTY; 4];
    let mut tx_meta = [PacketMetadata::EMPTY; 4];
    let mut rx = [0u8; 1536];
    let mut tx = [0u8; 512];
    let mut sock = UdpSocket::new(stack, &mut rx_meta, &mut rx, &mut tx_meta, &mut tx);
    sock.bind(5353).unwrap();
    let mut buf = [0u8; 1500];
    loop {
        let Ok((n, meta)) = sock.recv_from(&mut buf).await else { continue };
        let p = &buf[..n];
        if p.len() < 12 || p[2] & 0x80 != 0 {
            continue; // not a query
        }
        let Some((qname, qtype, _)) = dns_question(p) else { continue };
        if qname != fqdn || !(qtype == 1 || qtype == 255) {
            continue;
        }
        let Some(cfg) = stack.config_v4() else { continue };
        let ip = cfg.address.address().octets();
        let mut r: Vec<u8> = Vec::with_capacity(64);
        r.extend_from_slice(&[0, 0, 0x84, 0x00, 0, 0, 0, 1, 0, 0, 0, 0]);
        for label in fqdn.split('.') {
            r.push(label.len() as u8);
            r.extend_from_slice(label.as_bytes());
        }
        r.extend_from_slice(&[0, 0, 1, 0x80, 1, 0, 0, 0, 120, 0, 4]);
        r.extend_from_slice(&ip);
        // Legacy unicast queries (source port != 5353) get a direct reply with the id.
        let dst: UdpMetadata = if meta.endpoint.port != 5353 {
            r[0..2].copy_from_slice(&p[0..2]);
            meta
        } else {
            IpEndpoint::new(group.into(), 5353).into()
        };
        let _ = sock.send_to(&r, dst).await;
    }
}
