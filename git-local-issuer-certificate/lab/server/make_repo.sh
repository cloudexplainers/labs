#!/bin/sh
# The team's app repository: a bare repo with three small commits.
set -e
export GIT_AUTHOR_NAME=dev GIT_AUTHOR_EMAIL=dev@corp.internal GIT_COMMITTER_NAME=dev GIT_COMMITTER_EMAIL=dev@corp.internal
git init -q -b main /tmp/app && cd /tmp/app
printf '# app\n\nA small web app.\n' > README.md && git add . && git commit -qm "Start the app"
printf 'print("hello")\n' > app.py && git add . && git commit -qm "Add app.py"
printf 'flask==3.1.2\n' > requirements.txt && git add . && git commit -qm "Pin Flask"
mkdir -p /srv/git/team && git clone -q --bare /tmp/app /srv/git/team/app.git
git -C /srv/git/team/app.git config http.receivepack false
chown -R www-data:www-data /srv/git && rm -rf /tmp/app
