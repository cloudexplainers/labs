# MacBook Setup for Developers — Reproducible Starter Lab

A clean, non-invasive starter kit for setting up an Apple Silicon MacBook from scratch.

## Files Included
- `Brewfile` — declarative list of core developer CLI tools and desktop apps (`brew bundle install --file=Brewfile`).
- `.zprofile` — login-shell setup that puts `/opt/homebrew/bin` ahead of `/usr/bin` and wires VS Code's `code` CLI.
- `.zshrc` — fast interactive Zsh config with cached completions (`compinit -C`) and zero slow per-tab subshells.
- `.gitconfig` & `.gitignore_global` — clean Git identity, `main` default branch, rebase-on-pull, and automatic `.DS_Store` ignore.
- `ssh_config` — macOS Keychain-backed Ed25519 config for GitHub (`UseKeychain yes`, `AddKeysToAgent yes`).
- `verify.sh` — read-only health check that verifies every layer of your developer environment.

## Quick Verification (Non-Invasive)
```bash
chmod +x verify.sh
./verify.sh Brewfile
```
