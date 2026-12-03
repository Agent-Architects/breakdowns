# Turn one always-on computer into your 24/7 AI home server

You commented HOMESERVER, so here's the full breakdown.

**The short version.** You don't have to choose between a laptop that sleeps (which pauses local agents) and paying for cloud servers indefinitely. One dedicated always-on computer on your desk gives you 24/7 agent uptime, full ownership of your files and hardware, and the option to run local models.

## Cloud agents vs. your own always-on box

| Dimension | Cloud-hosted agents | Laptop only | Always-on home server |
|---|---|---|---|
| **Uptime** | 24/7 | Stops when you close the lid | 24/7 |
| **Hardware ownership** | Provider's hardware | Owned | Owned |
| **Data & file control** | Stored with the provider (under their terms) | Local | Local (and reachable remotely via VPN) |
| **Local model readiness** | Usage-based GPU pricing, no hardware to maintain | Limited by battery & heat | Unified memory (Apple silicon) / GPU stays plugged in |
| **Upfront cost and maintenance** | None upfront, provider maintains it | Already owned | You buy, patch and back up the box |
| **Failure mode** | Vendor pricing or policy changes | Sleep pauses automations | Power or home internet outage |

You can still call frontier cloud APIs from your home server whenever a task needs them, while keeping your files, transcripts, cron jobs, and local models on hardware you control.

## What to prioritize when picking a box

1. **Memory (RAM / unified memory on Apple silicon) first.** Local models are memory-bound. Buying extra memory up front matters more than peak CPU clocks because memory determines how large a model you can load locally.
2. **Low idle power draw and quiet cooling.** A machine that runs 24/7 should sit on a shelf without sounding like a wind tunnel or spiking your power bill.
3. **Wired Ethernet.** Put it on Ethernet next to your router so scheduled jobs and remote SSH sessions don't drop on Wi-Fi hiccups.
4. **Prevent sleep.** Turn off display/system sleep and enable automatic restart after power failure so the box recovers on its own.

## The 4-step starter checklist

1. **Keep it awake 24/7:** disable system sleep, enable auto-restart on power loss, and plug it into a small UPS if your area has power blips.
2. **Add private remote access:** install a private VPN (like Tailscale, or plain WireGuard) so you can SSH or check dashboards from your phone or laptop without opening public ports on your home router.
3. **Run jobs under a supervisor:** use `launchd` (Mac), `systemd` (Linux), or `pm2` so scheduled tasks and background agents restart automatically if they crash.
4. **Install a local model runtime:** set up Ollama, llama.cpp, or LM Studio so you can start testing local models on low-risk background tasks (summarization, tagging, triage) and shift more work onto your own hardware as models improve.

## Security basics before leaving it running

- Use SSH keys only (disable password SSH login).
- Keep API keys in a local `.env` or secret manager, never committed to git repos.
- Back up your workspaces and config to a separate drive or encrypted off-site backup.

## Want more like this?

More breakdowns and the full lessons are inside my Skool community, **Agent Architects**: https://www.skool.com/agent-architects
