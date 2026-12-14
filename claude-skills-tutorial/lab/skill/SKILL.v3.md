---
name: release-notes
description: Writes release notes from the git commits since the last tag. Use when the user asks for release notes, a changelog, or what changed in a new version.
argument-hint: [version]
allowed-tools: Bash(python3 *)
---

# Release notes for $ARGUMENTS

1. Run `python3 ${CLAUDE_SKILL_DIR}/scripts/collect.py` to list the commits since the last tag, grouped.
2. Follow the house style in [references/style.md](references/style.md).
3. Write the notes in exactly this shape:

## $ARGUMENTS (<today's date>)
### New
- one line per new feature
### Fixed
- one line per fix
