#!/usr/bin/env bash
# friday.sh STRATEGY [DIR]: builds the same shop, on the same Friday afternoon, under one branching strategy.
#   main-only  github-flow  gitflow  trunk  release-branches
# Three jobs every time: gift cards (finished), a new checkout (half finished), and a coupon that adds 20% instead of
# taking it off (the urgent fix, which is yours to make). Version 1.0 is live. The dates are simulated.
set -euo pipefail
LAB=$(cd "$(dirname "$0")" && pwd); S=$1; DIR=${2:-$HOME/$S}
export GIT_AUTHOR_NAME=dev GIT_AUTHOR_EMAIL=dev@example.com GIT_COMMITTER_NAME=dev GIT_COMMITTER_EMAIL=dev@example.com
at() { export GIT_AUTHOR_DATE="$1" GIT_COMMITTER_DATE="$1"; }
save() { git add -A; git commit -qm "$1"; }
merge() { git merge -q --no-ff -m "Merge $1" "$1"; }
rm -rf "$DIR" "${LIVE:-$HOME/live}/shop" "${LIVE:-$HOME/live}/v1" "${LIVE:-$HOME/live}/flags.json"; mkdir -p "$DIR"; cd "$DIR"
git init -q -b main; git config user.name dev; git config user.email dev@example.com
cp "$LAB"/shop/*.py .; printf '__pycache__/\n' > .gitignore
at "2026-11-30T09:00:00"; save "Shop 1.0"; git tag v1.0
"$LAB/bin/deploy" v1.0 >/dev/null
MON=2026-11-30T14:00:00 WED=2026-12-02T15:00:00 THU=2026-12-03T17:00:00
gift() { at $WED; bash "$LAB/work/gift-cards.sh"; save "Gift cards"; }
half() { at $THU; bash "$LAB/work/new-checkout-1.sh" "${1:-}"; save "New checkout, half finished"; }
case $S in
  main-only)                       # everyone commits to main, finished or not
    gift; half ;;
  github-flow)                     # one short branch per job; main only ever gets finished work, and is live
    git switch -qc new-checkout; half; git switch -q main
    git switch -qc gift-cards; gift; git switch -q main; merge gift-cards; git branch -qd gift-cards
    "$LAB/bin/deploy" main >/dev/null ;;
  gitflow)                         # main is what customers have, develop is the next release
    git switch -qc develop
    git switch -qc feature/gift-cards; gift; git switch -q develop; merge feature/gift-cards; git branch -qd feature/gift-cards
    git switch -qc feature/new-checkout; half; git switch -q main ;;
  trunk)                           # everything goes to main within a day; unfinished work sits behind a flag
    gift; half flag; "$LAB/bin/flag" new_checkout off >/dev/null ;;
  release-branches)                # main moves on, and release/1.0 is what customers on version 1 have
    git branch release/1.0; gift; half; "$LAB/bin/deploy" v1.0 v1 >/dev/null ;;
  *) echo "strategies: main-only github-flow gitflow trunk release-branches"; exit 1 ;;
esac
echo "$S: ready in $DIR. It's Friday, 4:50 PM."
