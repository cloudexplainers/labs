// The same notes app in Rust, with the same bug: the pin keeps a key to the note's room.
// rustc -O notes_bug.rs      <- it refuses
use std::io::{Read, Write};
use std::net::TcpListener;

struct Note { id: u32, owner: u32, text: String }

fn main() {
    let mut notes: Vec<Note> = Vec::new();
    let mut pin: Option<&Note> = None;          // your pinned note: a key to its room
    let mut next_id = 1;
    let server = TcpListener::bind("127.0.0.1:8080").unwrap();

    for stream in server.incoming() {
        let mut stream = stream.unwrap();
        let (path, body) = read(&mut stream);
        let part: Vec<&str> = path.split('/').collect();
        let id = part.get(2).and_then(|n| n.parse().ok()).unwrap_or(0);
        let mut out = String::from("{}");

        match part[1] {
            "save"   => { notes.push(Note { id: next_id, owner: id, text: body }); next_id += 1; }
            "pin"    => pin = notes.iter().find(|n| n.id == id),
            "delete" => notes.retain(|n| n.id != id),
            "state"  => out = state(id, pin, &notes),
            _        => {}
        }
        reply(&mut stream, &out);
    }
}

fn read(stream: &mut impl Read) -> (String, String) {
    let mut buf = [0; 8192];
    let n = stream.read(&mut buf).unwrap_or(0);
    let text = String::from_utf8_lossy(&buf[..n]).to_string();
    let (head, body) = text.split_once("\r\n\r\n").unwrap_or((&text, ""));
    (head.split(' ').nth(1).unwrap_or("/").to_string(), body.to_string())
}

fn state(who: u32, pin: Option<&Note>, notes: &[Note]) -> String {
    let list: Vec<String> = notes.iter().filter(|n| n.owner == who).map(|n| format!("{{\"id\":{},\"text\":{:?}}}", n.id, n.text)).collect();
    format!("{{\"pin\":{:?},\"notes\":[{}]}}", pin.map_or("", |n| n.text.as_str()), list.join(","))
}

fn reply(stream: &mut impl Write, out: &str) {
    let _ = write!(stream, "HTTP/1.1 200 OK\r\nContent-Length: {}\r\nConnection: close\r\n\r\n{}", out.len(), out);
}
