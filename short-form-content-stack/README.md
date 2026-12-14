# My whole short-form stack: iPhone raw to trial reels to DMs

A friend of mine runs a small company and asked how I actually run my short-form content with AI agents. Not one trick, the whole thing. So here it is, end to end.

**The short version.** I record on my iPhone and drop the raw in a Google Drive folder. An agent pulls it onto a rented Linux box, transcribes it with Whisper, cuts out my flubs and dead air, and a fresh Claude Code session builds the captions and motion graphics. Every render gets re-transcribed and checked before I see it. I review on a link from my phone. Then every hook I recorded goes out as its own Instagram trial reel, 15 minutes apart. 24 hours later the hook with the most views goes to my main feed, TikTok, YouTube Shorts and X. People comment a keyword and a DM funnel sends them the resource. The box gets deleted. My part is recording, approving, and reading one report a day.

This page is the map. Four other breakdowns in this repo go deep on single pieces, and I tell you below which one to read for what.

## The whole thing in one picture

```text
iPhone raw (4 hook takes + 1 body)
  -> Google Drive inbox
  -> agent rents a Linux box (Hetzner), streams the raw onto it
  -> Whisper transcribes with word timestamps
  -> rough cut: keep the last good take of every sentence, drop the gaps
  -> I pick the hooks
  -> Claude Code edit session: captions, titles, motion graphics, inside the safe zones
  -> transcript QA on every render
  -> review link on my phone, voice + drawing notes, repeat until I approve
  -> uniquify each hook version, post each as an IG trial reel, 15 min apart
  -> 24 h later: best hook by views goes to main feed + TikTok + YouTube Shorts + X (Blotato API)
  -> caption says "comment KEYWORD", Boosend DMs them the resource
  -> delete the box
```

## The tools

- **iPhone.** That's the camera. Nothing fancy.
- **Google Drive.** The inbox and the only real storage. Everything else is scratch.
- **Claude Code.** One long-running session that orchestrates, plus one fresh session per video that does the work.
- **Hetzner** (or DigitalOcean). Rented Linux boxes by the hour. Billing stops when you delete them.
- **Whisper** (whisper.cpp). Transcription with word-level timestamps.
- **ffmpeg.** Cutting, encoding, contact sheets, loudness.
- **An HTML-to-video renderer** like HyperFrames, or headless Chrome. Every graphic is a web page that gets rendered to frames.
- **Blotato.** One API that posts to Instagram, TikTok, YouTube Shorts and X.
- **Boosend.** Comment-keyword to DM funnels on Instagram.

## How it works, step by step

### 1. Record on the iPhone

I record vertical, one take, straight to camera. I say 4 different hooks back to back, then the body once, then the CTA. Flubs are fine. I just repeat the sentence. I'll often say instructions out loud too, like "that's hook number two" or "retake". The agent reads those from the transcript.

Why 4 hooks: the hook is the thing that decides if anyone watches. I don't guess which one is best. I test them.

### 2. Drop it in Drive

I upload the raw to one inbox folder in Google Drive. A tiny watcher script checks that folder every minute and pings my orchestrator agent when a new file shows up. That's the trigger for everything else.

One inbox, always. Then the agent moves the raw into a proper folder for that piece and keeps every version next to it. It never overwrites a version and never deletes from Drive. Old stuff goes to an Archive folder.

### 3. The agent rents a box

Video work is heavy and I don't want it on my own computer. So the agent rents a Linux box from Hetzner by API, joins it to my private network, installs ffmpeg and Whisper with one setup script, and streams the raw onto it.

Two things I learned the hard way:

- **Get at least 8 vCPUs** for Whisper and rendering. On a 4 vCPU box one Whisper run took over 17 minutes.
- **Keep keys off the box.** No Drive login, no posting keys, nothing. If the box gets compromised it exposes one video.

A box like that costs cents to tens of cents an hour. The agent deletes it the moment I approve the final.

### 4. Whisper and the rough cut

Whisper transcribes the whole raw with a start and end time for every word. Then the rough cut:

- Keep the **last good take** of every sentence. When I repeat a line, the last one is almost always the one I meant.
- Cut the dead air between sentences down to a short natural pause.
- Never drop a sentence I only said once.
- Catch restarts hiding inside one sentence. Whisper tidies speech, so "it can, it can take actions" sometimes comes back as clean text. The agent has to check word by word.

