# My AI phone agent on Telnyx: the full workflow

Someone in the community asked for my Telnyx workflow setup, so here's the full breakdown, written so you can hand this page straight to your coding agent.

**The short version.** My personal assistant agent, Donna, has her own phone number on Telnyx. A Telnyx AI Assistant does the talking: it listens, speaks and keeps the call natural. Whenever I ask for something that needs her real context (calendar, email, tasks), the assistant calls a webhook tool that drops my exact words into a private queue on my always-on machine. Donna's actual agent session picks the question up, answers it, and the answer is spoken back on the call. She can also call me (wake-ups, pre-meeting briefs, urgent alerts), and she can call businesses for me through a second, fully isolated assistant that has no access to any of my private data and needs my explicit approval for every single call.

Below: the architecture, how each kind of call flows, the safety rules, the setup steps in order, costs and limits, how to test it, and a clearly labelled section on adapting it to a bilingual overflow receptionist for a business.

## What it does

Three kinds of calls, each with its own rules:

| Call type | Who it's with | Assistant used | Can reach my private data? |
|---|---|---|---|
| I call Donna | Me, from my verified mobile | Donna's personal assistant | Yes, through the agent, after caller verification |
| Donna calls me | Me, on a fixed number only | Donna's personal assistant | Yes, same path |
| Donna calls a business | A restaurant, barber, office | "Concierge", a separate assistant | No. Its only tool is hang up |

When Donna calls me:

- **Morning wake-up and briefing** at my set wake-up time.
- **Pre-meeting briefs** 30 minutes before qualifying meetings. A triage job runs each morning, reads today's calendar, skips personal blocks (lunch, gym, focus time), and schedules a one-off job 30 minutes before each real meeting.
- **Reminders I asked for** ("call me to remind me...") and time-sensitive deadlines I haven't acknowledged.
- **Urgent alerts** only: flight changes, fraud alerts, real emergencies.

Everything else stays a text message. A phone call is an escalation, not the default.

## The architecture

```text
                        Telnyx
 your phone  <---->  phone number
                         |
                    TeXML app (created when the assistant gets telephony)
                         |
                    AI Assistant
                    - speaking model: GPT Live (speech to speech)
                    - delegation backend: a text model that runs the tools
                    - tools: ask_<agent> (webhook), hangup
                         |
        (1) call starts: signed "assistant.initialization" webhook
        (2) each real question: signed webhook tool request
                         |
              public HTTPS route (Tailscale Funnel in my case)
                         |
              always-on machine, loopback-only handlers
              - initializer: verifies caller, binds the call, picks a greeting
              - ask handler: verifies signature + call binding, enqueues the turn
                         |
              private SQLite queue (owner-only file)
                         |
              wake notice -> the agent's live session
              agent claims the turn, answers, writes the reply back
                         |
              reply ready within ~18 s: returned in the webhook response, spoken inline
              reply slower: injected into the live call with Telnyx "Add Messages"
```

The pieces, in plain words:

