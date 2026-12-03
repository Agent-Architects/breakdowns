# Claude Code /status and /doctor: weekly config health audit

You commented STATUS, so here's the full breakdown and the drop-in weekly audit skill.

**The short version.** You can think of `/status` (and `/doctor` for the full diagnostic pass) as the health check for your Claude Code setup. Over a few weeks of adding hooks, skills, plugins, and MCP servers, things can break without an obvious error. Turning that check into a weekly scheduled skill catches broken configs before they silently wreck your workflows.

## What breaks when you don't check

When you run Claude Code every day, your setup drifts in four places:

1. **Broken hooks.** A shell script moved, lost execute permissions, timed out, or has invalid JSON in `settings.json`. Hooks that fail may not run as intended, and you may not notice.
2. **Broken skills.** Frontmatter typos, missing `SKILL.md` files, bad symlinks, or stale paths inside skill instructions mean Claude never loads the skill when you expect it to.
3. **Broken MCP configs.** Expired OAuth tokens, dead stdio binaries, changed env var names, or unreachable URLs leave tools missing from your sessions.
4. **Conflicting plugins and settings.** Old user-level or project-level overrides in `~/.claude/settings.json` and `.claude/settings.local.json` shadow newer rules.

## Interactive check vs. headless weekly audit

| What you want | Command | What it covers |
|---|---|---|
| Quick in-session check (shown in the video) | `/status` | Opens the Status tab: version, model, account, and connectivity |
| Full interactive config audit | `/doctor` | Setup checkup: installation, settings, extensions and `CLAUDE.md` problems; proposes fixes you confirm |
| Headless scheduled audit (for cron / launchd) | `claude doctor` + `claude mcp list` | `claude doctor` prints read-only install and settings diagnostics; MCP server status comes from `claude mcp list` |

Run `/status` and `/doctor` inside a Claude Code session right now. Look at every warning it prints. Fix the dead ones before you automate the check.

## The weekly audit skill (`SKILL.md`)

Drop this into `~/.claude/skills/claude-config-audit/SKILL.md` (so it works across all your projects). A copy is also included in this folder as [`SKILL.md`](SKILL.md).

```markdown
---
name: claude-config-audit
description: Weekly health audit of your Claude Code setup. Runs claude doctor, checks MCP servers, validates settings.json and hooks, and inspects skill folders for broken symlinks or missing frontmatter.
---

# Claude Code Weekly Config Audit

Run a read-only audit of the local Claude Code configuration and report every broken or stale item. Do not modify config files unless the user approves the fixes.

## Checks to run

1. **Core diagnostics**
   - Run `claude doctor` and capture all warnings and errors.
   - Run `claude mcp list` to verify every configured MCP server connects cleanly.

2. **Settings and hooks**
   - Validate JSON syntax in `~/.claude/settings.json`, `~/.claude/settings.local.json`, and project `.claude/settings.json` (if present).
   - For every hook command referenced in settings, verify the target script or binary exists and is executable.

3. **Skills inventory**
   - Scan `~/.claude/skills/` and project `.claude/skills/`.
   - Flag broken symlinks, folders missing `SKILL.md`, and `SKILL.md` files missing valid YAML frontmatter (`name` and `description`).

4. **Summary report**
   - Group findings into **Broken (fix now)**, **Warnings (review)**, and **Clean**.
   - For each broken item, print the exact file path, what failed, and the minimal fix to run.
   - If everything passes, report `ALL GREEN` with the check timestamp and counts (hooks, skills, MCP servers).
```

## Put it on a weekly schedule

You have two simple ways to run this every week:

### Option 1: Claude Code Desktop scheduled task

Claude Code Desktop scheduled tasks run on your machine, so they can see `~/.claude`. Cloud scheduled tasks run on a fresh clone and cannot read your local config, so use a local task for this audit. Open a local Desktop session and tell it:

> Schedule a weekly task every Monday at 9:00 AM that invokes my `claude-config-audit` skill and sends me a short summary of any broken hooks, skills, or MCP servers.

### Option 2: Local `cron` (Mac / Linux)

Run `crontab -e` and add a weekly job that writes the report to a log file (or pipes it to your notification script):

```bash
0 9 * * 1 /usr/local/bin/claude -p "Run the claude-config-audit skill and output only the summary report." --add-dir ~/.claude --allowedTools "Bash(claude doctor)" "Bash(claude mcp list)" "Bash(ls *)" "Bash(test *)" "Bash(python3 -m json.tool *)" "Bash(find *)" "Read" > "$HOME/.claude/last-config-audit.md" 2>&1
```

Replace `/usr/local/bin/claude` with the absolute path from `which claude` (cron does not load your shell PATH), then run the command once in your terminal to test it before you rely on the schedule. Keep the scheduled run read-only so an unattended check never edits your settings without your review.

## Quick manual verification

1. Run `/status` and `/doctor` interactively once to establish a clean baseline.
2. Run the headless command once in your terminal (`claude -p ...`) and read `~/.claude/last-config-audit.md`.
3. Intentionally check one known hook path and one MCP server to confirm both appear in the report.

## Want more like this?

More breakdowns and the full lessons are inside my Skool community, **Agent Architects**: https://www.skool.com/agent-architects
