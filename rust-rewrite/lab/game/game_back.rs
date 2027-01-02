fn main() {
    let room = String::from("Buy milk");
    let key = &room;
    println!("{key}");
    drop(room);
}