If the raw is iPhone HDR, it gets converted to normal SDR once (on a Mac, Apple's `avconvert` does this well) and then colour passes through untouched. No grading, no warming up my face.

### 5. I pick the hooks

Before anything gets edited, the agent sends me the list of hook takes it found, with the exact words. I pick which ones become versions. Usually all 4.

Then each hook becomes its own video: hook + the same body + CTA. The body is edited once and shared.

### 6. The Claude Code edit session

This is where it starts looking like a real edit. A fresh Claude Code session gets the locked cut, the word-level timeline and the style it should copy, and builds:

- **Captions** a few words at a time, timed to the words.
- **Title pills** at the top for the hook.
- **Graphics** that pop in only while I'm talking about that thing.
- **A full-screen "Comment KEYWORD" card** with a down arrow right after my last word.
- **Loudness** around -14 LUFS so it sounds right on every platform.

The safe zones matter a lot on 9:16. Instagram's buttons and caption cover the bottom and the right side, and the top has its own bar. My rules at 1080x1920:

- Word captions over my face sit centred around **y 1500**.
- Every other piece of text or graphic stays inside **x 110 to 970, y 270 to 1248**.
- Only the footage runs full frame.
- No zooming in on my face for emphasis. Emphasis goes on the graphics.

The agent also has to look at its own work before I do. It renders a preview, tiles it into a contact sheet, and checks for clipped text, overlaps, empty frames and anything in a safe zone. A worker saying "checks pass" isn't proof. A contact sheet is.

### 7. Transcript QA on every render

Every single render gets transcribed again and compared line by line with the script. The agent looks for:

- repeated phrases (a half take left next to the full retake)
- lost words or extra words
- gaps that are too long, or word endings clipped off
- lines that don't make sense anymore after the cut

It fixes and re-renders until that list is empty. One thing to know: Whisper merges repeated words, so "number four, number four" can come back as "number four". A second Whisper pass can't prove a repeat is gone. The agent has to look at the actual word timings around the cut.

### 8. The review link

I get one link per version. It opens on my phone, I watch it, and I talk: "at 0:12 this cut is too tight". I can also draw on a paused frame. When I hit submit, my voice notes get transcribed and pinned to the exact video time, and the edit session gets a clean numbered list of fixes.

We loop until I hit approve. Nothing gets rendered past a step I haven't approved.

### 9. Trial reels: one per hook

Now the testing. Each hook version goes out as its own Instagram **trial reel**. Trial reels are shown to non-followers first and don't show on your grid, so they're perfect for testing.

The catch: Instagram started burying my repeat copies. Same body, posted minutes apart, and copies 2, 3 and 4 would get 0 or 1 views. So every trial copy now goes through a uniquify script that changes the file a little (zoom, speed, colour, audio, trims, metadata), one different seed per version. And the trials go out **15 minutes apart**. Full story and the script are in the uniquify breakdown linked below.

### 10. 24 hours later: the winner goes everywhere

The next day the agent pulls the views for every trial reel. Most views wins. Average watch time breaks a tie.

The winning hook goes out as a normal post to my main Instagram feed, plus TikTok, YouTube Shorts and X, all through Blotato's API. The main post uses the **clean final**, not the uniquified trial copy.

Posting rules that saved me:

- **My own scheduler decides when to post**, not the posting tool. A cron fires at the slot and calls the API right then. One place owns the calendar.
- **Space posts at least 5 minutes apart.** A batch from one account in the same minute looks like a bot.
- **The first line of the caption is the CTA.** Then the body.
- **X gets a short caption** and gets skipped for videos over 2 minutes.
- **"Accepted" isn't "posted".** The agent polls every post until it says published, then reads the live caption back to make sure the CTA survived.

### 11. The DM funnel

The caption says "comment KEYWORD". Boosend watches the comments and runs the flow: public reply, a DM asking them to follow, a follow check, a DM asking for their email, then the link to the resource. For me the resource is a one-page breakdown like this one, plus a link to my community.

Two things to get right:

- **Bind the funnel to the specific post** after it's live, not to "all posts". Comments that come in before the bind get no DM.
- **Test it with a real comment from a different account** before calling it live. "Compiled" isn't proof. A real DM is.

### 12. Clean up

Final approved and in Drive? The agent deletes the box, closes out the edit session and marks the piece done. Then every morning I get one report: what posted, links, views, comments, funnel DMs, which hook won, and anything waiting on me.

## The rules that keep it from breaking

- **Every output gets checked by a tool before I see it.** Transcript QA, contact sheets, published status, real DMs.
- **Nothing goes public without me saying yes.** Hooks, the cut, the final, and the posting plan each get my OK.
- **One fresh session per video.** Clean context, nothing bleeds between pieces, one crash doesn't take down the rest.
- **Every note I give becomes a rule.** After each round of notes the agent proposes an edit to its own skill file so the same mistake doesn't happen twice. That's how it got good.
- **Delete boxes, don't stop them.** A stopped box still bills.

## How to use the other breakdowns

These four go deep on single pieces of this stack. Read them in this order if you're building it.

1. **[How an AI agent edits video with no mistakes](../ai-video-editing-workflow/)** is the machinery: the orchestrator and one-worker-per-video setup, the Drive inbox and watcher, renting and deleting boxes, the full Whisper rough cut and its checks, the review link with voice and drawing notes, Blotato verification and the Boosend funnel lessons. Read this first. It covers steps 2 to 8 and 10 to 12 above, plus starter prompts for each part.
2. **[The secret to editing videos with Claude (the exact prompt)](../claude-video-editing-prompt/)** is the fast way in. One reference video, your raw footage, one prompt. If you just want to see what Claude Code can do with your footage this afternoon, start here before building any pipeline.
3. **[Edit your reel like any reel you love](../edit-like-any-reel/)** is step 6 done properly. How to make the agent study a reference reel frame by frame, build every scene as a web page, cut your head out over the graphics, do captions that read on any background, and check itself before you see anything. Use its prompt as the brief for your edit session.
4. **[Instagram buried half my trial reels: the uniquify skill](../uniquify-trial-reels/)** is step 9. The numbers, every change the script makes and why, the full script, and the posting rules for trials. Run every trial copy through it.

## Set it up yourself

Don't build all of it at once. Each step below works on its own, so you get value from day one.

1. **Get the basics.** Claude Code, a Google Drive folder called `Inbox`, and ffmpeg plus Whisper on whatever machine will do the work. Make your Instagram a professional account so you can post trial reels.
2. **Do one edit by hand with the prompt.** Record a 45 to 60 second short with 2 or 3 hook takes. Use the prompt from [claude-video-editing-prompt](../claude-video-editing-prompt/) with a reel whose style you like. Watch how the agent checks itself.
3. **Write your style and safe zones down.** One file the agent reads every time: caption position (around y 1500), the text area (x 110 to 970, y 270 to 1248 at 1080x1920), fonts, colours, what you never want. Turn the hard rules into a lint script if you can.
4. **Make it a pipeline.** Follow [ai-video-editing-workflow](../ai-video-editing-workflow/) in its build order: the Drive watcher, then the box scripts, then the rough cut, then the review link. Test each on one video before adding the next.
5. **Lock in transcript QA.** Put it in the edit session's brief as a hard gate: every render re-transcribed and compared with the script, zero flags before you get a link.
6. **Set up trials.** Save the uniquify script from [uniquify-trial-reels](../uniquify-trial-reels/), test it on a 3 second clip, then post your first set: one trial per hook, one seed each, 15 minutes apart.
7. **Add posting.** Get a Blotato account and API key, connect your Instagram, TikTok, YouTube and X, and have the agent write a script that uploads once, posts per platform, polls until published and reads the caption back. Keep the key in a file the script reads, never in chat.
8. **Add the 24 hour winner pick.** A daily cron: pull views for yesterday's trials, pick the winner, post the clean final to every platform, 5 minutes between posts.
9. **Add the funnel.** Build one Boosend funnel by hand, test it from a second account, then have the agent clone it per keyword and bind it to each new post.
10. **Add the daily report.** One message every morning: what posted, views, DMs, which hook won, what's waiting on you. This is the part that lets you stop checking.

## Copy-paste starter prompt

Give this to your orchestrator once the pieces above exist. Fill in the brackets.

```text
You run my short-form pipeline. You never render anything yourself.

When a new raw lands in my Drive inbox:
1. Rent one Linux box with at least 8 vCPUs, set it up, and stream the raw onto it.
   No keys on the box. Delete it when I approve the final.
2. Transcribe the whole raw with Whisper, word timestamps. Read my spoken
   instructions ("hook two", "retake"). Send me the list of hook takes with their
   exact words and wait for my pick.
3. Start one fresh Claude Code session per video. Brief it with: the rough cut rules
   (last good take, short pauses, never drop a sentence said once), my style file,
   the safe zones (captions around y 1500, all other text inside x 110 to 970,
   y 270 to 1248 at 1080x1920), loudness around -14 LUFS, and a full-screen
   "Comment [KEYWORD]" card at the end.
4. Every render: re-transcribe it and compare it with the script. Zero repeats,
   lost words, long gaps or clipped words before I see it. Look at a contact sheet
   yourself before sending me anything.
5. Send me a review link per version. Turn my notes into a numbered fix list.
   Nothing gets rendered past a step I haven't approved.
6. When I approve: make one trial copy per hook with uniquify.sh, one different seed
   each, and post them as Instagram trial reels 15 minutes apart.
7. 24 hours later: read every trial's views, pick the winner (views, then average
   watch time), and post the clean final to Instagram, TikTok, YouTube Shorts and X
   through Blotato. 5 minutes between posts. First caption line is the CTA. Poll
   until each post says published and read the live caption back.
8. Bind the [KEYWORD] Boosend funnel to the new Instagram post. Confirm a real DM.
9. Every morning, send me one report: posts and links, views, DMs, which hook won,
   and everything waiting on me.
```

## What goes wrong

- **Small boxes.** Whisper on 4 vCPUs is painfully slow. Pay the extra cents.
- **Forgotten boxes.** Have the agent list every box on every check and delete any box with no live job.
- **Captions under the Instagram buttons.** Check the safe zones on a contact sheet, not by trusting the code.
- **A repeated line slipping through.** Whisper hides repeats. Make the agent check the word timings at every cut.
- **Posting all at once.** Space everything out. Trials 15 minutes, main posts 5 minutes.
- **A funnel that says live but sends nothing.** Bind it to the post and test with a real comment.
- **Calling a post done because the API said OK.** Poll until published and read the caption back.

## Want more like this?

The full video lessons and the rest of my agent workflows are inside my Skool community, **Agent Architects**: https://www.skool.com/agent-architects
