#!/bin/bash
# A fuel gauge for Claude Code: how much of the plan limits is used, and how much this chat carries.
# The limits are only known after the first reply, so until then it shows "--", never a made-up 0%.
#
# Turn it on (needs jq):
#   1. Save this file as ~/.claude/gauge.sh
#   2. Run: chmod +x ~/.claude/gauge.sh
#   3. Add this to ~/.claude/settings.json, inside the outer { }:
#        "statusLine": { "type": "command", "command": "~/.claude/gauge.sh" }
#   4. Start Claude Code. The gauge appears under the input box.
input=$(cat)
echo "$input" | jq -r 'def pc: if . == null then "--" else "\(round)%" end;
  "5h \(.rate_limits.five_hour.used_percentage | pc) · week \(.rate_limits.seven_day.used_percentage | pc) · chat \((.context_window.total_input_tokens // 0) / 1000 | round)k"'
