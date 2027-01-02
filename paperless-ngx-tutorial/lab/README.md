# The Paperless-ngx lab

Paperless-ngx 3.6.3 in Docker on a 4-core Linux machine, run on 2027-01-01 (New York time). The household is invented: every shop, office, name and number on the 54 papers is made up.

In order:

1. `papers.py <folder>` makes the 54 papers as photos, and `answers.json` with who sent each one. `new_papers.py` makes the two that arrive later: a crumpled repair slip photographed on a table, and a bill as a PDF.
2. `install.py` runs the official install script: Enter for every question, plus a time zone and a password.
3. `film.py login sign_in upload`, then `pile.py` and `eaten.py`: 53 papers into the `consume` folder.
4. `film.py byhand`, then `teach_both.sh`: 30 papers filed, 24 left, and who it thinks sent them. Once with nothing marking the 24, once with an Inbox tag on them. Nothing else changes.
5. `film.py suggest rule`, `retag.py car_wrong`, `film.py wrong fix`, `retag.py car_right`, `film.py right`: a rule that puts the dentist in the car, and its fix.
6. `finish_filing.py`, `film.py wall find`: the finished archive.
7. `unfile.py off`, `film.py search`, `unfile.py on`: a search while nothing is filed yet (labels taken off for the take, then put back).
7. `mail.py start | send | fetch`, `film.py mail mail2 mailed phone`, `arrivals.py`: an email with a bill, and a photo from a phone.
8. `wipe.py backup | delete | restore`, with `film.py locked` and `film.py sign_in back number` around them.

Two settings were added for this machine only, and change none of the results: no IPv6 here (`PAPERLESS_BIND_ADDR=0.0.0.0`), and four papers at a time instead of one (`PAPERLESS_TASK_WORKERS=4`), so the pile took under 6 minutes.

**`wipe.py delete` really deletes everything.** Run it on a practice copy only.
