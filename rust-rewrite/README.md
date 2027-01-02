# Why Are People Rewriting Code in Rust?

Video: https://youtu.be/6g5RDqrZnoI  
Written version: https://cloudexplainers.com/why-are-people-rewriting-code-in-rust/

Everything below ran for real in the video. Run it in a throwaway machine or container, never on a computer you care about.

## Lab files

The machine the video used, as files you can build it from:

- [`lab/README.md`](lab/README.md)
- [`lab/build.js`](lab/build.js)
- [`lab/film-actions.json`](lab/film-actions.json)
- [`lab/film.sh`](lab/film.sh)
- [`lab/film_here.py`](lab/film_here.py)
- [`lab/game/game_back.rs`](lab/game/game_back.rs)
- [`lab/game/game_paint.rs`](lab/game/game_paint.rs)
- [`lab/game/game_two.rs`](lab/game/game_two.rs)
- [`lab/installs.sh`](lab/installs.sh)
- [`lab/notes.c`](lab/notes.c)
- [`lab/notes_bug.rs`](lab/notes_bug.rs)
- [`lab/notes_fixed.rs`](lab/notes_fixed.rs)
- [`lab/page.html`](lab/page.html)
- [`lab/pin.rs`](lab/pin.rs)
- [`lab/primes.c`](lab/primes.c)
- [`lab/primes.py`](lab/primes.py)
- [`lab/primes.rs`](lab/primes.rs)
- [`lab/run.py`](lab/run.py)
- [`lab/sources.json`](lab/sources.json)
- [`lab/two.html`](lab/two.html)

## Commands, in the order the video runs them

You need gcc, Rust (https://rustup.rs) and Python. Everything here runs on your own computer. `notes.c` has its bug on purpose: pin your note, delete it, let the other person save theirs, and look at the pin. `lab/README.md` says what each file is.

### A key that still works

```sh
gcc -Wall -Wextra -O2 notes.c -o notes
./notes 8080     (the app's own log: you save, pin and delete a note, then someone else saves theirs)
```

### The crab at the desk

```sh
rustc -O notes_bug.rs     (the same app in Rust, with the same mistake)
rustc game/game_back.rs     (key comes back, then check-out)
rustc game/game_two.rs     (two people read the same room)
rustc game/game_paint.rs     (someone rewrites the room while someone else is still reading it)
rustc -O notes_fixed.rs     (the pin remembers the note's number and looks it up)
```

### Elevator or stairs

```sh
count the prime numbers below 4,000,000, the same plain loop in each language (C and Rust: middle of 5 runs)
install pandas, matplotlib, django and jupyter into a fresh environment, nothing saved from before
```

### Why now

```sh
bun build.js     (Bun 1.3.14, written in Zig, before the Rust rewrite: the same project built 1,000 times in one process)
bun build.js     (Bun 1.4.0, after the Rust rewrite: the same project built 1,000 times in one process)
```

### What the crab can't see

```sh
date -r report.txt     (Ubuntu 25.10 as first released, October 2025; the file is from March 1, 2024)
date -r report.txt     (the same Ubuntu 25.10, updated)
```

---
From [Cloud Explainers](https://www.youtube.com/@cloudexplainers). Lab files are MIT licensed (see the repository's LICENSE).
