---
name: release-notes
description: Writes release notes from the git commits since the last tag. Use when the user asks for release notes, a changelog, or what changed in a new version.
---

# Release notes

1. List the commits since the last tag: `git log $(git describe --tags --abbrev=0)..HEAD --oneline`
2. Keep only `feat` and `fix` commits. Leave out chore, ci, docs and test.
3. Write the notes in exactly this shape:

## <version> (<today's date>)
### New
- one line per feat, in plain words for users
### Fixed
- one line per fix, in plain words for users
