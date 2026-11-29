#!/bin/zsh
# P189: runs on the spare Mac inside its GUI login (the Colab sign-in lives in that login's keychain, which an ssh
# session can't read). Start it with `open -a Terminal ~/p189-lab/colab_run.command`.
# GPU session (reused if it is up) -> upload the lab -> start colab_lab.py in the background on the VM -> poll its
# log every minute -> download /content/out.tar -> stop the session. Every colab call is retried: the CLI's
# connection drops now and then ("Connection was lost").
export PATH=$HOME/.venvs/colab/bin:$HOME/.local/bin:/opt/homebrew/bin:$PATH
cd "$(dirname "$0")"
LOG=colab_run.log
exec > >(tee -a $LOG) 2>&1
echo "=== start $(date)"
retry() { for t in 1 2 3 4 5; do "$@" && return 0; echo "retry $t: $*"; sleep 15; done; return 1; }
colab status -s p189 2>/dev/null | grep -q "Status: IDLE\|Status: BUSY" || retry colab new -s p189 --gpu ${GPU:-L4} || { echo FAILED new; exit 1; }
retry colab exec -s p189 -f colab_mkdir.py || { echo FAILED mkdir; exit 1; }
for f in company.md ask.py crowd.py colab_lab.py; do retry colab upload -s p189 $f /content/lab/$f || { echo FAILED upload; exit 1; }; done
retry colab exec -s p189 -f colab_start.py || { echo FAILED start; exit 1; }
for i in $(seq 90); do
  sleep 60
  colab exec -s p189 -f colab_poll.py > poll.txt 2>&1 || { echo "poll failed, retrying"; continue; }
  tail -2 poll.txt
  grep -q "LAB DONE" poll.txt && break
  grep -qE "SystemExit|failed its check|FAILED" poll.txt && { echo FAILED lab; break; }
done
retry colab download -s p189 /content/out.tar out.tar && echo DOWNLOADED
colab exec -s p189 -f colab_poll.py > poll.txt 2>&1; cp poll.txt lab_tail.txt
[ -n "$KEEP" ] || retry colab stop -s p189
echo "=== done $(date)"
