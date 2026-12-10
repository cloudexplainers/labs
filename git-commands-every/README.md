# Every Git Command You Actually Need

Video: https://youtu.be/DSHLowbTWac  
Written version: https://cloudexplainers.com/every-git-command-you-actually-need/

Everything below ran for real in the video. Run it in a throwaway machine or container, never on a computer you care about.

## Commands, in the order the video runs them

### 172 commands, 15 you need

```sh
# dev@laptop:~/app$
git commit -m "Bump limit and trim"
git help -a | awk '/^   [a-z]/ {print $1}' | wc -l
```

### Start and save: init, status, add, commit

```sh
# dev@laptop:~/app$
git init -b main
ls -a
git status
git add app.py
git status
git commit -m "Add initial note formatter"
```

### Inspect history: diff, log

```sh
# dev@laptop:~/app$
git diff
git add app.py
git diff --staged
git commit -m "Bump limit and trim"
```

### Branch safely: switch, branch, merge

```sh
# dev@laptop:~/app$
git switch -c add-search
git branch
git add search.py
git commit -m "Add note search"
git switch main
git merge add-search
git branch -d add-search
git switch -c raise-limit
git add app.py && git commit -m "Raise limit to 500"
git switch main
git add app.py && git commit -m "Cap limit at 300"
git merge raise-limit
```

### Share with a team: clone, push, pull

```sh
# dev@laptop:~/app$
git push -u origin main
# dev@teammate:~$
git clone git@github.com:you/app.git
# dev@teammate:~/app$
git remote -v
git add README.md && git commit -m "Add README" && git push
# dev@laptop:~/app$
git add CHANGELOG.md && git commit -m "Add changelog"
git push
git pull
```

### Undo safely: restore, stash, revert

```sh
# dev@laptop:~/app$
git diff app.py
git restore app.py
git status
git stash -m "wip: v1.2 bump"
git stash list
git stash pop
git add app.py && git commit -m "Set limit to 0" && git push
git revert HEAD
git log --oneline -n 4
git push
```

---
From [Cloud Explainers](https://www.youtube.com/@cloudexplainers). Lab files are MIT licensed (see the repository's LICENSE).
