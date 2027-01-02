# The Rust lab

A 4-core Linux machine with gcc 13.3, rustc 1.100.1 and Python 3.13, run on 2027-01-01. `python3 lab/run.py` runs everything into `demo_output.json`; name steps to run only those (`versions app rust date bun installs race sources`).

- `notes.c`: a small notes app for two people, with one mistake. It pins a note by its address (a pointer). Delete the pinned note, let someone else save theirs, and the pin shows their note. Compile it with `gcc -Wall -Wextra -O2 notes.c -o notes` (no warnings), start `./notes 8080`, open `http://127.0.0.1:8080`.
- `notes_bug.rs`: the same app with the same mistake. `rustc -O notes_bug.rs` refuses it (E0502). `notes_fixed.rs` remembers the note's number instead, and builds.
- `game/`: the three plans from the guessing game. Two build, one doesn't.
- `primes.c`, `primes.rs`, `primes.py`: the same plain loop, every prime below 4,000,000.
- `installs.sh`: pip and uv, three turns each from an empty cache.
- `build.js`: one project built 1,000 times in one process, memory after every 100, on Bun 1.3.14 and Bun 1.4.0.
- The `date -r` bug was shown on Ubuntu 25.10 as first released, and again after its updates.
- `film.sh` films the same clicks on both apps (`film-actions.json`). `sources.json` holds the sentences quoted from other people's posts.

The bug in `notes.c` is on purpose. Run it on your own computer only, and close it when you're done.
