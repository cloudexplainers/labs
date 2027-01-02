fn main() {
    let mut room = String::from("Buy milk");
    let reader = &room;
    let painter = &mut room;
    painter.push_str(" and eggs");
    println!("{reader}");
}
