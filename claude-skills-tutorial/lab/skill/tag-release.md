---
name: tag-release
description: Creates the git tag for a new release.
disable-model-invocation: true
argument-hint: [version]
allowed-tools: Bash(git tag *)
---

Create an annotated git tag for this release with `git tag -a $ARGUMENTS -m "Release $ARGUMENTS"`, then list the tags with `git tag`.
