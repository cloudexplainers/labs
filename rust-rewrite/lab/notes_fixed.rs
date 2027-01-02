// The same notes app in Rust, fixed: the pin remembers the note's number and looks it up every time.
// rustc -O notes_fixed.rs && ./notes_fixed 8080
use std::io::{Read, Write};
use std::net::TcpListener;

struct Note { id: u32, owner: u32, text: String }

fn main() {
    let mut notes: Vec<Note> = Vec::new();
    let mut pin: Option<u32> = None;            // your pinned note: its number, not its key
    let mut next_id = 1;
    let server = TcpListener::bind(format!("127.0.0.1:{}", std::env::args().nth(1).unwrap())).unwrap();

    for stream in server.incoming() {
        let mut stream = stream.unwrap();
        let (path, body) = read(&mut stream);
        let part: Vec<&str> = path.split('/').collect();
        let id = part.get(2).and_then(|n| n.parse().ok()).unwrap_or(0);
        let mut out = String::from("{}");

        match part[1] {
            "save"   => { println!("save    {body:?}"); notes.push(Note { id: next_id, owner: id, text: body }); next_id += 1; }
            "pin"    => pin = Some(id),
            "delete" => { println!("delete  note {id}"); notes.retain(|n| n.id != id) }
            "state"  => out = state(id, pin, &notes),
            "you" | "them" => out = include_str!("page.html").to_string(),
            _        => out = include_str!("two.html").to_string(),
        }
        reply(&mut stream, &out, if out.starts_with("<") { "text/html" } else { "application/json" });
    }
}

fn read(stream: &mut impl Read) -> (String, String) {
    let mut buf = [0; 8192];
    let n = stream.read(&mut buf).unwrap_or(0);
    let text = String::from_utf8_lossy(&buf[..n]).to_string();
    let (head, body) = text.split_once("\r\n\r\n").unwrap_or((&text, ""));
    (head.split(' ').nth(1).unwrap_or("/").to_string(), body.to_string())
}

fn state(who: u32, pin: Option<u32>, notes: &[Note]) -> String {
    let pinned = match pin {
        None => "",
        Some(number) => match notes.iter().find(|n| n.id == number) {
            Some(note) => &note.text,
            None => "This note was deleted",
        },
    };
    let list: Vec<String> = notes.iter().filter(|n| n.owner == who).map(|n| format!("{{\"id\":{},\"text\":{:?}}}", n.id, n.text)).collect();
    format!("{{\"pin\":{:?},\"notes\":[{}]}}", pinned, list.join(","))
}

fn reply(stream: &mut impl Write, out: &str, kind: &str) {
    let _ = write!(stream, "HTTP/1.1 200 OK\r\nContent-Type: {kind}\r\nContent-Length: {}\r\nConnection: close\r\n\r\n{}", out.len(), out);
}
