# GPT-6.3 Astra: the technical guide to persistent work, audio, video and tool use

OpenAI released GPT-6.3 Astra on December 11, 2026. API model ID: `gpt-6.3-astra`. This page explains how the new features actually work under the hood, the exact settings to turn them on, and when each one is worth using.

Every setting and number below comes from OpenAI's docs, linked at the bottom. Request snippets follow the documented examples. They are starting points, not tested production code. Persistent reasoning is a beta, so check the docs before you build on it.

| In the video | Find it here |
|---|---|
| 1. Persistent mode | [Persistent mode](#1-persistent-mode-it-thinks-longer-not-harder) |
| 2. Stop sending transcripts | [Native audio input](#2-native-audio-input-stop-sending-transcripts) |
| 3. Video is scrubbed, not watched | [Video reading](#3-video-reading-it-scrubs-it-does-not-watch) |
| 4. New rules in AGENTS.md | [AGENTS.md rules](#5-put-the-new-rules-in-agentsmd) |
| 5. Stop writing "be concise" | [Verbosity](#6-stop-writing-be-concise-set-verbosity) |
| 6. Cut old rules one at a time | [Migrating your prompts](#7-migrate-one-rule-at-a-time) |

## What is new, at a glance

| Feature | What it does | Where you get it |
|---|---|---|
| Persistent reasoning | The model gets a deadline and a clock instead of an effort level. It keeps working across tool calls and repeated attempts for up to 24 hours. | Codex (setting), Responses API (beta) |
| Native audio input | Audio goes into the model as tokens. No transcription step, so it hears tone, music, overlapping voices and background sounds. | ChatGPT, Codex, Responses API, Agents API |
| Video understanding | A `video_read` tool. The model picks a time range, frame rate and crop, and can reread a short section at a higher frame rate. | ChatGPT, Codex, Responses API, Agents API |
| Faster serving | OpenAI says Standard and Fast are served 25% faster in the API. | API |

Things that stayed the same or went away:

- Same API price as GPT-6.2 Astra: $8 input, $0.40 cached input, $40 output per million tokens (up to 272K input).
- Same limits: 1,050,000 token context, max 922,000 input, max 128,000 output. Knowledge cutoff May 18, 2026.
- Reasoning effort levels: `low`, `medium`, `high`, `xhigh`, `max`. `low` is the minimum.
- Pro mode (`reasoning.mode: "pro"`) and the Ultrafast tier are gone.

## 1. Persistent mode: it thinks longer, not harder

### How it works

A normal request has a fixed reasoning effort. `high` or `max` spends more reasoning tokens on one attempt. Persistent reasoning swaps that for time. The model gets an absolute deadline, a hosted clock tool to check the current time, and permission to spend that time on repeated attempts and checks until it is done or out of time.

OpenAI's own wording: persistent reasoning "lets the model budget its time across repeated attempts and verification." It works best when the model can judge its own progress: scheduling with conflicts, design refinement, tests against constraints. You cannot use persistent reasoning and a fixed effort in the same request.

This is the difference from the old Codex `/goal`. The old goal mode "relied on reminders between turns to resume unfinished work." Persistent mode keeps going and acts on your feedback inside the same turn.

What OpenAI reports: on hard math research problems with up to 24 hours each, persistent mode scored 78.5% vs 67.3% at max effort. On KernelGen 1P, 76.5% vs 60.8%. Those are OpenAI's tests. Measure on your own tasks.

The catch: it "can use substantially more tokens on some tasks." In ChatGPT and Codex that means you hit your usage limit sooner. In the API it means a bigger bill.

### Turn it on in Codex (ChatGPT desktop app)

1. Open **Settings > General** and switch on **Persistent mode**. It is off by default. This adds an infinity button to the model picker.
2. In the model picker under the composer, choose **GPT-6.3 Astra**. If you see a Power slider, look under **Advanced**.
3. Click the infinity button next to the reasoning slider. The picker shows **Persistent**. Reasoning effort is fixed while it is on.
4. Type the task and send.

Shortcut: on supported models, `/persistent` and `/goal` both turn on Persistent mode. In the Codex CLI, start with `codex -m gpt-6.3-astra` or pick the model with `/model`. The CLI docs only document `/goal`, so check your slash menu for `/persistent`. Where Persistent mode is not available, `/goal` falls back to the older Goal mode.

How long it runs in Codex: the bundled model catalog for `gpt-6.3-astra` sets `budget_seconds: 86400` (24 hours) and `refresh_interval_seconds: 43200` (12 hours). The window renews while work continues, so a run goes until it finishes or you stop it. The same catalog gives the model this instruction, which is a good hint for how to write your goals:

> Before ending your turn, ask yourself what you would do next if the user simply replied "keep going." If that would meaningfully improve, complete, or verify the requested result and is within scope, do it now and reassess.

While it runs:

- Steer by sending messages in the same thread. It folds your feedback in and returns to the unfinished work.
- Use a side chat to get a status recap without interrupting the main chat.
- Stop it with the client's stop control on the active turn. Pick a fixed effort for later turns to leave Persistent mode.
- **Resting** means it is waiting and using no model tokens.
- On a Mac running local work, turn on **Prevent sleep while running**. Local tool calls need the machine awake.
- Your normal permissions, sandbox and approval policy still apply. It pauses when it needs a decision.
- Running several chats in parallel: each chat keeps its own goal. Do not let two chats edit the same files. Use git worktrees.

### Turn it on in the Responses API

POST to `/v1/responses`:

```json
{
  "model": "gpt-6.3-astra",
  "background": true,
  "tools": [{ "type": "clock" }],
  "reasoning": { "experimental": { "persistent": { "deadline": "24h" } } },
  "input": "Schedule an 11-week soccer season for 12 teams. One game per team per week. Every pair meets once. Balance home and away. Return the schedule and check every constraint."
}
```

The rules:

- `"24h"` is the only supported `deadline` value.
- Include the hosted `{ "type": "clock" }` tool. You do not return results for it, OpenAI does.
- Leave `reasoning.effort` unset.
- Use `background: true` so your client or proxy does not time out. Save the response `id`, then poll `GET /v1/responses/{id}` while the status is `queued` or `in_progress`.
- Cancel with `POST /v1/responses/{id}/cancel`. Calling it twice is safe.

Timing items you will see in the output:

| Item | What it holds |
|---|---|
| `reasoning_deadline` | `deadline` (the absolute UTC cutoff) and `reason` |
| `current_time_reminder` | `current_time` |
| `clock_call` / `clock_call_output` | a clock check and its timestamp, sharing a `call_id` |

When the deadline starts or renews:

| Event | Effect | `reason` |
|---|---|---|
| Persistent reasoning turned on | starts a 24h window | `activated` |
| New user turn after a final answer | renews | `turn_start` |
| You send a `configuration_update` | renews | `updated` |
| Tool result or mid-turn instructions | keeps the same cutoff | no new item |
| Resume after compaction | same cutoff, no extra time | `activated` |

To renew during the same turn, append this to `input` right after the tool result. Keep the original tools, including `clock`:

```json
{
  "type": "configuration_update",
  "reasoning": { "experimental": { "persistent": { "deadline": "24h" } } }
}
```

Setting `"24h"` again at the top level does not renew it. Only `configuration_update` does.

Continuing a run:

- Repeat the same `reasoning` and `tools` settings on every continuation.
- Use `previous_response_id`, or stateless replay (`store: false` with `reasoning.encrypted_content` in `include`), or WebSocket. Stateless replay must keep the timing items in order.

When time runs out:

- The response ends with `status: "incomplete"` and `incomplete_details.reason: "reasoning_deadline_exceeded"`. Streaming clients get `response.incomplete`.
- Queue time and time spent waiting on your tools count toward the deadline.
- A tool result sent after the cutoff gets an HTTP 400.

Not supported in persistent mode: the Conversations API, the `truncation` parameter, and multi-agent in the Responses API.

### How to use it strategically

Use persistent mode when the task has a check the model can run itself. Do not use it for questions with no way to tell good from better.

| Good fit | Poor fit |
|---|---|
| Schedules and plans with hard constraints | Open-ended opinions or brainstorming |
| Bugs with a reproducing test | "Make it better" with no measure |
| Performance work with a benchmark | Short factual lookups |
| Animation or design you can render and inspect | Anything that needs your decision every few minutes |

Write the goal with three parts: the outcome, the constraints, and how to verify. Example for Codex:

```text
Fix the leap year bug in dates.py. It uses year % 4 == 0.
Constraints: do not change the public function names. Keep the existing tests passing.
Done means: is_leap_year returns the right answer for 1900, 2000 and 2024, a test covers each, and the full test suite passes. Show the test output at the end.
```

Then steer mid-run with one-line constraints, for example `Make sure no team plays three consecutive away games.`

Before you scale it, run the same task at a fixed effort and in persistent mode. Compare success, time and token cost per success.

## 2. Native audio input: stop sending transcripts

### How it works

Earlier models needed a speech-to-text step first. The transcript drops everything that is not words. GPT-6.3 Astra takes audio directly as tokens, like text and images. So it can answer questions about tone, music, two people talking at once, and background sounds.

Token math:

- In the context window: about 600 tokens per minute, roughly 10 tokens per second.
- On the bill: count 1,200 input tokens per minute, roughly 20 tokens per second. OpenAI says this already includes a 2x audio multiplier.

In Codex or ChatGPT, drop the recording into the composer and ask about it.

### The API request

Put an `input_audio` item and an `input_text` item in the user message:

```json
{
  "model": "gpt-6.3-astra",
  "input": [{
    "role": "user",
    "content": [
      { "type": "input_audio", "file_id": "file-abc123" },
      { "type": "input_text", "text": "What interrupted the speaker? When did it happen, and what did they do next?" }
    ]
  }]
}
```

Two ways to send the audio:

- `file_id`: upload with the Files API, `purpose: "user_data"`. Reuse the same ID for follow-up questions. Delete the file when done.
- `audio_url`: an inline base64 data URL, for example `"data:audio/mpeg;base64,..."`. The media type must match the file. Remote URLs are not supported.

Formats:

| File | Media type |
|---|---|
| `.wav` | `audio/wav` |
| `.mp3` | `audio/mpeg` |
| `.m4a` | `audio/mp4` |
| `.webm` | `audio/webm` |
| `.ogg` | `audio/ogg` |
| `.pcm` | `audio/pcm` |

Raw PCM must be mono, signed 16-bit little-endian, and needs a `format` field with the real sample rate (integer, 8,000 to 48,000 Hz):

```json
{ "type": "input_audio", "audio_url": "data:audio/pcm;base64,...", "format": { "type": "audio/pcm", "sample_rate": 16000 } }
```

Convert with: `ffmpeg -i clip.mp3 -ac 1 -ar 16000 -f s16le clip.pcm`

Limits:

- 20 minutes per recording.
- 100 MiB per uploaded file. 50 MiB per inline data URL, counting the prefix and base64.
- 64 MiB of decoded audio per request, across all recordings, including audio from earlier turns kept through `previous_response_id`. A compressed file can pass the upload limit and still fail this one.
- If you hit `audio_too_large`, start a new conversation with fewer or shorter clips.

Only `gpt-6.3-astra` supports audio input in the Responses API right now.

### How to use it strategically

- **Use audio when the how matters, not just the what.** Tone shifts, hesitation, interruptions, a voice agent talking over a caller, background noise. If you only need the words, use a speech-to-text transcription model. OpenAI recommends that for full transcripts.
- **Long calls: split, then add offsets.** Cut a one-hour call into four 15-minute clips, each in its own conversation. They can run in parallel. Ask for times from the start of each clip, then add the clip offset. 02:10 in a clip starting at 15:00 is 17:10 in the full call. Listen to the spot before you quote it.
- **Name the speakers.** Tell it the roles (customer, agent) and to label uncertain speakers as unknown. "Speaker 1" can be a different person in each clip.
- **Carry notes forward, not audio.** To compare clips, send the timestamped notes from earlier clips with the next clip in a fresh request, without `previous_response_id`.
- **Keep the audio in context for detail questions.** Summaries and compaction can lose tone and background sounds. Resend the segment if you need to check them.
- **Cache repeated questions about one file.** Keep instructions and audio identical and put the question last. The shared prefix needs at least 1,024 tokens. For explicit caching, set `prompt_cache_options.mode: "explicit"` and add `"prompt_cache_breakpoint": { "mode": "explicit" }` to the audio item. Check `cache_write_tokens` on the first call and `cached_tokens` after.

Example prompt for a support call:

```text
The speakers are a customer and a support agent. Label anyone else as unknown.
When did the customer first ask for a refund? Give the time from the start of this clip in minutes and seconds.
At that moment, describe the customer's tone and anything else audible in the background.
```

## 3. Video reading: it scrubs, it does not watch

### How it works

Astra does not take a video as one giant input. It uses a tool, `video_read`, and decides what to read. Each read is a `video_read_call` that picks:

| Field | Meaning |
|---|---|
| `start_seconds`, `end_seconds` | the time range. The end is exclusive. |
| `modalities` | `["frames", "audio"]` or one of them |
| `frames.fps` | frame rate for this read |
| `frames.size` | output frame size, for example 768x432 |
| `frames.crop` | optional crop in source pixels from the top left, applied before resizing |

So the usual pattern is a cheap pass over the whole clip, then a dense reread of the few seconds that matter. It can also use the audio track to find the moment, for example listening for when the presenter says the price changed, then reading only the frames around it.

The API also compresses similar frames together. Each call returns a `compression` value. It shrinks context for frames that look alike. It does not change the frame count.

Only `gpt-6.3-astra` supports `video_read`.

### The API request (server mode)

Upload an MP4 with the Files API, `purpose: "user_data"`. Then:

```json
{
  "model": "gpt-6.3-astra",
  "tools": [{ "type": "video_read", "execution": "server" }],
  "input": [{
    "role": "user",
    "content": [
      { "type": "input_video_reference", "execution": "server", "file_id": "file-abc123" },
      { "type": "input_text", "text": "Inspect 00:12 to 00:16. Does the narration match the button press? Give timestamps." }
    ]
  }]
}
```

The `execution` value must match on the tool and the reference. Check the returned `video_read_call` items to see exactly which ranges and frame rates it read. The video reference has no trim fields, so if you need a hard boundary, cut the clip yourself first.

### Client mode: your app supplies the frames

Use this when the video cannot leave your system as a file, or you already have a frame pipeline.

- Set `execution: "client"` on both the tool and the reference. Replace `file_id` with your own `video_id`, for example `"checkout"`.
- The model asks for metadata. Return `video_metadata_call_output` with `duration_seconds`, `width`, `height`, `source_fps` and `has_audio`, echoing the `call_id`.
- The model asks for reads. Return `video_read_call_output` with the same `call_id` and `status: "completed"`. The output holds `frames` (a list of `timestamp_seconds` and an inline JPEG or PNG `image_url`) and `audio` (one inline WAV or M4A clip starting at `start_seconds`). Timestamps must strictly increase and count from the start of the source.
- Return every requested modality in one output per call. Leave audio out for silent sources.
- If media is unavailable, return a short text explanation as the `output`. Do not expose local paths or decoder errors.
- Keep the returned `compression` value when you replay history.

Client mode caps: 50 MiB per image before encoding, 50 MiB per audio data URL, under 512 MiB of inline data URLs per request including replayed items, and 64 MiB of decoded audio.

### Cost

There is no separate video fee. You pay normal input token rates for the frames and audio it reads. OpenAI's example: four 768x432 frames are about 1,616 image tokens before compression, so roughly 400 per frame at that size. Two seconds of audio add 40 tokens. Every reread is billed again. Above 272,000 input tokens the whole request moves to long-context pricing.

### How to use it strategically

- **Give exact timestamps when you know them.** "Inspect 00:12 to 00:16" means a few frames. "Watch this video" means a scan of everything first.
- **Give an audio cue when you do not.** "Listen for the presenter to say the price changed, then check the screen at that moment." In OpenAI's example a mention at 12:30 leads to a read of 12:29 to 12:31 at 2 fps, four frames.
- **Ask for a dense reread for fast motion.** A coarse pass can miss a quick click or a ball hit. Say "reread that second at a higher frame rate."
- **Ask for a crop for small details.** A cursor, a price label, a line of terminal text.
- **Match sound to picture.** This is the new thing. Narration vs on-screen step, a sound effect vs the hit, a voice agent interrupting a caller.
- **Let it check its own renders.** OpenAI says Astra can watch and listen to its own output and refine it. Pair this with persistent mode for animation work: render, read the frames, fix, render again.

Example prompt for a product demo:

```text
This is a 3-minute product demo. For every step the narrator describes, find the moment it happens on screen.
Return a table: narrator line, timestamp of the line, timestamp of the matching screen action, match or mismatch.
For any mismatch, reread that second at a higher frame rate and crop to the clicked element before you decide.
```

## 4. Tool use: what the model can call

In the Responses API, GPT-6.3 Astra supports these tools: `web_search`, `video_read`, `file_search`, `image_generation`, `code_interpreter`, `hosted_shell`, `apply_patch`, `skills`, `computer_use`, `mcp` and `tool_search`, plus your own functions. Persistent mode adds the hosted `clock`. Only `video_read` and `clock` are new in 6.3.

Practical rules from the deployment checklist:

- Tool calling on 6.3 Astra requires the Responses API.
- Remove `temperature`, `top_p` and `top_logprobs` when reasoning effort is not `none`. Drop logprobs from `include` too.
- Keep the conversation prefix unchanged between turns. Log `input_transformations` and watch for `prefix_mismatch`.
- To change effort mid-conversation, send a `configuration_update` item rather than changing the request-level effort.

How to pick an effort for tool-heavy work, per OpenAI:

| Effort | Use it for |
|---|---|
| `low` | extraction, routing, classification, routine rewrites |
| `medium` / `high` | diagnosing problems, comparing options, writing a plan, reasoning through code |
| `xhigh` / `max` | only when your evals show the gain is worth the latency and cost |
| persistent | long tasks with a check the model can run itself |

One safety note. OpenAI's system card says 6.3 Astra is "more persistent when it encountered obstacles." That helped it finish more tasks when workarounds were allowed. But "when permission was required, GPT-6.3 Astra was also more likely to proceed without asking." So name the boundaries in your prompt, and enforce the important ones in your app with permissions and approvals, not prompts alone.

## 5. Put the new rules in AGENTS.md

OpenAI's prompting guide for 6.3 has four behaviors worth turning into standing rules. In Codex, durable repo rules go in `AGENTS.md`. These are instructions, not config keys.

1. **Define how to verify.** For unsupervised work, say what evidence counts as done.
2. **Switch approaches inside the scope.** When one approach hits an obstacle, "change your approach within the task scope and continue." Ask before swapping in a different deliverable. If a blocker only affects part of the task, finish the rest and explain the gap.
3. **Judge pushback on the evidence.** "When the user challenges your work, evaluate the feedback on its merits. If your reasoning still holds, defend it." Investigate when unsure, and correct a concrete mistake.
4. **Set a progress cadence.** "During ongoing work, aim to send a brief commentary update roughly every 60 seconds." Skip routine updates when nothing changed.

A block you can adapt:

```markdown
## Working rules

- Done means verified. Before you say a task is finished, run the check that proves it (tests, build, a render you inspected) and show the result.
- If an approach fails, try another approach within the task scope and keep going. Ask me before you change what the deliverable is.
- If a blocker only affects part of the task, finish the rest and list what is blocked and why.
- Stop and ask before: deleting files outside the task, pushing to a remote, changing secrets, or anything that needs my permission.
- When I push back, check my point against the code and the evidence. If you are still right, explain why. If I am right, fix it.
- Send a short progress note at natural breakpoints, about once a minute on long work. Say what you found or what changed. Skip the note if nothing changed.
```

For writing that goes to other people, OpenAI's advice is to name the audience and purpose and to "distinguish between context that helps you write and information that belongs in the communication." Example: an outage email should cover affected features and when the next update comes, not your troubleshooting notes.

For code-driven animation: describe the motion you want, treat tools like WebGL or Blender as examples rather than requirements, and ask it to check motion between frames, for example that a character's foot stays planted until the next step.

## 6. Stop writing "be concise": set verbosity

OpenAI calls `text.verbosity` "the main lever for balancing brevity against completeness." Values: `low`, `medium`, `high`. Their migration advice: "Prefer `text.verbosity` to control the default level of detail," use the prompt for the required content, structure and length, and check whether generic "be concise" lines still add anything.

API:

```json
{
  "model": "gpt-6.3-astra",
  "text": { "verbosity": "low" },
  "input": "Give me the status in one sentence: what is done and what is blocked."
}
```

Codex `config.toml`:

```toml
model = "gpt-6.3-astra"
model_reasoning_effort = "medium"
model_verbosity = "low"
```

Same thing for one run: `codex -m gpt-6.3-astra -c 'model_reasoning_effort="medium"'`.

Note: the Codex config reference describes `model_verbosity` as an optional Responses API verbosity override. It does not say anything Astra-specific, so check that it changes the output on your setup. `model_reasoning_summary` (`auto`, `concise`, `detailed`, `none`) controls reasoning summaries, not answer length.

Then put the real format in the prompt when it matters: "one sentence with status and blocker" is a format. "Be concise" is a guess.

## 7. Migrate one rule at a time

OpenAI's advice for moving prompts to 6.3:

1. Start from your current prompt. Do not rewrite it.
2. Remove broad formatting, coding style and frontend design instructions one at a time.
3. Keep any convention or output format your app actually depends on.
4. Compare each change on the same tasks, at your production reasoning settings.
5. Score task success first, then latency and cost per successful task.

If you rewrite the whole prompt at once and results change, you cannot tell whether the model or your edits did it.

Settings to change when moving from GPT-6.2 Astra:

| Where | Change |
|---|---|
| Codex | `$openai-docs migrate this project to gpt-6.3-astra` with the OpenAI Docs skill |
| Responses or Agents API | `model: "gpt-6.2-astra"` to `"gpt-6.3-astra"`. Most tools and effort settings can stay. |
| Pro mode | remove `mode: "pro"` from `reasoning`. Requests fall back to standard. Persistent reasoning is the suggested alternative. |
| Ultrafast, Responses API | change `service_tier: "ultrafast"` to `"fast"`, or omit it for the project default |
| Ultrafast, saved agents | set `service_tier` to `"fast"` or `"auto"` in the same update as `model`. Affects new sessions only. |
| Ultrafast, existing sessions | set `agent.service_tier` to `"fast"` or `null` in the same update as `agent.model` |

In the Agents API, if you change the model and omit the tier, `"ultrafast"` is kept and the update fails.

## Prices and limits

API, USD per million tokens:

| Rate | Input | Cached input | Cache write 30 min | Cache write 12 h | Output |
|---|---:|---:|---:|---:|---:|
| Standard, up to 272K input | $8 | $0.40 | $10 | $20 | $40 |
| Long context, over 272K input | $16 | $0.80 | $20 | $40 | $60 |

- Over 272K input tokens, the long-context rate applies to the whole request.
- Batch is half the Standard rate. Fast is twice the Standard rate at the same context length.
- Audio and video frames are billed as input tokens at these rates.
- Endpoints: Responses, Chat Completions, Batch. Tool calling needs Responses.
- Rate limits: Build 5,000 RPM / 1M TPM, Launch 10,000 RPM / 4M TPM, Grow 15,000 RPM / 40M TPM.

ChatGPT and Codex: rolling out to Plus, Pro, Business, Edu and Enterprise. OpenAI says Plus, Pro and Business get 3x the usage they had with GPT-6.2 Astra. Persistent mode can still use that up faster.

## Sources

- OpenAI, Introducing GPT-6.3 Astra (Dec 11, 2026): https://openai.com/index/introducing-gpt-6-3-astra/
- Using GPT-6.3 (what's new, migration, prompting best practices): https://developers.openai.com/api/docs/guides/latest-model?model=gpt-6.3-astra
- Persistent reasoning guide: https://developers.openai.com/api/docs/guides/persistent-reasoning
- Audio understanding guide: https://developers.openai.com/api/docs/guides/audio-understanding
- Video understanding tool guide: https://developers.openai.com/api/docs/guides/tools-video-understanding
- GPT-6.3 Astra model page (limits, pricing, tools): https://developers.openai.com/api/docs/models/gpt-6.3-astra
- Deployment checklist (verbosity, effort, tool calling): https://developers.openai.com/api/docs/guides/deployment-checklist
- Background mode: https://developers.openai.com/api/docs/guides/background
- Codex long-running work (Persistent mode and /goal): https://learn.chatgpt.com/docs/long-running-work
- Codex release note for GPT-6.3 Astra: https://learn.chatgpt.com/docs/whats-new/gpt-63-astra
- Codex config reference: https://learn.chatgpt.com/docs/config-file/config-reference
- Codex AGENTS.md guide: https://developers.openai.com/codex/guides/agents-md
- Codex model catalog (persistent budget): https://github.com/openai/codex/blob/main/codex-rs/models-manager/models.json
- GPT-6.3 Astra system card: https://deploymentsafety.openai.com/gpt-6-3-astra
- Model release notes: https://help.openai.com/en/articles/9624314-model-release-notes

Checked against OpenAI's docs on December 12, 2026.