- **Phone number.** A Telnyx number with voice enabled, assigned to the assistant.
- **AI Assistant.** Created in the Telnyx portal or API. Mine uses the managed GPT Live model (`openai/gpt-live-1`) with an `OpenAILive.*` voice. GPT Live is speech to speech, so latency is one model instead of transcription plus LLM plus text-to-speech. The catch, from Telnyx's docs: "GPT Live cannot call the assistant's tools directly." So delegation is on: the speaking model hands lookups to a backend text model, and that backend is the one that calls tools. My backend is GLM 5.3 Flash, run by Telnyx (`mode: telnyx`). The OpenAI key for the speaking model is stored in Telnyx as an integration secret and referenced by name, never pasted raw.
- **Instructions split in two.** The speaking model gets short instructions about tone ("talk like a real person, not a customer service bot", stop when interrupted, check "anything else?" before ending, then hang up). The backend gets the business rules: forward the caller's verbatim words to `ask_<agent>`, do not summarize, then hang up when the caller is done. Telnyx recommends exactly this split.
- **Dynamic variables.** The greeting and instructions contain placeholders: `{{opening_greeting}}`, `{{call_goal}}`, `{{call_context}}`. For calls I start, the dialer fills them per call. For inbound calls, the initializer webhook fills the greeting.
- **The `ask_<agent>` webhook tool.** One required body field, `question`, described as "the caller's verbatim request". Timeout 25 seconds. Telnyx sends the live call's ID in the `x-telnyx-call-control-id` header, which is how the handler ties a request to a verified call and how a late answer gets injected back.
- **Public route to a private machine.** I use Tailscale Funnel to expose two exact paths on one HTTPS port. Both handlers listen on `127.0.0.1` only and reject any other path with 404.
- **Private queue.** A small SQLite file with three tables: verified calls (with an expiry), turns (queued, claimed, answered, consumed), and old pairing challenges. Every claim and answer is bound to a call ID and turn ID, is one-time, and expires. Transcripts and replies are wiped when a call closes.
- **Waking the agent.** The handler sends a fixed wake notice ("phone queue ready; check your local phone queue"). The notice carries no transcript and no authority. The agent runs `phone_queue claim`, gets the turn, answers on stdin with `phone_queue answer --call <id> --turn <id>`. If the claim returns null (duplicate wake, call ended), it stops quietly.
- **Late answers.** The handler waits up to about 18 seconds for a reply, which fits inside the 25 second tool timeout. If the agent needs longer, the caller hears "checking that now", and when the reply lands (up to about 85 seconds) the handler pushes it into the call with `POST /v2/calls/{call_control_id}/actions/ai_assistant_add_messages` as a `system` message. Up to four questions can be pending per call. Saying "check pending answer" reads out the oldest one.
- **Outbound calls.** One API call: `POST /v2/texml/ai_calls/<YOUR_TEXML_APP_ID>` with `From`, `To`, `AIAssistantId`, `TimeLimit`, `Timeout` and `AIAssistantDynamicVariables` (goal, context, greeting).
- **Transcripts back to the agent.** For personal calls the agent already has every turn, because every question went through its queue. For business calls, after hangup the agent fetches the transcript from the Telnyx Conversations API: list recent conversations, match `metadata.call_control_id` to the `call_sid` the dial returned, then read that conversation's messages and keep the user and assistant lines. It then sends me a two-line summary.

An earlier version of the bridge used the conversation event stream instead: Telnyx opens a WebSocket to your server per conversation and you answer delegation events over it (`mode: client`). The listener for that is still in the project, with bearer checks before the upgrade. The current assistant config uses the webhook tool path instead. Telnyx itself calls the event stream "a live view, not a system of record": events are dropped while the socket is down.

## How each call flows

### I call Donna

1. My call hits Donna's number. Telnyx sends a signed `assistant.initialization` webhook to the initializer.
2. The initializer checks the Ed25519 signature over `timestamp|body`, rejects timestamps older than 60 seconds, and then requires all of: the right assistant ID, the expected caller number, the expected Donna number, channel `phone_call`, and `telnyx_end_user_target_verified: true`. Telnyx sets that flag only for inbound calls with full (A) STIR/SHAKEN attestation that it verified.
3. If everything matches, it stores single-use evidence for that call (expires in 3 minutes) and returns a random casual greeting. If anything fails, it returns an empty response and the call gets no access to the agent.
4. When the first tool request arrives, that evidence is consumed and bound to exactly one conversation. No pairing code, no manual step.
5. Each question goes through the queue as described above. Phone turns carry ordinary conversational authority only.

There is an override flag for when roaming drops attestation below A. It is off by default.

### Donna calls me

1. The agent runs `<agent>-phone call --goal "..." --context "..." --greeting "..."`.
2. The CLI refuses during quiet hours (midnight to 8 a.m. my local time) unless an explicit override is passed for a scheduled wake-up or a real emergency.
3. The dialer refuses if the destination, caller ID, assistant or app ID differ from the fixed configuration I approved. It can only ever call my number.
4. It refuses if any call was attempted in the past 60 seconds.
5. It places the call and checks the receipt: an active status, a sane `call_sid`, and matching `from` and `to`. It saves that receipt in the private store.
6. When Telnyx initializes the call, the initializer sees the `call_sid` matches the receipt, so the call is verified and the greeting from the dialer is kept.
7. If I don't answer, the agent sends me a short text summary instead. It retries a non-emergency call at most once. After an ambiguous result it checks Telnyx call records before trying again.

A `test-call` variant caps the call at 30 seconds for validation.

### Donna calls a business

