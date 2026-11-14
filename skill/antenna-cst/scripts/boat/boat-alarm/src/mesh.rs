//! Сборка пакетов Meshtastic (радиоформат 2.x): заголовок 16 байт + Data-протобуф, шифрованный AES-128-CTR
//! ключом канала. Ключ по умолчанию (psk "AQ==", индекс 1), нонс = id (8 байт LE) + from (4 байта LE) + 4 нуля.
use ctr::cipher::{KeyIvInit, StreamCipher};

type Aes128Ctr = ctr::Ctr128BE<aes::Aes128>;
type Aes256Ctr = ctr::Ctr128BE<aes::Aes256>;

pub const DEFAULT_KEY: [u8; 16] = [
    0xd4, 0xf1, 0xbb, 0x3a, 0x20, 0x29, 0x07, 0x59, 0xf0, 0xbc, 0xff, 0xab, 0xcf, 0x4e, 0x69, 0x01,
];
pub const BROADCAST: u32 = 0xFFFF_FFFF;
pub const PORT_TEXT: u8 = 1;
pub const PORT_NODEINFO: u8 = 4;
pub const HEADER_LEN: usize = 16;
pub const MAX_PAYLOAD: usize = 237;

/// Хэш канала: XOR байтов имени ^ XOR байтов ключа.
pub fn channel_hash(name: &str, key: &[u8]) -> u8 {
    let mut h = 0u8;
    for b in name.bytes() {
        h ^= b;
    }
    for b in key {
        h ^= *b;
    }
    h
}

fn put_varint(out: &mut [u8], pos: &mut usize, mut v: u64) {
    loop {
        let b = (v & 0x7F) as u8;
        v >>= 7;
        if v == 0 {
            out[*pos] = b;
            *pos += 1;
            return;
        }
        out[*pos] = b | 0x80;
        *pos += 1;
    }
}

fn put_bytes(out: &mut [u8], pos: &mut usize, field: u8, data: &[u8]) {
    out[*pos] = (field << 3) | 2;
    *pos += 1;
    put_varint(out, pos, data.len() as u64);
    out[*pos..*pos + data.len()].copy_from_slice(data);
    *pos += data.len();
}

/// Data { portnum = 1, payload = text }
pub fn encode_text(out: &mut [u8], text: &str) -> usize {
    let mut p = 0;
    out[p] = (1 << 3) | 0;
    p += 1;
    put_varint(out, &mut p, PORT_TEXT as u64);
    put_bytes(out, &mut p, 2, text.as_bytes());
    p
}

/// Data { portnum = 4, payload = User { id, long_name, short_name, hw_model = PRIVATE_HW(255) } }
pub fn encode_nodeinfo(out: &mut [u8], id: &str, long_name: &str, short_name: &str) -> usize {
    let mut user = [0u8; 96];
    let mut u = 0;
    put_bytes(&mut user, &mut u, 1, id.as_bytes());
    put_bytes(&mut user, &mut u, 2, long_name.as_bytes());
    put_bytes(&mut user, &mut u, 3, short_name.as_bytes());
    user[u] = (5 << 3) | 0;
    u += 1;
    put_varint(&mut user, &mut u, 255);
    let mut p = 0;
    out[p] = (1 << 3) | 0;
    p += 1;
    put_varint(out, &mut p, PORT_NODEINFO as u64);
    put_bytes(out, &mut p, 2, &user[..u]);
    p
}

/// Собрать радиопакет: заголовок + зашифрованный Data. Возвращает длину.
pub fn build_packet(
    out: &mut [u8],
    to: u32,
    from: u32,
    id: u32,
    hop_limit: u8,
    ch_hash: u8,
    key: &[u8],
    data: &[u8],
) -> usize {
    let n = data.len().min(MAX_PAYLOAD);
    out[0..4].copy_from_slice(&to.to_le_bytes());
    out[4..8].copy_from_slice(&from.to_le_bytes());
    out[8..12].copy_from_slice(&id.to_le_bytes());
    let h = hop_limit & 7;
    out[12] = h | (h << 5);           // hop_limit = hop_start, без want_ack, не via_mqtt
    out[13] = ch_hash;
    out[14] = 0;                       // next_hop
    out[15] = (from & 0xFF) as u8;     // relay_node = свой младший байт
    out[HEADER_LEN..HEADER_LEN + n].copy_from_slice(&data[..n]);
    let mut nonce = [0u8; 16];
    nonce[0..4].copy_from_slice(&id.to_le_bytes());
    nonce[8..12].copy_from_slice(&from.to_le_bytes());
    if key.len() == 32 {
        let mut c = Aes256Ctr::new(key.into(), (&nonce).into());
        c.apply_keystream(&mut out[HEADER_LEN..HEADER_LEN + n]);
    } else {
        let mut c = Aes128Ctr::new(key.into(), (&nonce).into());
        c.apply_keystream(&mut out[HEADER_LEN..HEADER_LEN + n]);
    }
    HEADER_LEN + n
}

/// Простой генератор id пакетов (xorshift32), ненулевой.
pub struct IdGen(u32);
impl IdGen {
    pub fn new(seed: u32) -> Self {
        IdGen(if seed == 0 { 0x9E37_79B9 } else { seed })
    }
    pub fn next(&mut self) -> u32 {
        let mut x = self.0;
        x ^= x << 13;
        x ^= x >> 17;
        x ^= x << 5;
        self.0 = x;
        if x == 0 || x == 0xFFFF_FFFF { 0x1234_5679 } else { x }
    }
}
