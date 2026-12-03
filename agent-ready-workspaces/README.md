# Organizing messy workspaces so a brand-new agent can navigate them

You commented MESSY, so here's the full breakdown.

**The short version.** AI agents rarely keep your computer organized on their own. Leave them running across personal and work projects without structure, and you end up with duplicate files, random scratch scripts, and buried notes. Design every workspace for a **naive, brand-new agent** that has zero memory of previous chats, so it can find the right file in seconds and put every new file in the right place.

## The "naive agent" test

Whenever you look at a project folder, ask one question:

> **If a brand-new agent opened this folder right now with zero chat history, could it tell what lives here, what is current vs. archived, and where its new output belongs in under 30 seconds?**

If the answer is no, every future session will waste tokens searching, read stale files by mistake, or dump new files at the top level.

## 5 rules to make any workspace agent-ready

1. **One folder per project, clear domain boundaries.** Separate personal work, client work, and code repos into distinct top-level folders so an agent working on one project never scans unrelated files.
2. **Put a short `INDEX.md` (or `README.md`) at every folder level.** Keep it to a one-line map of what each subfolder and key file holds, plus what is current vs. historical. Agents can read a short index once instead of opening many random files.
3. **Update living files in place instead of piling up copies.** Avoid `plan-v2-final-FINAL.md` or daily duplicate status files. Keep one canonical `STATUS.md` or `PLAN.md` and move superseded files into an `archive/` folder.
4. **Separate scratch work from deliverables.** Give agents an explicit `scratch/` or `/tmp` rule so temporary scripts and intermediate dumps never clutter your real folders.
5. **Write down the placement rule in your project instructions file.** Tell the agent where new files go, what folders stay read-only, and to update the folder index whenever it adds or moves a file.

## Minimal folder blueprint (copy for any project)

```text
my-project/
├── INDEX.md          # short map: what this project is, what is current, where things live
├── AGENTS.md         # Rules for any agent working here (where to write, how to verify)
├── docs/             # Specs, research, decisions (one topic per file)
├── deliverables/     # Finished outputs ready to ship or share
├── scripts/          # Reusable automation scripts
└── archive/          # Old versions (out of active search paths)
```

## Copy-paste prompt to tidy an existing workspace

```text
Audit this folder from the perspective of a brand-new agent with zero prior context.
Do not delete or move anything yet.

Report:
1. Loose or duplicate files that make it unclear which version is current.
2. Proposed clean folder structure and which stale files should move to archive/.
3. A draft INDEX.md (about 20 lines) mapping every active folder and canonical file.
4. A short "Where files go" rule block I can paste into my project instructions file.
```

Review the plan first, approve the moves, and then let the agent execute the cleanup.

## Want more like this?

More breakdowns and the full lessons are inside my Skool community, **Agent Architects**: https://www.skool.com/agent-architects
