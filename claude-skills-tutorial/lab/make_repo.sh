#!/bin/bash
# Builds the lab's small todo app repo in $1: tag v1.0, then ten real commits (three features, three fixes,
# four chores). Fixed dates and a neutral author, so every run makes the same history.
set -euo pipefail
R=$1
rm -rf "$R" && mkdir -p "$R" && cd "$R"
git init -q -b main
export GIT_AUTHOR_NAME=Dev GIT_AUTHOR_EMAIL=dev@example.com GIT_COMMITTER_NAME=Dev GIT_COMMITTER_EMAIL=dev@example.com
commit() { git add -A; GIT_AUTHOR_DATE="$1" GIT_COMMITTER_DATE="$1" git commit -qm "$2"; }
mkdir -p app tests

cat > app/todos.py <<'EOF'
"""A small todo list: the functions behind each API endpoint."""
TODOS = []


def add(title):
    todo = {"id": len(TODOS) + 1, "title": title, "done": False}
    TODOS.append(todo)
    return todo


def list_all():
    return TODOS
EOF
printf 'pytest==8.3.0\n' > requirements.txt
printf '# todo-api\n\nA small todo list API.\n' > README.md
commit 2026-11-02T10:00:00 "feat: first version of the todo API"
git tag v1.0

python3 - <<'EOF'
p = "app/todos.py"; s = open(p).read()
s = s.replace('"""A small todo list: the functions behind each API endpoint."""\n',
              '"""A small todo list: the functions behind each API endpoint."""\nfrom datetime import date\n\n')
s = s.replace('def add(title):\n    todo = {"id": len(TODOS) + 1, "title": title, "done": False}',
              'def add(title, due=None):\n    todo = {"id": len(TODOS) + 1, "title": title, "done": False,\n'
              '            "due": date.fromisoformat(due) if due else None}')
open(p, "w").write(s)
EOF
commit 2026-11-10T09:00:00 "feat: add due dates to todos"

cat > tests/test_todos.py <<'EOF'
from datetime import date

from app import todos


def test_due_date_is_parsed():
    assert todos.add("pay rent", due="2026-12-01")["due"] == date(2026, 12, 1)
EOF
commit 2026-11-10T09:30:00 "test: cover due date parsing"

python3 - <<'EOF'
p = "app/todos.py"; s = open(p).read()
s = s.replace('def add(title, due=None):\n', 'def add(title, due=None):\n    if not title.strip():\n'
              '        raise ValueError("title is required")\n')
open(p, "w").write(s)
EOF
commit 2026-11-12T14:00:00 "fix: reject an empty title with a clear error"

printf 'pytest==9.0.1\n' > requirements.txt
commit 2026-11-13T08:00:00 "chore: bump dependencies"

cat >> app/todos.py <<'EOF'


def search(word):
    return [t for t in TODOS if word in t["title"]]
EOF
commit 2026-11-18T16:00:00 "feat: search todos by keyword"

sed -i '' 's/if word in t\["title"\]/if word.lower() in t["title"].lower()/' app/todos.py
commit 2026-11-19T10:00:00 "fix: search now ignores upper and lower case"

mkdir -p .github/workflows
cat > .github/workflows/test.yml <<'EOF'
name: test
on: pull_request
jobs:
  test:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      - run: pip install -r requirements.txt && pytest
EOF
commit 2026-11-20T10:00:00 "ci: run tests on every pull request"

printf '\n## Search\n\n`search(word)` returns every todo whose title contains the word.\n' >> README.md
commit 2026-11-21T10:00:00 "docs: document search in the README"

cat >> app/todos.py <<'EOF'


def to_csv():
    lines = ["id,title,done"]
    for t in TODOS:
        lines.append(f'{t["id"]},{t["title"]},{t["done"]}')
    return "\n".join(lines)
EOF
commit 2026-11-25T10:00:00 "feat: export todos as CSV"

python3 - <<'EOF'
p = "app/todos.py"; s = open(p).read()
s = s.replace('from datetime import date\n', 'import csv\nimport io\nfrom datetime import date\n')
s = s.replace('''def to_csv():
    lines = ["id,title,done"]
    for t in TODOS:
        lines.append(f'{t["id"]},{t["title"]},{t["done"]}')
    return "\\n".join(lines)''', '''def to_csv():
    out = io.StringIO()
    w = csv.writer(out)
    w.writerow(["id", "title", "done"])
    for t in TODOS:
        w.writerow([t["id"], t["title"], t["done"]])
    return out.getvalue()''')
open(p, "w").write(s)
EOF
commit 2026-11-26T10:00:00 "fix: CSV export keeps titles that contain commas"
