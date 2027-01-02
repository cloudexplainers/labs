fn main() {
    let room = String::from("Buy milk");
    let key1 = &room;
    let key2 = &room;
    println!("{key1} {key2}");
}