1. Donna confirms with me: business name, its number in E.164 format, one scoped goal, exactly which details she may share (first name, preferred time window, callback number), the greeting.
2. Script gate: if a saved call-script template covers it (for example a standard reservation), she fills only its slots. Otherwise she shows me the full script first: opening, questions, likely branches, voicemail message, email handoff, allowed details. Approving the goal or the timing is not approving the script.
3. I approve in chat. She passes that message ID to the CLI, which verifies it is really my message before dialing. No approval, no call.
4. The Concierge assistant runs the call with only those details, then hangs up.
5. She fetches the transcript and sends me a two-line confirmation.

## The safety model

This is the part I'd copy even if you change everything else.

**The phone is a conversation, not a permission.** Anything said on a call has ordinary chat authority only. Spending money, contacting other people, live system changes, credentials and deletions still need my normal authenticated approval in chat. On the phone, Donna drafts those and tells me they're ready to approve.

**Verify the caller with provider evidence, not caller ID alone.** The design notes are explicit that a matching caller ID, a verified outbound destination in Telnyx, or a valid socket bearer are each not enough on their own. What counts: a signed Telnyx initialization event, the exact number pair, Telnyx's STIR/SHAKEN verified flag, and a single-use binding to one call ID. For outbound calls, the matching `call_sid` from the dialer's own receipt. Before switching this on, the plan was to test same-number spoofing, wrong call ID, wrong direction, expired acceptance, repeated events and hangup with fixtures.

**Business calls use a separate assistant with nothing to leak.** The Concierge assistant has:

- only the `hangup` tool
- no webhook tools, no event-stream WebSocket, no dynamic variables webhook
- no connection to the agent, email, CRM or anything private

After every save, the setup script reads the assistant back and fails loudly if any tool other than hangup, a WebSocket, or a variables webhook shows up. The only information on the call is what goes into that call's variables: the business name, the goal, the allowed details, the constraints.

**Hard limits on business calls:**

- explicit approval per call, verified as the owner's own message
- destination must be valid E.164
- call length between 30 and 600 seconds, default 300
- never cards, passwords, SSNs or home addresses in the allowed details. The assistant's instructions repeat this and tell it never to make up details
- it introduces itself as calling on my behalf, doesn't volunteer "AI assistant", answers honestly if asked whether the call is automated, and follows any disclosure rules that apply
- it never promises that an email was sent. If a business asks for an email, it collects the address and contact name, and the follow-up email goes through normal approval
- outbound destinations are limited to the countries whitelisted on the Telnyx outbound voice profile

**Secrets never touch chat, logs or code.** The Telnyx API key, the OAuth grant, the event bearer and the Telnyx public key live in an owner-only directory. The scripts refuse to read them if the file permissions are loose. Dry runs mask the destination number. Wake notices carry no secrets and no transcript.

**Scoped grants where possible.** The personal dialer uses a renewable Telnyx OAuth grant with only the `voice.write` scope, created with PKCE through a local consent page reached over an SSH forward, so tokens never leave the machine. A separate `ai.read ai.write` OAuth client was registered the same way for assistant edits.

**Change the assistant safely.** Every assistant update in Telnyx saves a new version, and an assistant keeps at most 10, so saving can delete the oldest. Before any change, a backup script saves the main version and every retained version. New configs are staged with `promote_to_main: false` (the API defaults to `true`), tested, then promoted by version ID.

**Health checks.** A status command reports the Telnyx balance (alert under $2), the voice grant, and how many days are left on the OpenAI key the speaking model uses. Provider keys expire. Put that date somewhere your agent checks.

## Step-by-step setup

This is the order I'd do it in now. Steps 1 to 4 are mostly clicking in the portal. Steps 5 onward are code your agent writes.

