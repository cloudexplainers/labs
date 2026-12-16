#!/usr/bin/env bash
# verify.sh — non-invasive health check for a clean MacBook developer setup
set -euo pipefail

BREWFILE="${1:-Brewfile}"
SSH_KEY="${SSH_KEY_PATH:-$HOME/.ssh/id_ed25519}"

echo "=== MacBook Developer Setup Verification ==="
printf "1. macOS & Chip:     %s (%s)\n" "$(sw_vers -productVersion)" "$(uname -m)"
printf "2. Xcode CLT:        %s\n" "$(xcode-select -p)"
printf "3. Homebrew Prefix:  %s (%s)\n" "$(brew --prefix)" "$(brew --version | head -n1)"
printf "4. Python3 Active:   %s -> %s\n" "$(command -v python3)" "$(python3 --version)"
printf "5. Node.js Active:   %s -> %s\n" "$(command -v node)" "$(node --version)"
printf "6. Git Identity:     %s <%s> (default branch: %s)\n" \
  "$(git config --global user.name)" \
  "$(git config --global user.email)" \
  "$(git config --global init.defaultBranch)"

if [[ -f "$SSH_KEY" ]]; then
  PERM="$(stat -f '%Lp' "$SSH_KEY")"
  KEY_INFO="$(ssh-keygen -lf "${SSH_KEY}.pub" | awk '{gsub(/[()]/,"",$4); print $1"-bit "$4}')"
  printf "7. SSH Key Perms:    %s (%s)\n" "$PERM" "$KEY_INFO"
  [[ "$PERM" == "600" ]] || { echo "FAIL: SSH key must be chmod 600"; exit 1; }
fi

if [[ -f "$BREWFILE" ]]; then
  HOMEBREW_NO_AUTO_UPDATE=1 HOMEBREW_NO_ENV_HINTS=1 brew bundle check --no-upgrade --file="$BREWFILE"
fi
echo "ALL CHECKS PASSED"
