# Claude's 10 big updates this month: what each one does and how to start

You commented UPGRADE, so here's the full breakdown of everything in the video.

**The short version.** In November 2026 Anthropic shipped 10 updates across Claude, Claude Code and MCP. Claude can install the artifacts it builds as desktop apps. MCP servers can ship skills and run background tasks. Claude Code got Code Mode, `/ship`, `/steward` and `/advisor`. The Claude apps got Sheets and Whiteboards. And Claude can join your video calls. Several of these are beta or experimental, so the status is listed for each one.

| # | Update | Where | Status |
|---|---|---|---|
| 1 | Install artifacts as desktop apps | Claude for Mac and Windows | Beta, rolling out on all plans |
| 2 | Skills over MCP | Claude and Claude Code | Public beta |
| 3 | MCP Tasks (background work) | MCP servers in Claude | Generally available |
| 4 | Code Mode | Claude Code | Experimental, off by default |
| 5 | `/ship` | Claude Code | Available |
| 6 | `/steward` | Claude Code | Available |
| 7 | `/advisor` | Claude Code | Experimental |
| 8 | Claude Sheets | Claude apps | Beta, paid plans |
| 9 | Claude Whiteboards | Claude apps | Beta, paid plans |
| 10 | Claude Meetings | Google Meet | Beta, Team and Enterprise |

## 1. Artifacts install as real desktop apps

In the video: "Claude can now install the artifacts it builds right onto your desktop, as real apps. They run on your plan's usage, and they can use your connectors."