1. **Telnyx account and balance.** Sign up, add funds, buy a local number with voice features.
2. **Store your keys in Telnyx.** Add your OpenAI key as an integration secret (GPT Live needs it, referenced as `llm_api_key_ref`). Note your Telnyx public key (Keys & Credentials, Public Key) for verifying webhooks.
3. **Create the personal assistant.** Model `openai/gpt-live-1`, an `OpenAILive.*` voice, greeting `{{opening_greeting}}`, short tone instructions with `{{call_goal}}` and `{{call_context}}`. Enable telephony. Turn on delegation (`mode: telnyx`) with a backend text model and put the routing rules in `delegation_settings.instructions`. Add the `hangup` tool. Assign your number.
4. **Test it bare.** Call the number. Ask it to hang up. Check Conversation History in the portal.
5. **Build the initializer.** A loopback HTTP handler for one path. Verify `telnyx-signature-ed25519` over `telnyx-timestamp|raw body`, reject stale timestamps, check `event_type == assistant.initialization`, check assistant ID, both numbers, channel and `telnyx_end_user_target_verified`. Store single-use evidence keyed by a hash of `call_control_id`. Return `{"dynamic_variables": {...}}`. Set `dynamic_variables_webhook_url` on the assistant and raise `dynamic_variables_webhook_timeout_ms` (default 1.5 s, max 10 s; I use 5 s).
6. **Build the queue.** SQLite, owner-only. Calls with expiry, turns with state, one-time claim and answer, wipe on close. A tiny CLI: `claim` and `answer --call --turn` (answer text on stdin).
7. **Build the ask handler.** Loopback HTTP, one path, same signature check, call ID from the `x-telnyx-call-control-id` header (must match the body if both exist), question length cap, call must be bound and verified. Enqueue, wake the agent, wait about 18 s, return `{"answer": ...}`. Otherwise return a "checking" line and push the late reply with Add Messages. Suppress identical signed deliveries.
8. **Add the webhook tool.** On the assistant: `type: webhook`, name `ask_<agent>`, `POST` to your public URL, body parameter `question`, `timeout_ms` 25000.
9. **Expose the two paths.** Tailscale Funnel, Cloudflare Tunnel or a small server. Only the exact paths, nothing else on that port. Check that unsigned requests get 401 and unknown paths get 404.
10. **Run them as services.** launchd (macOS) or systemd, started at login and restarted if they die, reading secrets from the private store.
11. **Teach the agent.** A skill or instructions block: how to claim and answer, plain spoken style (short sentences, no markdown, no lists), the authority rules, when to call vs text.
12. **Build the dialer.** Fixed destination, quiet hours, 60-second guard, receipt check, dynamic variables for goal, context and greeting. Optional: the morning meeting triage job.
13. **Build the Concierge.** A second assistant with only `hangup`, the isolation readback, the approval check, E.164 and time-limit validation, and a `transcript <call_sid>` command.
14. **Back up, then stage changes.** Backup script, then `promote_to_main: false` for every change after this.

## Costs and limits

From Telnyx's Voice AI pricing page, checked Dec 16, 2026:

| Item | Published price |
|---|---|
| Voice AI engine (orchestration, speech to text, text to speech) | $0.05 per minute, billed in 60-second increments per call |
| US local number | $1.00 per month |
| Call recording | $0.002 per minute |
| GLM 5.3 Flash (delegation backend) | $1.35 input, $4.50 output, per 1M tokens |
| OpenAI and Anthropic models | provider list rates, no markup |

Telnyx estimates about $0.06 per minute all in for a typical setup. GPT Live runs on your own OpenAI key (the `llm_api_key_ref`), so check how OpenAI bills that usage too before you scale. I have not measured my real per-minute cost.

Limits that shaped the design:

- **Outbound call length:** `TimeLimit` 30 to 14,400 seconds (4 hours), default 14,400. I cap business calls at 300 seconds and test calls at 30.
- **Ring time:** `Timeout` 5 to 120 seconds.
- **Initializer webhook:** default 1.5 s, max 10 s. If it's late, the call goes on with default values.
- **Webhook tool:** I set 25 s. That is why the inline wait is 18 s and slower answers go through Add Messages.
- **Assistant versions:** at most 10 kept.

## How to test it

- **Unit fixtures first.** Feed the initializer and ask handler fake events: bad signature, stale timestamp, wrong assistant, wrong number, unverified caller, unknown call ID, a duplicate delivery, a hangup mid-question. Every one should be rejected or handled once.
- **Synthetic queue test.** Use a separate temporary database. Enqueue a fake turn, let the agent claim and answer it, confirm the caller side consumes it exactly once.
- **Route checks.** Unsigned request to each public path returns 401. Unknown path returns 404.
- **Dry runs.** The Concierge CLI has `--dry-run`, which prints the request with the destination masked and places no call. The personal dialer's request builder started life as a dry-run-only script that did the same.
- **One real call at a time, with permission.** Real calls cost money and ring real phones. Each outbound test gets its own go-ahead.
- **Done means:** you call in from your verified phone with no pairing step, ask something that needs the agent's real context, hear a real answer, and ask a follow-up.

