# Treat your agent skills like a science experiment (inputs vs. outputs)

You commented OBSERVE, so here's the full breakdown.

**The short version.** When you prompt an agent casually every time ("vibe coding" or "vibe business"), you can't tell why Monday's output was great and Tuesday's output broke. Turning repeatable workflows into written **skills** gives you fixed inputs. Now you can observe the exact correlation between what is written in the skill file and what the agent produces, and improve the workflow systematically over time.

## Vibe prompting vs. skill-driven workflows

| Approach | What goes in | What happens when output is bad | Next run |
|---|---|---|---|
| **Vibe prompting** | Whatever you typed off the top of your head | You argue with the agent in chat until it fixes this one output | Same mistake is likely to happen again next week |
| **Standardized skill** | A versioned skill file (`SKILL.md`) with clear steps and checks | You trace the defect back to a missing or vague line in the skill and edit the skill | Future runs should improve, and you can check that they do |

## The 4-step scientific loop for any skill

1. **Freeze the input (`SKILL.md`).** Write down the workflow once: inputs required, steps to follow, constraints, and what a good output looks like.
2. **Run it and observe the output.** Let the agent execute the skill on a real task without hovering or manually steering mid-run.
3. **Correlate defects to inputs.** When something comes out wrong (wrong format, skipped check, bad tone, missed edge case), ask: *which line in the skill was missing, ambiguous, or contradictory?*
4. **Edit one thing and re-test.** Update the skill file with the specific rule or check, keep the skill concise (cut dead instructions that don't change behavior), and run it on the next real task to confirm the defect is gone.

## Minimal `SKILL.md` template (works in any harness)

```markdown
---
name: <short-kebab-name>
description: <One sentence describing when the agent should use this workflow.>
---

# <Workflow Name>

## Inputs required
- <File, URL, or data the agent must read before starting>

## Steps
1. <Concrete step 1>
2. <Concrete step 2>
3. <Concrete step 3>

## Hard rules (never violate)
- <Constraint learned from real failures>

## Done check (verify before replying)
- [ ] <Observable check 1>
- [ ] <Observable check 2>
```

## Copy-paste post-run improvement prompt

After a skill produces a flawed output, run this instead of only fixing the output:

```text
The output from <SKILL_PATH> had this defect: <DESCRIBE DEFECT>.
Read <SKILL_PATH> and identify why the current instructions allowed that defect.
Propose the smallest edit to <SKILL_PATH> (either a clearer rule or an explicit done-check) that prevents this class of error on future runs without bloating the file.
```

## Want more like this?

More breakdowns and the full lessons are inside my Skool community, **Agent Architects**: https://www.skool.com/agent-architects
