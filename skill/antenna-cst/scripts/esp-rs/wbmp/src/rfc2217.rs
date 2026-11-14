//! RFC 2217 ("Telnet Com Port Control"): the target UART as a network COM
//! port. A virtual COM port on the PC (com0com + hub4com, or any RFC 2217
//! client such as pyserial's `rfc2217://`) sees a normal serial port: data
//! both ways, and baud / data bits / parity / stop bits set from the PC.
//!
//! This module is the protocol state machine only; the TCP task lives in
//! `main.rs` and applies line changes to the UART through [`crate::term`].

use alloc::vec::Vec;

use crate::term::Line;

const IAC: u8 = 255;
const DONT: u8 = 254;
const DO: u8 = 253;
const WONT: u8 = 252;
const WILL: u8 = 251;
const SB: u8 = 250;
const SE: u8 = 240;

const BINARY: u8 = 0;
const SGA: u8 = 3;
const COM_PORT: u8 = 44;

// Client -> server sub-commands (server answers with +100).
const SIGNATURE: u8 = 0;
const SET_BAUDRATE: u8 = 1;
const SET_DATASIZE: u8 = 2;
const SET_PARITY: u8 = 3;
const SET_STOPSIZE: u8 = 4;
const SET_CONTROL: u8 = 5;
const NOTIFY_MODEMSTATE: u8 = 7;
const PURGE_DATA: u8 = 12;

/// Modem state reported to the PC: CD | DSR | CTS (a USB-UART with nothing
/// connected to those pins reports them as active, so terminals do not stall).
const MODEM_STATE: u8 = 0x80 | 0x20 | 0x10;

#[derive(Clone, Copy, PartialEq, Eq)]
enum St {
    Data,
    Iac,
    Verb(u8),
    Sb,
    SbIac,
}

pub struct Telnet {
    st: St,
    sb: Vec<u8>,
    /// Options we perform (answered DO with WILL).
    local: [bool; 64],
    /// Options the client performs (answered WILL with DO).
    remote: [bool; 64],
    pub line: Line,
    pub dtr: bool,
    pub rts: bool,
    /// Set when the client changed the line settings.
    pub line_changed: bool,
    /// Set when the client asked to drop buffered data.
    pub purge: bool,
    /// Set when DTR or RTS changed.
    pub ctl_changed: bool,
}

impl Telnet {
    pub fn new(line: Line) -> Self {
        let mut t = Self {
            st: St::Data,
            sb: Vec::new(),
            local: [false; 64],
            remote: [false; 64],
            line,
            // Start deasserted: a client asserting DTR on open is an edge
            // (Arduino-style reset on open).
            dtr: false,
            rts: false,
            line_changed: false,
            purge: false,
            ctl_changed: false,
        };
        t.local[BINARY as usize] = true;
        t.local[SGA as usize] = true;
        t.remote[BINARY as usize] = true;
        t
    }

    /// Opening negotiation sent right after accept.
    pub fn greeting(&self) -> [u8; 9] {
        [IAC, WILL, BINARY, IAC, DO, BINARY, IAC, WILL, SGA]
    }

    /// Escape outgoing serial data (IAC doubled).
    pub fn escape(data: &[u8], out: &mut Vec<u8>) {
        for &b in data {
            out.push(b);
            if b == IAC {
                out.push(IAC);
            }
        }
    }

    /// Parse bytes from the client: serial payload goes to `data`, protocol
    /// answers to `reply`.
    pub fn feed(&mut self, input: &[u8], data: &mut Vec<u8>, reply: &mut Vec<u8>) {
        for &b in input {
            self.st = match self.st {
                St::Data => {
                    if b == IAC {
                        St::Iac
                    } else {
                        data.push(b);
                        St::Data
                    }
                }
                St::Iac => match b {
                    IAC => {
                        data.push(IAC);
                        St::Data
                    }
                    DO | DONT | WILL | WONT => St::Verb(b),
                    SB => {
                        self.sb.clear();
                        St::Sb
                    }
                    _ => St::Data, // NOP, AYT, ... ignored
                },
                St::Verb(v) => {
                    self.negotiate(v, b, reply);
                    St::Data
                }
                St::Sb => {
                    if b == IAC {
                        St::SbIac
                    } else {
                        if self.sb.len() < 64 {
                            self.sb.push(b);
                        }
                        St::Sb
                    }
                }
                St::SbIac => match b {
                    SE => {
                        let sb = core::mem::take(&mut self.sb);
                        self.subneg(&sb, reply);
                        St::Data
                    }
                    IAC => {
                        if self.sb.len() < 64 {
                            self.sb.push(IAC);
                        }
                        St::Sb
                    }
                    _ => St::Data,
                },
            };
        }
    }

