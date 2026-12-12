# Static site or full web app: which hosting you actually need

You commented HOSTING, so here's the full breakdown, written so you can hand this page straight to your agent.

**The short version.** There are two main types of hosting. A static site is just files (HTML, CSS, JavaScript, images) that get sent to whoever opens the page. It doesn't store anything about the people using it, and there are lots of ways to host it for free: a landing page, a portfolio, docs, an artifact you want to share. A full web app is code that has to keep running on a server and stores user data: accounts, posts, orders, anything saved. That code runs 24/7, and you usually pay a monthly fee per app. Common places to run it are Railway, Render and Fly.io. Figure out which one you're building before you pick a host.

## The two types

What I say in the short: "There's a bunch of different types of hosting. The first type is hosting a static page: a page that doesn't store any data of the people interacting with it. Next is code you want to be interacted with and that stores user data: a full web app. This is code you want running 24/7."

| | Static site | Full web app |
|---|---|---|
| What it is | Files sent to the browser as they are | A program running on a server, answering requests |
| Stores user data | No | Yes, usually in a database |
| Needs a server on 24/7 | No, a CDN serves the files | Yes, the process has to be running to answer |
| Examples | Landing page, portfolio, docs, a shared artifact, a blog | Logins, dashboards, a booking app, anything with a database |
| Typical cost | Free for most personal sites | A monthly fee per app, plus usage |
| Where | GitHub Pages, Cloudflare Pages, Netlify, Vercel | Railway, Render, Fly.io |

## How to tell which one you need

Ask these about your project. One "yes" usually means a full web app.

1. **Does it save anything a visitor does?** Sign-ups, logins, comments, orders, uploads, settings.
2. **Does it need a database?** If your agent added Postgres, SQLite or similar, it's an app.
3. **Does it hold a secret key?** If the code calls a paid API with your key, that code has to run on a server, not in the browser.
4. **Does something need to keep running when nobody has the page open?** Scheduled jobs, a bot, background processing.
5. **Does every visitor see different content?** A personal dashboard is an app. A page that looks the same for everyone is usually static.

All "no" means static. Most landing pages, portfolios and docs sites are static, even if they look fancy. Frameworks like Astro, Next.js or Vite can build a fully static version of a site, so ask your agent which output your project actually produces.

A middle ground: Vercel, Netlify and Cloudflare also run small server functions next to a static site, for things like a contact form. That works for a few endpoints. Once you have user accounts and a database, treat it as a full web app.

## Static: the free hosts

All of these host a static site for free on their entry plan. Each has limits, so check the linked page before you rely on it for something big.

- **GitHub Pages.** "A static site hosting service that takes HTML, CSS, and JavaScript files straight from a repository on GitHub" ([what is GitHub Pages](https://docs.github.com/en/pages/getting-started-with-github-pages/what-is-github-pages)). On GitHub Free the repository must be public ([creating a site](https://docs.github.com/en/pages/getting-started-with-github-pages/creating-a-github-pages-site)). Published sites can be up to 1 GB with a soft bandwidth limit of 100 GB a month, and Pages isn't meant for running an online business, e-commerce or SaaS ([limits](https://docs.github.com/en/pages/getting-started-with-github-pages/github-pages-limits)).
- **Cloudflare Pages.** The Free plan allows 500 builds a month, up to 20,000 files per site and 25 MiB per file ([Pages limits](https://developers.cloudflare.com/pages/platform/limits/)). On Workers, "Requests to static assets are free and unlimited" ([Workers pricing](https://developers.cloudflare.com/workers/platform/pricing/)).
- **Netlify.** The Free plan is "$0 forever" with 300 credits a month as a hard limit, and bandwidth is paid from those credits ([pricing](https://www.netlify.com/pricing/), [credit-based plans](https://docs.netlify.com/manage/accounts-and-billing/billing/billing-for-credit-based-plans/credit-based-pricing-plans/)). Fine for a small site, but a traffic spike can use up the month.
- **Vercel.** The Hobby plan is free, with for example 100 GB of Fast Data Transfer a month. If you go over, "in most cases" you wait 30 days before you can use that feature again ([Hobby plan](https://vercel.com/docs/plans/hobby)).

Render and Railway also host static sites for free ([Render free tier](https://render.com/docs/free), [Railway plans](https://docs.railway.com/reference/pricing/plans)), handy if your app already lives there.

## Full web app: what you pay for

A full web app needs two things running all the time: the **process** (your server code, listening for requests) and usually a **database** (where user data lives). That's what the monthly bill is for: compute time, memory, storage and traffic.

- **Railway.** Free is $0 for "small apps that can sleep when idle," Hobby is $5/month and Pro is $20/month, each including that amount of usage. Past that you pay for what you use: RAM, CPU, network egress and volume storage, priced per minute ([Railway plans](https://docs.railway.com/reference/pricing/plans)).
- **Render.** You get free web services, but a free service spins down after 15 minutes with no traffic and takes about a minute to wake up. Free Postgres databases expire 30 days after creation ([Render free tier](https://render.com/docs/free)). For something real, you pick a paid instance so it stays on.
- **Fly.io.** Machines are billed by the second while they run, and Fly lists the smallest always-on app at $2.19 per 30 days. Stopped machines still cost a little for their disk, volumes are billed whether attached or not, and Managed Postgres is a separate plan ([Fly.io pricing](https://docs.fly.io/about/pricing)).

What you're really paying for on all three:

| You pay for | Why |
|---|---|
| An always-on process | Your code has to be awake to answer a request |
| Memory and CPU | Bigger app, more users, bigger box |
| A database and its storage | User data has to live somewhere and be backed up |
| Traffic out | Data you send to users |

For how these bills grow once you have real users, and when your own server gets cheaper, see [Plug-and-play hosting vs your own server](../hosting-bills/).

## Ask your agent

Paste these in your project.

```text
Is this project a static site or a full web app? Check for a database,
user accounts, server code, secret keys and background jobs. Tell me
which one it is and why, in 5 lines.
```

```text
This is a static site. Deploy it to GitHub Pages (or Cloudflare Pages).
Build the static output, check that no API keys or secrets are in the
built files, then give me the live URL.
```

```text
This is a full web app. Compare Railway, Render and Fly.io for it.
Open each one's current pricing page, quote what I'd pay for an
always-on server plus a database, and recommend one. Don't sign up
or deploy anything until I say OK.
```

```text
Before we deploy: list every environment variable and secret this
project needs, where each one is used, and confirm none of them end
up in code that runs in the browser.
```

## Common mistakes

- **Putting secrets in a static site.** Everything in a static site is downloaded by the visitor's browser, so anyone can read your API key in the source. Secrets belong on a server, in its environment variables.
- **Paying for a server for a static page.** A landing page or portfolio doesn't need an always-on process. Host it free.
- **Free tiers that sleep.** Some free app tiers spin down when idle, so the first visitor waits while it wakes up. Fine for a demo, bad for something users rely on.
- **Free databases that expire.** Read the free-tier page before you put real user data on it. Render's free Postgres expires after 30 days.
- **A public repo by accident.** On GitHub Free, Pages needs a public repository, so everything in that repo is visible. Keep `.env` files and private notes out of it.
- **Forgetting the paid things you stopped using.** Volumes and databases can keep billing after you stop the app. Delete what you're done with.
- **Hitting a free limit on launch day.** Free tiers have bandwidth and usage caps. If a post goes viral, check the host's limit before you share the link.
