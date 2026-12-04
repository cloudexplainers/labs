# Git Merge vs Rebase: Which One Should You Use?

Video: https://youtu.be/TgqdT0qr_28  
Written version: https://cloudexplainers.com/git-merge-vs-rebase-which-one-should-you-use/

Everything below ran for real in the video. Run it in a throwaway machine or container, never on a computer you care about.

## Lab files

The machine the video used, as files you can build it from:

- [`lab/Dockerfile`](lab/Dockerfile)

Build and open it (Docker):

```sh
docker build -t lab lab
docker run -it --rm lab bash
```

## Commands, in the order the video runs them

### Your branch is behind main

```sh
# dev@laptop:~/app$
git rebase main
git push
git log --oneline --graph --all
```

### Merge: one new commit

```sh
# dev@laptop:~/app$
git merge main
git log --oneline --graph
git reset --hard ORIG_HEAD
git log --oneline --graph --all
```

### Rebase: your commits, replayed

```sh
# dev@laptop:~/app$
git log --oneline --graph
```

### What's inside a commit

```sh
# dev@laptop:~/app$
git cat-file -p ORIG_HEAD~1
git cat-file -p HEAD~1
```

### Conflicts

```sh
# dev@laptop:~/app$
git switch banner
git merge main
cat index.html
git merge --abort
git rebase main
git add index.html
git rebase --continue
```

### Rebasing a pushed branch

```sh
# dev@laptop:~/app$
git log --oneline -2 ORIG_HEAD
git status
git pull
git pull --no-rebase
git log --oneline
git reset --hard ORIG_HEAD
git push --force-with-lease
git status
# mate@laptop:~/app$
git pull --no-rebase
git log --oneline
```

### Which one to use

```sh
# dev@laptop:~/app$
git switch main
git merge login
```

---
From [Cloud Explainers](https://www.youtube.com/@cloudexplainers). Lab files are MIT licensed (see the repository's LICENSE).