    fn negotiate(&mut self, verb: u8, opt: u8, reply: &mut Vec<u8>) {
        let i = opt as usize;
        let ours = matches!(opt, BINARY | SGA);
        let theirs = matches!(opt, BINARY | SGA | COM_PORT);
        match verb {
            DO => {
                if ours && i < 64 {
                    if !self.local[i] {
                        self.local[i] = true;
                        reply.extend_from_slice(&[IAC, WILL, opt]);
                    }
                } else {
                    reply.extend_from_slice(&[IAC, WONT, opt]);
                }
            }
            WILL => {
                if theirs && i < 64 {
                    if !self.remote[i] {
                        self.remote[i] = true;
                        reply.extend_from_slice(&[IAC, DO, opt]);
                    }
                    if opt == COM_PORT {
                        self.send_sub(reply, NOTIFY_MODEMSTATE, &[MODEM_STATE]);
                    }
                } else {
                    reply.extend_from_slice(&[IAC, DONT, opt]);
                }
            }
            DONT => {
                if i < 64 && self.local[i] {
                    self.local[i] = false;
                    reply.extend_from_slice(&[IAC, WONT, opt]);
                }
            }
            _ => {
                // WONT
                if i < 64 && self.remote[i] {
                    self.remote[i] = false;
                    reply.extend_from_slice(&[IAC, DONT, opt]);
                }
            }
        }
    }

    fn send_sub(&self, reply: &mut Vec<u8>, cmd: u8, value: &[u8]) {
        reply.extend_from_slice(&[IAC, SB, COM_PORT, cmd + 100]);
        Self::escape(value, reply);
        reply.extend_from_slice(&[IAC, SE]);
    }

    fn subneg(&mut self, sb: &[u8], reply: &mut Vec<u8>) {
        if sb.len() < 2 || sb[0] != COM_PORT {
            return;
        }
        let (cmd, v) = (sb[1], &sb[2..]);
        let byte = v.first().copied().unwrap_or(0);
        match cmd {
            SIGNATURE => self.send_sub(reply, SIGNATURE, b"wbmp"),
            SET_BAUDRATE if v.len() >= 4 => {
                let b = u32::from_be_bytes([v[0], v[1], v[2], v[3]]);
                if (300..=5_000_000).contains(&b) && b != self.line.baud {
                    self.line.baud = b;
                    self.line_changed = true;
                }
                self.send_sub(reply, SET_BAUDRATE, &self.line.baud.to_be_bytes());
            }
            SET_DATASIZE => {
                if (5..=8).contains(&byte) && byte != self.line.data_bits {
                    self.line.data_bits = byte;
                    self.line_changed = true;
                }
                self.send_sub(reply, SET_DATASIZE, &[self.line.data_bits]);
            }
            SET_PARITY => {
                // 1 none, 2 odd, 3 even (mark / space are not supported by the ESP UART).
                if (1..=3).contains(&byte) && byte != self.line.parity {
                    self.line.parity = byte;
                    self.line_changed = true;
                }
                self.send_sub(reply, SET_PARITY, &[self.line.parity]);
            }
            SET_STOPSIZE => {
                // 1 = one, 2 = two, 3 = one and a half.
                if (1..=3).contains(&byte) && byte != self.line.stop {
                    self.line.stop = byte;
                    self.line_changed = true;
                }
                self.send_sub(reply, SET_STOPSIZE, &[self.line.stop]);
            }
            SET_CONTROL => {
                let answer = match byte {
                    0 | 1 => 1, // flow control: none
                    4 | 5 => 6, // BREAK query / on -> report off (not supported)
                    6 => 6,
                    7 => if self.dtr { 8 } else { 9 },
                    8 => { self.ctl_changed |= !self.dtr; self.dtr = true; 8 }
                    9 => { self.ctl_changed |= self.dtr; self.dtr = false; 9 }
                    10 => if self.rts { 11 } else { 12 },
                    11 => { self.ctl_changed |= !self.rts; self.rts = true; 11 }
                    12 => { self.ctl_changed |= self.rts; self.rts = false; 12 }
                    13 | 14 => 14, // inbound flow control: none
                    _ => 1,
                };
                self.send_sub(reply, SET_CONTROL, &[answer]);
            }
            PURGE_DATA => {
                self.purge = true;
                self.send_sub(reply, PURGE_DATA, &[byte]);
            }
            // Flow suspend/resume, line/modem state masks: acknowledge as-is.
            8..=11 => self.send_sub(reply, cmd, v),
            _ => {}
        }
    }
}