## Adaptation: a bilingual overflow receptionist for a business (not part of my setup)

**Everything in this section is an adaptation, not something I run.** It's for a common request: an AI receptionist for a trade business (HVAC, plumbing) that answers in English and Spanish when the office can't pick up, captures the lead, and hands off to a human when needed. It's built from Telnyx's documented features. Test each one in your own account before you rely on it.

**Start from the Concierge, not the personal assistant.** A receptionist talks to strangers. It should not have a path into anyone's private agent, email or files. Give it only the tools it needs: hangup, a lead-capture webhook, and a transfer tool. Keep the same discipline: read the assistant back after every save and fail if an unexpected tool appears.

**Overflow routing.** The assistant answers its own Telnyx number. To make it an overflow line, the business line has to send unanswered or busy calls there:

- If the business phone provider supports conditional forwarding (on busy or no answer), point it at the Telnyx number. That setting lives with the business's carrier or phone system, so check theirs.
- If the business number itself moves to Telnyx, you can build the logic yourself: `<Dial>` the office first with a `timeout` (5 to 120 seconds). `<Dial>` ends when the office doesn't answer, is busy or fails, and your app then hands the call to the assistant (Telnyx has a Start AI Assistant call command for attaching an assistant to a live call). I have not built this; have your agent confirm the exact verbs.
- For after-hours, either switch forwarding on a schedule or pass the time to the assistant. Telnyx has built-in time variables like `{{telnyx_current_time}}` and timezone variants, so the instructions can say "if it's outside 8 a.m. to 5 p.m. local time, say the office is closed and take a message".

**Bilingual English and Spanish.**

- Greet in both languages in the first line, for example "Thanks for calling <BUSINESS_NAME>. Para español, solo hable en español."
- Transcription: leave the language on `auto` (or `multi`) so it detects the caller's language. Telnyx lists `deepgram/flux` (English, Spanish and more, with auto and multi modes) and `deepgram/nova-3` (recommended for multilingual assistants).
- Voice: `voice_settings.language_voices` switches the voice to match the language the caller speaks. It only works with transcription set to `auto`, `auto_beta` or `multi`, and only switches above a confidence gate (default 0.7).
- If you use GPT Live like I do, test Spanish calls end to end. The transcription and voice-switching docs above describe the speech-to-text plus text-to-speech pipeline. I have not tested whether they apply the same way to a speech-to-speech model.

**Lead capture.** Add a webhook tool, for example `save_lead`, that posts to your CRM, a sheet or a small server. Body parameters: name, callback number, service address, problem, urgency, preferred language, best time to call back. Tell the backend instructions to collect these before ending the call and to read the callback number back. Sign-check every request like my ask handler does, and also send a secret header from a Telnyx integration secret. Telnyx documents Ed25519 signing for its webhooks, but I didn't find a page that says tool requests are signed, so don't rely on the signature alone. As a backup, pull the full transcript from the Conversations API after each call.

**Handoff to a human.** Use the transfer tool with named targets (for example an on-call tech). Turn on warm transfer acceptance:

- The assistant talks privately to the tech first. The caller keeps hearing ringback. "Only an explicit acceptance bridges the caller."
- If the tech declines or doesn't answer within `timeout_secs` (default 60), the assistant goes back to the caller.
- Set `require_acceptance: true` so a failed consult counts as a decline instead of blind-bridging.
- Add voicemail detection on the transfer so it doesn't hand the caller to the tech's voicemail.
- Write a fallback into the instructions: if nobody accepts, take the lead and promise a callback window only if the business has agreed to one.

Decide with the business owner what counts as urgent (for example no heat in winter, gas smell). For anything involving safety, the receptionist should tell the caller to call emergency services or the utility first. That is the business's call to make, not the AI's.

**Recording and consent.** Telnyx turns call recording on by default for Voice AI assistants. Consent rules for recording calls depend on where the business and the caller are, and some places require everyone on the call to agree. Get that answer from the business's own legal advice. In practice:

- Say it in the greeting ("this call may be recorded"), in both languages.
- Or turn recording off on the assistant if they don't need it. Conversation data retention is a separate setting (`privacy_settings.data_retention`, on by default).
- `pii_redaction` never changes recording audio. Recording redaction has its own setting.
- Decide on AI disclosure the same way. My business-call rule is to answer honestly if asked. For a receptionist I'd say it up front.