What the docs say ([Install as app](https://claude.com/resources/articles/install-as-app)):

- An installed artifact gets its own icon and window on Mac or Windows. It updates automatically when the artifact is edited.
- Each app can use Claude and your connectors. Requests it makes to Claude count toward your plan's usage limits.
- Three permission levels: **Default** (only what a browser could do), **App permissions** (notifications, always-on-top windows, global shortcuts) and **Full computer access** (run programs, read and change files). Claude asks again after every update. Anthropic doesn't review apps before you install them, so only give full access to apps you trust.
- To start: describe the app, try it as an artifact, click **Install as app**. No packaging, no API key.
- Beta on all plans. On by default for Team (full access off). On Enterprise, off until an owner turns it on.

Full guide: [Install a Claude artifact as a desktop app](../artifact-desktop-app/).

## 2 and 3. MCP's biggest update: skills and background tasks

In the video: "MCP just got its biggest update since it launched. MCP servers can now serve skills and run background tasks."

From Anthropic's announcement ([Skills over MCP, Tasks and more](https://claude.com/resources/articles/skills-over-mcp-tasks-and-more)):

- **Skills over MCP (public beta).** A server can publish skills alongside its tools, so Claude gets the how-to with the tool. Claude loads a skill only when it's needed, and skills update with the server, so there's nothing separate to install. On by default for Pro, Max and Ultra, available to Team once an admin enables it, coming soon to Enterprise.
- **Tasks (generally available).** Tool calls used to have to finish before Claude could move on. With Tasks, a server runs long operations, even full agent loops, in the background while Claude keeps working, then picks up the result.
- Also in the same release: **Elicitation** (a server can pause to ask you for input, like confirming a cost) is generally available, and **File Uploads** is rolling out soon.

Full guide: [Claude connectors now ship skills](../mcp-connector-skills/).

## 4. Code Mode in Claude Code

In the video: "It writes code to call your MCP tools, so you can chain them and filter what comes back."

From the docs ([Code Mode](https://code.claude.com/docs/en/code-mode)): instead of asking for one tool call at a time and reading every result, Claude writes a piece of JavaScript that makes the tool calls, and Claude Code runs it in your session. One piece of code can run calls in parallel, use one result in the next call, and return only the part Claude needs to read.

It's **experimental and off by default** and "may change or be removed in any release." To try it:

```bash
CLAUDE_CODE_EXPERIMENTAL_CODE_MODE=1 claude
```

Full guide: [Claude Code code mode](../claude-code-code-mode/).

## 5 and 6. /ship and /steward

In the video: "Claude Code now has slash ship and slash steward, for shipping your PRs and keeping an eye on them."

From the docs ([/ship and /steward](https://code.claude.com/docs/en/ship-command)):

- **`/ship`** opens a GitHub pull request for your change if your branch doesn't have one, reviews it, then works on feedback and failing checks to get it ready to merge. On the default branch it commits on a new branch first.
- **`/steward`** skips the review and starts a "watch" on a PR that's already open: Claude keeps working on review feedback and failing checks.

Full guide: [Claude Ship: from open PR to ready to merge](../claude-ship/).

## 7. /advisor

In the video: "A session can send its whole transcript to a smarter model and ask for advice on the hard parts."

From the docs ([advisor tool](https://code.claude.com/docs/en/advisor)): you pair your main model with a stronger advisor model. At key moments (before committing to an approach, when an error keeps coming back, before calling a task done) Claude consults it. "The advisor receives the full conversation, including every tool call and result." Set it with `/advisor`, the `advisorModel` setting or the `--advisor` flag.

It's **experimental**, needs a supported provider (the Anthropic API, Claude Platform on AWS, or Claude Models on Google Cloud) and may use more tokens.

Full guide: [Claude Code /advisor](../claude-code-advisor/).

## 8 and 9. Sheets and Whiteboards in the Claude app

In the video: "The Claude desktop app now has native Sheets and whiteboards."

From Anthropic's announcement ([Whiteboards, Sheets and Data](https://claude.com/resources/articles/sheets-whiteboards-data)):

- **Claude Sheets (beta):** Claude builds spreadsheets with tabs, formulas, formatting and drop-downs, edits in the cells and marks each edit. Share them so your team and Claude work on them together. Export to .xlsx or CSV when you need full Excel.
- **Claude Whiteboards (beta):** a shared board where you brainstorm with Claude. Talk through a messy plan and Claude turns it into a board, for example a timeline with owners and dates. Drag a box around part of the board to ask about it, then turn it into a doc or deck.
- Both are on all paid plans, on web, desktop and mobile. On Team they're on by default. On Enterprise an admin turns them on (Organization settings).

## 10. Claude joins your Google Meet

In the video: "Claude can now join your Google Meet, take notes, and build docs while you talk."

From Anthropic's announcement ([Claude Meetings](https://claude.com/resources/articles/claude-meetings)):

- Claude joins the call as a visible participant. Ask it questions out loud or in chat. By default it answers in writing, and it can use your connected tools with your permission.
- It builds docs, whiteboards or other artifacts live while teammates edit them, and writes the notes and action items.
- After the call, notes, action items and artifacts are on the meeting's page in claude.ai. Add Claude to the next meeting from your calendar there.
- Beta, rolling out on Team and Enterprise. Other video platforms are coming soon.

## Where to start

- **On any plan:** install one artifact you already use as an app (update 1).
- **If you use MCP servers:** check whether yours ship skills or Tasks now. Nothing to install on your side (updates 2 and 3).
- **In Claude Code:** try `/ship` on your next branch (update 5). Turn on Code Mode or `/advisor` only for a session where you want to experiment (updates 4 and 7).
- **On a paid plan:** ask Claude for a sheet or a whiteboard instead of a doc (updates 8 and 9).
- **On Team or Enterprise:** add Claude to one internal meeting (update 10).

## Sources

| Update | Source |
|---|---|
| 1. Install as app | [Claude: Install as app](https://claude.com/resources/articles/install-as-app), [Help: install an artifact as an app](https://support.claude.com/en/articles/18516354-install-an-artifact-as-an-app) |
| 2 and 3. Skills over MCP, Tasks, Elicitation, File Uploads | [Claude: Skills over MCP, Tasks and more](https://claude.com/resources/articles/skills-over-mcp-tasks-and-more) |
| 4. Code Mode | [Claude Code docs: Code Mode](https://code.claude.com/docs/en/code-mode) |
| 5 and 6. /ship and /steward | [Claude Code docs: /ship and /steward](https://code.claude.com/docs/en/ship-command) |
| 7. /advisor | [Claude Code docs: advisor tool](https://code.claude.com/docs/en/advisor) |
| 8 and 9. Sheets and Whiteboards | [Claude: Whiteboards, Sheets and Data](https://claude.com/resources/articles/sheets-whiteboards-data) |
| 10. Meetings | [Claude: Claude Meetings](https://claude.com/resources/articles/claude-meetings) |

Docs checked on Nov 29, 2026. Beta and experimental features change often, so check the links before you rely on a detail.

## Want more like this?

More agent breakdowns and the full lessons are inside my Skool community, **Agent Architects**: https://www.skool.com/agent-architects
