# Claude Skills: Full Tutorial for Beginners

Video: https://youtu.be/ps1h0cAFOZ4  
Written version: https://cloudexplainers.com/claude-skills-full-tutorial-for-beginners/

Everything below ran for real in the video. Run it in a throwaway machine or container, never on a computer you care about.

## Lab files

The machine the video used, as files you can build it from:

- [`lab/demo.py`](lab/demo.py)
- [`lab/make_repo.sh`](lab/make_repo.sh)
- [`lab/run.py`](lab/run.py)
- [`lab/skill/SKILL.v1.md`](lab/skill/SKILL.v1.md)
- [`lab/skill/SKILL.v3.md`](lab/skill/SKILL.v3.md)
- [`lab/skill/references/style.md`](lab/skill/references/style.md)
- [`lab/skill/scripts/collect.py`](lab/skill/scripts/collect.py)
- [`lab/skill/tag-release.md`](lab/skill/tag-release.md)

## Commands, in the order the video runs them

### The Problem

```sh
claude -p "Write release notes for v1.1." --setting-sources project
```

### Your First Skill

```sh
git log --oneline --decorate
mkdir -p .claude/skills/release-notes
ls .claude/skills/release-notes
```

### Scripts and Style

```sh
python3 .claude/skills/release-notes/scripts/collect.py
python3 .claude/skills/release-notes/scripts/collect.py
```

### Share It

```sh
find .claude -type f | sort
git add .claude && git commit -q -m "Add release-notes skill" && git log --oneline -1 --stat
```

---
From [Cloud Explainers](https://www.youtube.com/@cloudexplainers). Lab files are MIT licensed (see the repository's LICENSE).
