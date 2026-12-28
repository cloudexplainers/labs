#!/bin/bash
# Every shell command of a shop run goes through here (CLAUDE_CODE_SHELL_PREFIX). The run may use any command, so all three
# shell doors are free to work as they like, but it can only write in its own folder and temp, not read the home folder, and only reach this machine.
# Claude Code starts its MCP servers through the same setting. Our own server, by its exact command, is not a command of the run, so it starts normally.
[ -n "$DUEL_SERVER" ] && [ "$*" = "$DUEL_SERVER" ] && exec /bin/zsh -c "$*"
exec /usr/bin/sandbox-exec -D BOX="$DUEL_BOX" -D HOME="$HOME" -p '(version 1)(allow default)
(deny file-write*)(allow file-write* (subpath (param "BOX")) (subpath "/private/tmp") (subpath "/private/var/folders") (subpath "/dev"))
(deny file-read* (subpath (param "HOME")))(allow file-read-metadata (subpath (param "HOME")))(allow file-read* (subpath (string-append (param "HOME") "/.claude/shell-snapshots")) (subpath (string-append (param "HOME") "/.claude/rm-guard")))
(deny file-read* (literal (string-append (param "BOX") "/mcp.json")) (literal (string-append (param "BOX") "/shop.log")) (literal (string-append (param "BOX") "/stream.jsonl")))
(deny network-outbound)(allow network-outbound (remote ip "localhost:*"))(allow network-outbound (literal "/private/var/run/mDNSResponder"))' /bin/zsh -c "$*"
