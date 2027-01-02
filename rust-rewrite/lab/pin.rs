fn main() {
    let note = String::from("Buy milk");
    let pin = &note;
    drop(note);
    println!("Your pin: {pin}");
}