**Costs for this shape.** Same per-minute engine price as above, plus the number, plus recording if it's on, plus your backend model. Every call is rounded up to a full minute, which adds up on lots of short calls.

## Hand this to your coding agent

Paste this into Claude Code, Codex or whatever agent you use. Fill in the angle brackets.

```text
Build me a Telnyx AI phone line, following the Telnyx phone agent breakdown at
https://github.com/Agent-Architects/breakdowns/tree/main/telnyx-phone-agent

Use case: <personal assistant line | bilingual overflow receptionist for <BUSINESS_NAME>>

Rules for you:
- Never ask me to paste a key in chat. Tell me where to create each key, then I will put it
  in an owner-only file (mode 600) at <SECRETS_DIR>. Never print, log or commit a key or a phone number.
- Use placeholders in all code and docs: <YOUR_TELNYX_NUMBER>, <OWNER_NUMBER>,
  <YOUR_ASSISTANT_ID>, <YOUR_TEXML_APP_ID>.
- Never place a real call without my explicit go-ahead for that exact call. Use --dry-run first.
- Back up the assistant and stage changes with promote_to_main: false before promoting.

Steps:
1. Walk me through the portal steps: account, balance, number, OpenAI key as an integration
   secret, Telnyx public key. One step at a time.
2. Create the assistant with the API from a JSON file you show me first. Read it back and show
   me the model, voice, tools and delegation settings.
3. Write the webhook handlers on loopback only, verifying the Ed25519 signature over
   "timestamp|raw body" and rejecting stale timestamps. Write fixture tests for bad signature,
   stale timestamp, wrong assistant, wrong number, unknown call, duplicate delivery and hangup.
   Run them and show me the results.
4. Expose only the exact paths publicly with <Tailscale Funnel | Cloudflare Tunnel>. Prove that
   unsigned requests get 401 and unknown paths get 404.
5. Run the handlers as services that survive a reboot.
6. Write a short skill/instructions file for the agent side (claim, answer, authority rules).
7. Tell me when it's ready for the first real test call, and what exactly will happen.
```

Checklist before you go live:

- [ ] Number assigned, assistant answers, and the hangup tool works
- [ ] All secrets in owner-only files; nothing sensitive in code, chat, logs or git
- [ ] Every webhook verifies the Telnyx signature and rejects stale timestamps
- [ ] Public route exposes only the exact paths; 401 unsigned, 404 unknown
- [ ] Caller verification uses provider evidence, with a safe fallback when it's missing
- [ ] Phone requests can't spend, delete, contact people or change systems without approval in chat
- [ ] Outbound dialer has a fixed or approved destination, quiet hours, a no-double-dial guard and a receipt check
- [ ] Any assistant that talks to outsiders is isolated, read back after each save, and limited in what it may share
- [ ] Backup taken; changes staged before promotion
- [ ] Recording and AI disclosure decided and said in the greeting where required
- [ ] Balance alert and provider key expiry reminder set

## What goes wrong

- **The speaking model can't use tools.** With GPT Live, if delegation is off the assistant can chat but can't look anything up. Keep delegation on and put the tool rules in the backend instructions.
- **The backend summarizes the question.** Then the agent answers the wrong thing. Tell it to send the caller's words verbatim and only add context to resolve "that" or "it".
- **Slow answers time out.** A coding agent can take longer than a tool timeout. Return quickly with a holding line and push the real answer with Add Messages.
- **Duplicate wake notices.** Treat the wake as a signal only. Claim from the queue, and stop quietly on null.
- **Roaming breaks caller verification.** STIR/SHAKEN can drop below A, so the verified flag is false. Fall back to a safe path instead of silently trusting caller ID.
- **Verifying a re-serialized body.** Telnyx's docs say to check the signature against the raw request body.
- **An assistant update deletes an old version.** Only 10 are kept. Back up first.
- **Updates go live immediately.** `promote_to_main` defaults to true. Set it to false while testing.
- **The event-stream socket drops.** Events are dropped, not queued. Don't use it as your record. Use the Conversations API after the call.
- **Outbound calls to a new country fail.** Check the countries whitelisted on your outbound voice profile.
- **Getting computer use to click through the Telnyx portal didn't work for us.** The browser tooling failed before the page loaded. The setup ended up being done with the API and a local OAuth consent page instead. Plan on API-first.
- **A provider key quietly expires.** Then calls stop working. Track the date and alert ahead of it.

