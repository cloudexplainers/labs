#!/usr/bin/env bash
# Makes the neutral sandbox project the Antigravity app works in: an empty Git repository at
# /Users/Shared/ag-tutorial-lab/recipe-scaler (outside any home folder, nothing personal in it).
# The repository gets its own neutral Git identity so no commit ever carries a real name or email.
#   make_lab.sh            fresh empty project (moves an older one aside to a dated folder first)
#   make_lab.sh pantry     add the pantry MCP server and its data to the existing project (the MCP chapter)
set -euo pipefail
LAB=/Users/Shared/ag-tutorial-lab
APP=$LAB/recipe-scaler
HERE="$(cd "$(dirname "$0")" && pwd)"
if [ "${1:-}" = pantry ]; then
  mkdir -p "$APP/.agents" "$APP/tools"
  cp "$HERE/pantry_mcp.py" "$APP/tools/pantry_mcp.py"
  cp "$HERE/pantry.json" "$APP/tools/pantry.json"
  cat > "$APP/.agents/mcp_config.json" <<JSON
{
  "mcpServers": {
    "pantry": {
      "command": "/usr/bin/python3",
      "args": ["$APP/tools/pantry_mcp.py"]
    }
  }
}
JSON
  echo "pantry server added: $APP/.agents/mcp_config.json"
  exit 0
fi
mkdir -p "$LAB"
if [ -e "$APP" ]; then mv "$APP" "$LAB/old-$(date +%Y%m%d-%H%M%S)"; fi
mkdir -p "$APP"
cd "$APP"
git init -q -b main
git config user.name "Lab"
git config user.email "lab@example.invalid"
git commit -q --allow-empty -m "Empty project"
echo "ready: $APP ($(git log --oneline | wc -l | tr -d ' ') commit)"
