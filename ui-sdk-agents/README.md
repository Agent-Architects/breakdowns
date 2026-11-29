# UI SDK: give agents a native way to use your website

You commented UISDK, so here's the full breakdown on how to start building it into your own websites.

**The short version.** Today an agent uses a website the way a person does: it takes screenshots or reads the page, then clicks and types. That costs a lot of tokens. UI SDK (from shadcn, published by Vercel Labs) puts three tools inside your page instead: `snapshot`, `query` and `act`. The agent reads your components as a structured list and calls their actions directly. On their own benchmark, a settings screen took 2 tool calls instead of 17. The catch: it only works on sites built with UI SDK components.

## The problem

In the video I say: "Right now, to use a website, your agents have to take screenshots, do artificial mouse clicks and keystrokes, which consumes a lot of tokens."

UI SDK's docs describe the same setup for the libraries it was compared against: the agent "reads the page's accessibility tree, then clicks and types" ([UI SDK agents docs](https://ui-sdk.dev/docs/agents)). Every click is a tool call, and every page read is a lot of text.

## The three tools

Your page creates an agent bridge with `createAgent()`. The bridge gives an agent three tools ([Connect an Agent](https://ui-sdk.dev/docs/agents/connect-an-agent)):

| Tool | What it gives the agent |
|---|---|
| `snapshot` | A structured list of every UI SDK component on the page: what it is, its label, its current value and the actions it supports right now. Not a screenshot |
| `query` | The choices inside one component, like every country in a country selector. Up to 50 at a time, with paging |
| `act` | Runs actions on components, the way a person would change them, in order, in one call |

Here's what `snapshot` returns for a text field labeled "Project name":

```json
{
  "ref": "c1",
  "component": "input",
  "label": "Project name",
  "value": "Apollo",
  "actions": ["setValue", "clear"]
}
```

And here's the agent renaming it:

```ts
await agent.act({
  steps: [{ ref: "Project name", action: "setValue", args: ["Atlas"] }],
})
```

The change goes through the component's own API and its change callback, with `source: "agent"`, so your app knows an agent did it.

`query` on a Select labeled Region:

```ts
const found = await agent.query({ within: "Region", text: "Europe" })
```

It returns the matching choices, each with a `value` and `label`. It doesn't open the dropdown unless you pass `closed: true`.

## The benchmark

UI SDK's team gave an agent one task on a project settings screen: rename the project, change its visibility, update two members and the notification settings, then save. Same screen, built with UI SDK and with other component libraries ([benchmark](https://ui-sdk.dev/docs/agents)).

React results:

| | Base UI + browser tools | Ark UI + browser tools | UI SDK + agent bridge |
|---|---|---|---|
| Tool calls | 17 | 19 | **2** |
| Tokens | 291.1k | 330.3k | **21.8k** |
| Time | 56 s | 58 s | **13 s** |
| Cost | $0.138 | $0.143 | **$0.021** |

Vue and Svelte came out the same way: 17 calls in the browser, 2 with the bridge. Medians of three runs, Sonnet through Claude Code, every run completed the task.

One line from the same page matters: "We also ran the ui-sdk screen with browser tools. It took about as much as the other libraries, so the difference comes from the tools." The win is the bridge, not the components. This is their benchmark, not mine. It's in the repo if you want to run it ([benchmarks/agent](https://github.com/vercel-labs/ui/tree/main/benchmarks/agent)).

## The tools live in the page

The bridge runs inside your website. With `registerTools`, the page publishes `snapshot`, `query` and `act` to the browser through WebMCP (`document.modelContext`) ([WebMCP docs](https://ui-sdk.dev/docs/agents/connect-an-agent/webmcp)).

That's the part I say works in ChatGPT today. The UI SDK guide walks through it: in the ChatGPT desktop app, start a Work conversation with a model that supports site tools, open the built-in browser and go to your page. Under **Site tools** in the address bar you'll see `snapshot`, `query` and `act` ([UI SDK guide](https://ui-sdk.dev/docs/agents/connect-an-agent/guide)). OpenAI's docs say the same: if the page offers site tools, the agent "can discover and use the relevant actions in the website you're viewing" ([ChatGPT site tools](https://learn.chatgpt.com/docs/webmcp)).

So the agent doesn't need a plugin or an MCP server for your site. It finds the tools when it opens the page. A few conditions from those docs:

- **Site tools** has to be on in ChatGPT (Settings, Browser, Permissions, Enable site tools).
- The model and workspace have to support it. OpenAI's page lists which.
- Open the app as the page itself. ChatGPT doesn't find tools inside an iframe.
- In a browser without `document.modelContext.registerTool`, `registerTools` does nothing. Your own agent can still call the bridge directly.

## The catch

The site has to be built with UI SDK for any of this to work. The bridge only sees UI SDK components (and ones you build with its `definePrimitive`). A random website gives your agent nothing. That's why this is about how you build your own sites, not a tool you point at someone else's.

It's also in beta: "some APIs may still change" ([announcement](https://ui-sdk.dev/docs/core/changelog/introducing-ui-sdk)). On npm today, `latest` is `0.1.0-beta.17` and the `beta` tag is `0.1.0-beta.19`.

## How to start implementing it

This is the official guide, shortened ([UI SDK guide](https://ui-sdk.dev/docs/agents/connect-an-agent/guide)). It builds a small React app with one Select, drives it from the console, then from ChatGPT.

**1. Create the app and install UI SDK**

```bash
npm create vite@latest agent-demo -- --template react-ts
cd agent-demo
npm install
npm install @ui-sdk/react @ui-sdk/core
```

Vue, Svelte, Solid and Web Components use `@ui-sdk/vue`, `@ui-sdk/svelte`, `@ui-sdk/solid` and `@ui-sdk/web` instead.

**2. Use a UI SDK component with a clear label**

```tsx
import { Select, SelectContent, SelectItem, SelectLabel, SelectTrigger, SelectValue } from "@ui-sdk/react/select"

const regions = [
  { value: "europe", label: "Europe" },
  { value: "north-america", label: "North America" },
  { value: "asia-pacific", label: "Asia Pacific" },
]

function App() {
  return (
    <Select defaultValue="europe" items={regions}>
      <SelectLabel>Region</SelectLabel>
      <SelectTrigger><SelectValue /></SelectTrigger>
      <SelectContent>
        {regions.map((r) => <SelectItem key={r.value} value={r.value}>{r.label}</SelectItem>)}
      </SelectContent>
    </Select>
  )
}

export { App }
```

The label is how both screen readers and agents find the component. Components come unstyled, so use your own CSS (the guide has a few lines).

**3. Create the bridge before the page renders**

```ts
// src/agent.ts
import { createAgent } from "@ui-sdk/react/agent"

const agent = createAgent()
Object.assign(window, { agent })   // so you can try it in the console

export { agent }
```

Import `./agent` at the top of `src/main.tsx`, before rendering.

**4. Try it from the browser console**

```js
window.agent.snapshot()
await window.agent.query({ within: "Region" })
await window.agent.act({ steps: [{ ref: "Region", action: "setValue", args: ["north-america"] }] })
```

The Select should switch to North America.

**5. Publish the tools to the browser's agent**

```ts
// src/agent.ts
import { createAgent, registerTools } from "@ui-sdk/react/agent"

const agent = createAgent()

const unregister = registerTools(agent, {
  allow: (step) => step.action !== "press" || confirm(`Press ${step.args[0]}?`),
})

export { agent }
```

That `allow` asks you before the browser's agent presses any button.

**6. Open it in ChatGPT**

Keep the dev server running, open `http://localhost:5173` in the ChatGPT desktop app's built-in browser, check **Site tools**, then try:

```text
Find this page's WebMCP tools, check the available regions, and select
Asia Pacific. Use the tool result to confirm the selected value.
```

**Your own agent instead of ChatGPT.** `agentTools` gives you the three tools with names, descriptions and JSON Schemas. Register them with your model SDK and route each call to the matching method on `agent` ([Connect an Agent](https://ui-sdk.dev/docs/agents/connect-an-agent)). If your model runs on a server, the docs show how to send the calls to the page ([Run the Model on Your Server](https://ui-sdk.dev/docs/agents/connect-an-agent/run-on-your-server)).

## Extra: not in the video, worth knowing before you ship

Two things I didn't cover on camera.

**Permissions.** With no `allow` callback, the bridge accepts every supported action. You can restrict it, ask the person first, and mark controls that always need a person ([Permissions](https://ui-sdk.dev/docs/agents/connect-an-agent/permissions)):

```tsx
<Button data-agent-confirm="Charges $20 to your card for 1,000 credits" onClick={buyCredits}>
  Buy credits
</Button>
```

Without an `allow`, an agent pressing that fails with `Needs a person: ...`. An `allow` that returns `true` without reading `step.confirm` says yes for the person, so check it in every `allow` you write. `data-agent-hidden` keeps a section out of the agent's view entirely. `data-agent-secret` redacts a field's value (the agent can still type into it).

**A skill for building components.** For components UI SDK doesn't ship (a rating, a stepper, an emoji picker), there's a skill that teaches your agent to build them from UI SDK's behaviors ([Skills](https://ui-sdk.dev/docs/agents/skills)):

```bash
npx skills@latest add vercel-labs/ui --skill ui-sdk
```

## Copy-paste prompt: add the agent bridge to your app

Run this in your project with your coding agent.

```text
I want agents to be able to use this web app through UI SDK's agent
bridge (snapshot, query, act) instead of screenshots and clicks.

Don't change anything yet. First report:
1. Which framework this app uses, and whether it's one UI SDK supports
   (React, Vue, Svelte, Solid, Web Components).
2. Read the current UI SDK docs before answering anything else:
   https://ui-sdk.dev/llms.txt, then the Agents docs it links to.
   Note the version on npm and that it's in beta.
3. List the screens and components an agent would most need (forms,
   selects, settings, tables). For each, say whether a UI SDK
   component replaces it directly or needs a custom primitive.
4. List every control an agent must never use without a person
   (payments, deletes, sending messages) and the data it should never
   see (secrets, recovery codes).

Then propose a plan for ONE screen only:
- swap its components for UI SDK ones, keeping our styles
- give every component a clear accessible label
- create the bridge with createAgent before the page renders
- an allow callback that refuses anything not on an explicit list,
  data-agent-confirm on risky controls, data-agent-hidden and
  data-agent-secret where needed
- registerTools for WebMCP, with an allow that never answers for the
  person on a confirm step
- a test that calls snapshot, query and act on that screen and checks
  the values that actually stuck

Wait for my OK before you change any code.
```

## What goes wrong

- **Expecting it to work on any website.** Only sites built with UI SDK expose the tools.
- **Unlabeled components.** The agent finds components by label. No label, no reliable target.
- **Testing the components with browser tools and expecting savings.** Their own benchmark says the savings come from the bridge.
- **An `allow` that always returns `true`.** It approves confirm steps on the person's behalf.
- **Assuming ChatGPT sees it.** Site tools has to be on, the model and workspace have to support it, and the page can't be in an iframe.
- **Pinning to an old beta.** APIs can still change. Read the docs for the version you installed (`node_modules/@ui-sdk/<framework>/docs/llms.txt`).

## Sources

| Claim | Source |
|---|---|
| Browser tools read the accessibility tree then click and type; snapshot JSON example; benchmark tables, method and "the difference comes from the tools" | [UI SDK: Built for Agents](https://ui-sdk.dev/docs/agents) |
| createAgent, snapshot, act, query (50 items, `closed: true`), agentTools, source "agent", your own components | [Connect an Agent](https://ui-sdk.dev/docs/agents/connect-an-agent) |
| Vite steps, console calls, registerTools, ChatGPT desktop app built-in browser and Site tools, iframe and settings requirements | [UI SDK guide](https://ui-sdk.dev/docs/agents/connect-an-agent/guide) |
| registerTools through document.modelContext, does nothing without it | [UI SDK WebMCP](https://ui-sdk.dev/docs/agents/connect-an-agent/webmcp) |
| ChatGPT discovers and uses site tools on the page you're viewing | [ChatGPT site tools (WebMCP)](https://learn.chatgpt.com/docs/webmcp) |
| allow, data-agent-confirm and "Needs a person", data-agent-hidden, data-agent-secret | [Permissions](https://ui-sdk.dev/docs/agents/connect-an-agent/permissions) |
| Skill install command | [Skills](https://ui-sdk.dev/docs/agents/skills) |
| Beta, "some APIs may still change" | [Introducing UI SDK](https://ui-sdk.dev/docs/core/changelog/introducing-ui-sdk) |
| Repo, Apache-2.0, benchmark code | [vercel-labs/ui](https://github.com/vercel-labs/ui) |
| npm versions (latest beta.17, beta tag beta.19) | npm registry, `@ui-sdk/core` |

Docs checked on Nov 29, 2026. UI SDK is in beta and changes weekly, so check the links before you rely on a detail.

## Want more like this?

More agent breakdowns and the full lessons are inside my Skool community, **Agent Architects**: https://www.skool.com/agent-architects