## Sources

| Claim | Source |
|---|---|
| GPT Live is speech to speech, can't call tools directly, needs an `OpenAILive.` voice and an OpenAI key reference | [Telnyx GPT Live guide](https://developers.telnyx.com/docs/inference/ai-assistants/gpt-live) |
| Delegation modes, backend runs the tools, instructions split, `speak_results`, client mode over the event stream | [Telnyx delegation](https://developers.telnyx.com/docs/inference/ai-assistants/delegation) |
| Dynamic variables, `assistant.initialization` webhook, `telnyx_end_user_target_verified` meaning, webhook timeout default and max, outbound variables, time variables | [Telnyx dynamic variables](https://developers.telnyx.com/docs/inference/ai-assistants/dynamic-variables) |
| Outbound AI call endpoint, `TimeLimit` and `Timeout` ranges, `call_sid` in the response | [Initiate an outbound AI call](https://developers.telnyx.com/api-reference/texml-rest-commands/initiate-an-outbound-ai-call) |
| Add Messages call action | [Add messages to AI Assistant](https://developers.telnyx.com/api-reference/call-commands/add-messages-to-ai-assistant) |
| Attaching an assistant to a live call | [Start AI Assistant](https://developers.telnyx.com/api-reference/call-commands/start-ai-assistant) |
| `x-telnyx-call-control-id` header, async results via Add Messages, looking up a conversation by call ID | [Telnyx async tools](https://developers.telnyx.com/docs/inference/ai-assistants/async-tools) |
| Event stream: bearer on upgrade, event types, events dropped while disconnected, use the Conversations API for full transcripts | [Conversation event stream](https://developers.telnyx.com/docs/inference/ai-assistants/conversation-event-stream) |
| Listing conversations | [List conversations](https://developers.telnyx.com/api-reference/conversations/list-conversations), [Get a conversation](https://developers.telnyx.com/api-reference/conversations/get-a-conversation) |
| Ed25519 webhook signing, headers, `timestamp|payload`, raw body, public key location | [Telnyx receiving webhooks](https://developers.telnyx.com/docs/messaging/messages/receiving-webhooks) |
| Every update saves a version, max 10 kept, `promote_to_main` defaults to true | [Update an assistant](https://developers.telnyx.com/api-reference/assistants/update-an-assistant) |
| Portal setup, assigning a number, hangup, webhook, handoff and transfer tools, language voice switching | [Voice assistant quickstart](https://developers.telnyx.com/docs/inference/ai-assistants/no-code-voice-assistant) |
| Multilingual transcription, `auto` and `multi`, `language_voices` and its confidence gate | [Transcription settings](https://developers.telnyx.com/docs/inference/ai-assistants/transcription-settings) |
| Warm transfer acceptance, `require_acceptance`, `timeout_secs`, decline behavior | [Warm transfer acceptance](https://developers.telnyx.com/docs/inference/ai-assistants/warm-transfer-acceptance) |
| Voicemail detection on transfer | [Voicemail detection on transfer](https://developers.telnyx.com/docs/inference/ai-assistants/voicemail-detection-on-transfer) |
| `<Dial>` timeout and what ends an unanswered call | [TeXML Dial](https://developers.telnyx.com/docs/voice/programmable-voice/texml-verbs/dial) |
| Recordings on by default, data retention setting, redaction doesn't touch recording audio | [Data residency, processing and compliance FAQ](https://developers.telnyx.com/docs/inference/data-residency) |
| OAuth scopes such as `voice.write` and `ai.read`, PKCE, dynamic client registration | [Telnyx AI connector](https://developers.telnyx.com/docs/development/mcp/ai-connector), [Authorization server metadata](https://developers.telnyx.com/api-reference/oauth-discovery/authorization-server-metadata) |
| Prices: engine per minute, number, recording, GLM 5.3 Flash, 60-second rounding | [Telnyx Voice AI pricing](https://telnyx.com/pricing/voice-ai-agents) |
| How my setup works: queue, handlers, verification rules, dialers, Concierge isolation, approval and script gates, quiet hours, backups | My own project code and runbooks (private) |

Docs and prices checked on Dec 16, 2026. Telnyx ships changes often, so check the links before you rely on a detail.

## Want more like this?

More agent breakdowns and the full lessons are inside my Skool community, **Agent Architects**: https://www.skool.com/agent-architects
