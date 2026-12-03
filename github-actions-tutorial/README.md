# GitHub Actions: Full Tutorial for Beginners

Video: https://youtu.be/HBK9Ckwl5V4  
Written version: https://cloudexplainers.com/github-actions-full-tutorial-for-beginners/

Everything below ran for real in the video. Run it in a throwaway machine or container, never on a computer you care about.

## Lab files

The machine the video used, as files you can build it from:

- [`lab/Dockerfile`](lab/Dockerfile)
- [`lab/app/README.md`](lab/app/README.md)
- [`lab/app/test_todo.py`](lab/app/test_todo.py)
- [`lab/app/todo.py`](lab/app/todo.py)
- [`lab/steps/ci.yml`](lab/steps/ci.yml)
- [`lab/steps/ci_empty.yml`](lab/steps/ci_empty.yml)
- [`lab/steps/ci_final.yml`](lab/steps/ci_final.yml)
- [`lab/steps/ci_final_fix.yml`](lab/steps/ci_final_fix.yml)
- [`lab/steps/ci_matrix.yml`](lab/steps/ci_matrix.yml)
- [`lab/steps/ci_pr.yml`](lab/steps/ci_pr.yml)
- [`lab/steps/hello.yml`](lab/steps/hello.yml)
- [`lab/steps/hello_typo.yml`](lab/steps/hello_typo.yml)
- [`lab/steps/release.yml`](lab/steps/release.yml)
- [`lab/steps/release_noperm.yml`](lab/steps/release_noperm.yml)
- [`lab/steps/secret.yml`](lab/steps/secret.yml)

Build and open it (Docker):

```sh
docker build -t lab lab
docker run -it --rm lab bash
```

## Commands, in the order the video runs them

### A broken test, caught in seconds

```sh
# dev@laptop:~/todo-app$
gh run list --limit 2
gh run view 46968179249 --log | cut -f3- | cut -d' ' -f2- | grep -E '^E |FAILED|failed'
```

### Your first workflow

```sh
# dev@laptop:~/todo-app$
ls
python3 -m pytest -q
git remote -v
gh run list
git add .github
git commit -m 'Add a first workflow'
git push
gh run list --limit 1
gh run view 46967747858
gh run view 46967747858 --log | cut -f3- | cut -d' ' -f2- | grep -E '^(Hello|PRETTY)'
```

### Run your tests on every push

```sh
# dev@laptop:~/todo-app$
cat .github/workflows/ci.yml
git commit -m 'Run the tests on every push'
git push
gh run view 46967979445 --log | cut -f3- | cut -d' ' -f2- | grep -E '^(total|drwx|/usr)'
gh run view --job 143774592488
gh run view 46968072572 --log | cut -f3- | cut -d' ' -f2- | grep -E 'passed|collected'
```

### Catch a real bug

```sh
# dev@laptop:~/todo-app$
git diff
git commit -am 'Simplify overdue()'
git push
git revert --no-edit HEAD
gh run list --limit 2
```

### Check every pull request

```sh
# dev@laptop:~/todo-app$
git diff
git switch -c due-soon
git commit -qam 'Add due_soon()' && git push -q -u origin due-soon 2>&1 | tail -1
gh pr create --fill
gh pr checks 5
gh run view 46968409626 --log | cut -f3- | cut -d' ' -f2- | grep -E '^E |FAILED'
git diff
git commit -qam 'due_soon: hours, not days' && git push -q
gh pr checks 5
gh pr merge 5 --merge --delete-branch
git pull -q && git log --oneline -3
```

### Test three Python versions

```sh
# dev@laptop:~/todo-app$
grep Python README.md
git diff
gh run view 46968696283
gh run view 46968696283 --log | cut -f3- | cut -d' ' -f2- | grep -E 'ImportError|cannot import'
git diff todo.py
python3 -m pytest -q
gh run view 46968816972
```

### Keep a secret

```sh
# dev@laptop:~/todo-app$
gh secret set DEPLOY_TOKEN < ~/deploy-token.txt
gh secret list
gh workflow run secret.yml
gh run view 46969397087 --log | cut -f3- | cut -d' ' -f2- | grep -E '^(The|It)'
```

### Build, then release

```sh
# dev@laptop:~/todo-app$
git tag v1.0.0 && git push -q origin v1.0.0
gh run view 46969533705
gh run view 46969533705 --log | cut -f3- | cut -d' ' -f2- | grep -E 'HTTP 403|not accessible'
git diff
git commit -qam 'Release: let the job write releases' && git push -q
git tag v1.0.1 && git push -q origin v1.0.1
gh run view 46969744063
gh release view v1.0.1
```

---
From [Cloud Explainers](https://www.youtube.com/@cloudexplainers). Lab files are MIT licensed (see the repository's LICENSE).
