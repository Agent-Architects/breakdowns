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
