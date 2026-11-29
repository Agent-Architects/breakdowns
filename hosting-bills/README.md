# Plug-and-play hosting vs your own server: what the bills look like as you grow

You commented BILLS, so here's the full breakdown.

**The short version.** Services like Vercel and Supabase do a lot of work so you can ship an app in minutes, and your agent can drive them through their CLI or MCP. That convenience is what you pay for. Each one has a free tier, then a flat monthly fee, then meters for traffic, compute, users and storage that keep climbing as your app grows. A blank-slate option (Cloudflare's developer platform, or your own VPS, a virtual private server) asks you to set more up yourself, but the price per unit is lower and on a VPS the bill is mostly flat. Start plug-and-play, watch the meters, and move the expensive parts once you actually have the users.

## Writing vs running vs hosting

In the lesson I split it like this: your agent writes the code, the code has to run somewhere, and hosting is where it runs for your users. On your laptop it's free. The moment strangers use it, someone's computer has to be on all the time, and that's the bill.

What I say in the lesson: "If you're a beginner, it can be really helpful to start with those plug-and-play services and just connect their CLI or MCP to your agent to make hosting your app super easy, so you can get it out to users really quickly to start using and iterating. But once you start growing your app and getting hundreds or thousands of users, the bills on these platforms can get extreme."

## The two kinds of hosting

| | Plug-and-play (Vercel, Supabase) | Blank slate (Cloudflare, a VPS) |
|---|---|---|
| What you get | Push code, get a live URL. Database, auth, storage and deploys come set up | Building blocks (Cloudflare) or an empty Linux machine (VPS) |
| Who does the ops | Mostly them: servers, scaling, deploys | You and your agent do more of it. On a VPS, all of it |
| How you pay | Free tier, then a monthly fee plus usage meters | Cloudflare: small fee plus cheap meters. VPS: a fixed monthly price per server |
| Agent access | Official CLI and MCP server | Cloudflare has a CLI and MCP. A VPS is just SSH |
| Best for | First projects, prototypes, getting users fast | Apps you plan to scale, steady traffic, cost control |

## What the plug-and-play bill looks like as you grow

These are the published numbers on the vendors' own docs. Prices are USD and exclude tax unless noted.

### Vercel (hosting your frontend and server functions)

- **Hobby is free** with monthly limits, for example 100 GB of Fast Data Transfer, 1,000,000 function invocations and 4 hours of Active CPU. If you go over on Hobby, "in most cases" you wait until 30 days have passed before you can use that feature again ([Hobby plan](https://vercel.com/docs/plans/hobby)).
- **Pro is $20/month** per team, which includes one deploying seat and $20 of usage credit. Extra seats that can deploy are **$20/month each** ([Pro plan](https://vercel.com/docs/plans/pro-plan)).
- Once the credit is used, Vercel "switches your team to on-demand usage." Function compute is billed per Active CPU hour ($0.128 in Washington D.C., up to $0.221 in São Paulo) and per GB-hour of memory ([Functions pricing](https://vercel.com/docs/functions/usage-and-pricing)). Invocations past the included amount are $0.60 per million.
- Pro includes a Flat Rate CDN tier of 1M CDN requests and 1 TB of data transfer a month. Bigger tiers are $20, $100 and $300 a month ([Flat Rate CDN](https://vercel.com/docs/pricing/flat-rate-cdn)).
- Add-ons stack on top, like password protection at $20 per project per month or SAML SSO at $300/month ([Pro plan](https://vercel.com/docs/plans/pro-plan)).

### Supabase (your database, auth and storage)

- **Free** gives you 2 active projects, a 500 MB database per project and 50,000 monthly active users. "Free projects are paused after 1 week of inactivity" ([pricing](https://supabase.com/pricing)).
- **Pro is $25/month** per organization, plus compute for every project. Paid plans include $10 of compute credits, which covers one Micro project ([compute usage](https://supabase.com/docs/guides/platform/manage-your-usage/compute)). Supabase's own example: one Small project is $25 + $15 - $10 = **$30/month**. Three Small projects is **$60/month**. Their docs warn: "Each project you launch increases your monthly Compute costs" ([billing](https://supabase.com/docs/guides/platform/billing-on-supabase)).
- Compute goes up in steps: Micro ~$10/month (1 GB RAM), Small ~$15 (2 GB), Medium ~$60 (4 GB), Large ~$110 (8 GB, 2 dedicated vCPUs), and on up to 16XL at ~$3,730 ([compute and disk](https://supabase.com/docs/guides/platform/compute-and-disk)).
- Pro usage past the included quota ([billing](https://supabase.com/docs/guides/platform/billing-on-supabase)):

| Meter | Included on Pro | Then |
|---|---|---|
| Egress | 250 GB | $0.09 per GB |
| Database size | 8 GB per project | $0.125 per GB |
| Monthly active users | 100,000 | $0.00325 per MAU |
| Storage | 100 GB | $0.021 per GB |
| Edge Function invocations | 2 million | $2 per million |
| Realtime messages | 5 million | $2.50 per million |

To make that concrete (my arithmetic from the table, not a Supabase quote): an app with 200,000 monthly active users pays for 100,000 extra MAU, which is 100,000 x $0.00325 = **$325/month for auth alone**, before compute, egress and storage.

### Why it feels fine and then doesn't

Each meter is small on its own. The problem is that you're paying several of them at once (seats, compute, traffic, users, storage, add-ons), every new project adds its own compute, and they all grow with usage. At a few hundred users you'll likely sit inside the free tier or the base fee. At thousands of active users, the meters are the bill.

## What blank slate costs

### Cloudflare's developer platform

In the lesson I put Cloudflare with the blank-slate options. It's still a service, but you assemble the pieces yourself (Workers for code, D1 for a database, R2 for files) and the units are priced low.

- **Workers Paid is a $5/month minimum** per account. It includes 10 million requests and 30 million CPU milliseconds a month, then $0.30 per extra million requests and $0.02 per extra million CPU milliseconds. Requests to static assets are free and unlimited ([Workers pricing](https://developers.cloudflare.com/workers/platform/pricing/)).
- Cloudflare's own example: a Worker serving 100 million requests a month at 7 ms of CPU each comes to **$45.40/month** ([Workers pricing](https://developers.cloudflare.com/workers/platform/pricing/)).
- D1 (SQLite databases) on the paid plan includes 25 billion rows read and 50 million rows written a month, and 5 GB of storage, then $0.75 per GB-month ([D1 pricing](https://developers.cloudflare.com/d1/platform/pricing/)). There are no egress or bandwidth charges for data accessed from D1.

### Your own VPS

A VPS is a rented Linux machine. You pay for the box, not per request or per user.

- Hetzner Cloud shared servers start at **€5.49/month excl. VAT** (Regular Performance) and dedicated-vCPU servers at €36.99/month ([Hetzner Cloud](https://www.hetzner.com/cloud/)).
- Billing is hourly with a monthly cap: "Your server's bill will never exceed its monthly price cap." But they bill each server "until you choose to delete them. Even if you aren't actively using your server" ([Hetzner billing FAQ](https://docs.hetzner.com/cloud/billing/faq/)).
- You can run the same stack yourself. Supabase documents self-hosting with Docker for when you "need full control over your data" ([Supabase self-hosting](https://supabase.com/docs/guides/self-hosting)).

I didn't put a traffic allowance for Hetzner here because the plan table on their page isn't readable without a browser. Check it before you size a box.

## The trade-off

| You save | You take on |
|---|---|
| A flat monthly price instead of per-user and per-GB meters | Security updates, firewall, SSH keys |
| No seat fees, no per-project compute | Backups and restores (test the restore) |
| You pick the hardware | Uptime: if the box dies at 3 AM, it's yours |
| Easy to move between providers | Scaling past one box, load balancing |
| Full control of your data | Monitoring and logs |

An agent can do a lot of the right-hand column for you now, which is the whole reason this switch is worth it earlier than it used to be. My agents already rent and set up their own Linux boxes: [My agents rent their own computers](../agents-rent-vms/). To reach a private box without opening it to the internet, see [Tailscale: your own private cloud](../tailscale-private-cloud/).

## When to use which

- **Weekend project or first app:** plug-and-play free tiers. Ship it, get feedback.
- **First real users, small team:** stay plug-and-play on the base paid plan. $20 to $50 a month is cheaper than your time.
- **Thousands of active users or heavy traffic:** check which meter is growing fastest, then move that part. Often that's the database or the server functions, not the static site.
- **You already know it's going to be big:** start on a blank slate so you don't have to migrate later.

You don't have to move everything at once. A common split is static frontend on a CDN, app server and Postgres on a VPS.

## Let your agent do the hosting

All three services have an official CLI and an MCP server your agent can use:

- **Vercel:** the `vercel` CLI ([Vercel CLI](https://vercel.com/docs/cli)) and Vercel MCP at `https://mcp.vercel.com` for projects, deployments and docs ([Vercel MCP](https://vercel.com/docs/agent-resources/vercel-mcp)).
- **Supabase:** the `supabase` CLI ([Supabase CLI](https://supabase.com/docs/guides/local-development/cli/getting-started)) and the hosted MCP at `https://mcp.supabase.com/mcp`, for example `claude mcp add --scope project --transport http supabase "https://mcp.supabase.com/mcp"`. You can scope it with `?project_ref=<id>` and `?read_only=true`. Supabase's own warning: production projects "can contain sensitive data," so scope the server and turn on read-only mode before you connect one ([Supabase MCP](https://supabase.com/docs/guides/ai-tools/mcp)).
- **Cloudflare:** the `wrangler` CLI ([Wrangler](https://developers.cloudflare.com/workers/wrangler/)) and the Cloudflare API MCP at `https://mcp.cloudflare.com/mcp` ([Cloudflare MCP servers](https://developers.cloudflare.com/agents/model-context-protocol/cloudflare/servers-for-cloudflare/)).
- **VPS:** your agent uses SSH and a setup script. See the [agents-rent-vms](../agents-rent-vms/) breakdown.

## Turn on the spend guards first

Do this the day you sign up, not the day the bill arrives.

- **Vercel:** spend management lets you set budgets and get notified, trigger a webhook or pause deployments. By default new customers get a notification at $200 per billing cycle ([Pro plan](https://vercel.com/docs/plans/pro-plan), [spend management](https://vercel.com/docs/spend-management)). Pick your own number.
- **Supabase:** with the Spend Cap on, going over a quota blocks more of that usage until the next cycle instead of charging you. Only certain usage items are covered ([cost control](https://supabase.com/docs/guides/platform/cost-control)).
- **Cloudflare:** a Workers spending limit blocks new invocations at a threshold. It can stop every Worker on your account, so set it with that in mind ([Workers pricing](https://developers.cloudflare.com/workers/platform/pricing/)).
- **VPS:** the server's monthly price cap is the bill. The catch is forgotten boxes, so delete what you're not using.

## Copy-paste prompt: estimate your hosting bill

Run this in your project with your agent.

```text
Look at this project and estimate what hosting it will cost me.

1. List every piece that needs hosting (frontend, server/API, database,
   auth, file storage, background jobs, email) and what I use for each today.
2. For each hosted service I use, open the vendor's current pricing page
   and docs. Quote the numbers and link them. Don't use numbers from memory.
3. Estimate my monthly bill at 100, 1,000, 10,000 and 100,000 monthly
   active users. Write down your assumptions per user (requests, data
   transfer, database size, storage) so I can change them.
4. Do the same estimate for two alternatives: Cloudflare Workers plus D1/R2,
   and one VPS running the same stack (say which box size and why).
5. Show which meter grows fastest and at what user count switching
   would save money.
6. List what I'd have to take on if I moved to a VPS (updates, backups,
   monitoring, scaling) and what you could automate for me.
7. Tell me which spend limits and alerts to turn on right now, with the
   exact setting names from each vendor's docs.

Don't change any config or sign up for anything. Report only.
```

## What goes wrong

- **Leaving spend alerts off.** A bug or a bot can run up meters overnight. Set limits on day one.
- **One project per idea on Supabase Pro.** Every project adds its own compute. Pause or delete the ones you're not using.
- **Forgetting the free-tier pause.** Supabase pauses free projects after a week of inactivity. Fine for experiments, not for something users rely on.
- **Migrating too early.** If you have 50 users, your time is worth more than the bill. Move when a meter actually hurts.
- **Migrating everything at once.** Move the most expensive piece first, check it, then the next.
- **A VPS with no backups.** The box is cheap. The data on it isn't. Back up and test a restore.
- **Giving your agent full production access.** Scope MCP servers to one project and read-only when it's just looking.

## Sources

| Claim | Source |
|---|---|
| Hobby free limits, 30-day wait after going over, Hobby vs Pro table | [Vercel Hobby plan](https://vercel.com/docs/plans/hobby) |
| Pro $20/month with $20 credit and one seat, $20 per extra seat, on-demand after credit, $200 default spend notification, add-on prices | [Vercel Pro plan](https://vercel.com/docs/plans/pro-plan) |
| Active CPU and memory prices by region, $0.60 per million invocations | [Vercel Functions pricing](https://vercel.com/docs/functions/usage-and-pricing) |
| Flat Rate CDN tiers | [Vercel Flat Rate CDN](https://vercel.com/docs/pricing/flat-rate-cdn) |
| Budgets, notifications, webhook, pause deployments | [Vercel spend management](https://vercel.com/docs/spend-management) |
| Vercel CLI, Vercel MCP | [Vercel CLI](https://vercel.com/docs/cli), [Vercel MCP](https://vercel.com/docs/agent-resources/vercel-mcp) |
| Free plan 2 projects, 500 MB, 50,000 MAU, paused after 1 week of inactivity | [Supabase pricing](https://supabase.com/pricing) |
| Usage quotas and overage prices, compute per project warning | [About billing on Supabase](https://supabase.com/docs/guides/platform/billing-on-supabase) |
| $10 compute credits, $30 and $60 worked examples, compute prices | [Supabase compute usage](https://supabase.com/docs/guides/platform/manage-your-usage/compute) |
| Compute sizes with RAM | [Supabase compute and disk](https://supabase.com/docs/guides/platform/compute-and-disk) |
| Spend Cap behavior | [Supabase cost control](https://supabase.com/docs/guides/platform/cost-control) |
| Self-hosting with Docker | [Supabase self-hosting](https://supabase.com/docs/guides/self-hosting) |
| Supabase CLI, hosted MCP URL, scoping, production warning | [Supabase CLI](https://supabase.com/docs/guides/local-development/cli/getting-started), [Supabase MCP](https://supabase.com/docs/guides/ai-tools/mcp) |
| Workers $5 minimum, included usage and overage, free static assets, $45.40 example, spending limit | [Cloudflare Workers pricing](https://developers.cloudflare.com/workers/platform/pricing/) |
| D1 included usage, storage price, no egress charges | [Cloudflare D1 pricing](https://developers.cloudflare.com/d1/platform/pricing/) |
| Wrangler, Cloudflare API MCP | [Wrangler](https://developers.cloudflare.com/workers/wrangler/), [Cloudflare MCP servers](https://developers.cloudflare.com/agents/model-context-protocol/cloudflare/servers-for-cloudflare/) |
| Hetzner Cloud starting prices excl. VAT | [Hetzner Cloud](https://www.hetzner.com/cloud/) |
| Hourly billing, monthly price cap, billed until deleted | [Hetzner billing FAQ](https://docs.hetzner.com/cloud/billing/faq/) |

Pricing checked on Nov 29, 2026. Vendors change prices and plans often, so check the links before you rely on a number.

## Want more like this?

More agent breakdowns and the full lessons are inside my Skool community, **Agent Architects**: https://www.skool.com/agent-architects
