---
name: workspace-tidiness
description: Keep working folders navigable when creating, editing, organizing or handing off files. Maintain linked Markdown indexes in authorized work areas. Respect existing repositories and shared folders.
---

# Workspace tidiness

Keep the user's work easy to find. Finish the requested task first, then leave a clear route from the working folder to its deliverables.

## Choose the boundary

Use the folder the user designated for this work. Follow local instructions, naming conventions and permissions. If the working area is unclear, limit changes to your own deliverables and ask before reorganizing existing material.

- **Dedicated workspace** — Maintain a lowercase `index.md` at the root and in every working subfolder you manage. Repair missing or stale indexes within that scope as you go.
- **Shared folder** — Work inside your assigned area. Preserve other people's organization and hand-written notes. If the shared root is outside your scope, start the index in your own folder.
- **Code repository** — Follow the project's layout. Keep scratch work outside the repository. Only add indexes to code folders when explicitly requested. If the project already uses README files or another navigation system, maintain that system within scope.
- **Read-only access or review request** — Report gaps and suggested changes without writing anything.

Never treat a home directory, entire drive or parent folder as the workspace by default. Skip version control internals, installed tools, dependencies, caches and generated trees. Do not follow symlinks into other areas.

## Organize files

Group related files by topic. Keep required root files where they belong. Reuse existing folders before creating new ones. When useful, use `media/` for recordings and screenshots, `temp/` for disposable work and `archive/` for superseded material worth retaining. Create only folders you need.

Preserve user data, existing links and files in use. Remove only your own confirmed disposable files when permitted and no longer needed. Before moving existing work, check ownership, active use and references. Ask before destructive changes or major reorganizations. If uncertain, leave files in place and explain the issue.

## Maintain navigation

Give each index a short purpose statement. Link to each managed child folder's index and describe relevant files with relative Markdown links. Identify the current deliverable where useful. Keep private information and secrets out of indexes. Preserve existing text when updating an index. If the filename conflicts with an existing directory or differently cased file, leave it intact and report the conflict.

Update affected links after additions, removals, renames or purpose changes. Ordinary content edits need no index churn.

Example for a workspace containing a research folder and a decision document:

```markdown
# Product review

Start with the [decision](decision.md) for the agreed scope.
- [Research](research/index.md) covers interviews and source notes.
```

In `research/index.md`, a link to `[Interview notes](interviews.md)` resolves inside that folder. A link back to `[Product review](../index.md)` resolves at the root.

## Verify before finishing

Start at the root index and follow links to the deliverables. Check filenames, exact case, relative paths and missing child indexes. Confirm that only authorized files changed. Report any gaps you could not safely resolve. If you lack file tools, provide proposed index text and clearly state that no files changed.
