# The secret to editing videos with Claude (the exact prompt)

You commented VIDEO, so here's the exact 3-step setup and copy-paste prompt from the video.

*(Want my full automated pipeline with Drive inbox, cloud VMs, Whisper cuts, and posting scripts? That's in [`ai-video-editing-workflow/`](../ai-video-editing-workflow/) and [`edit-like-any-reel/`](../edit-like-any-reel/).)*

**The short version.** Don't try to describe a good edit from scratch. Get Claude Code to study a video whose editing style you already love, hand it your raw footage, and give it a prompt that forces transcript verification, dense frame inspection, and multi-iteration hill climbing until the edit passes.

## The 3-step workflow

1. **Find a reference video** whose editing style, pacing, layout switching, and graphics you want to match.
2. **Open a Claude Code session** running **Opus 5.5 High** (or a stronger model).
3. **Drop in both inputs** (the link to the reference video + your completely raw video footage) and paste the exact prompt below.

## The exact prompt

Copy and paste this into Claude Code along with your reference video link and the path to your raw footage:

```text
Reference video: <PASTE LINK HERE>
Raw footage: <PATH TO YOUR RAW VIDEO FILE>

Please edit the raw video footage in the exact style as the video provided in the link.

To validate that your outputs are perfect, please make sure that the transcript of the video is audibly and conceptually perfect.

Please sample, view, and critique a high density of frames from any key moments where there's editing in the video.

Please hill climb the visual and audio aspects of this video through multiple iterations until you verify that the entire video is perfect.
```

## Why each line of this prompt matters

If you leave out any of the verification lines, the agent is more likely to stop at a rough first draft that looks okay in code and looks rough when you watch it:

1. **"Please edit the raw video footage in the exact style as the video provided in the link."** gives the agent a concrete visual target. Instead of guessing generic captions and zoom cuts, it pulls frames from the reference video and copies its pacing, typography rhythm, and layout changes.
2. **"To validate that your outputs are perfect, please make sure that the transcript of the video is audibly and conceptually perfect."** forces the agent to re-transcribe its own rendered cut and verify that no words were clipped, doubled, or left as half-takes, and that the spoken argument flows cleanly.
3. **"Please sample, view, and critique a high density of frames from any key moments where there's editing in the video."** forces the agent to actually *look* at its own rendered frames (transitions, title cards, graphics, captions, safe zones) using vision instead of assuming FFmpeg or HTML rendered cleanly.
4. **"Please hill climb the visual and audio aspects of this video through multiple iterations until you verify that the entire video is perfect."** stops one-shot quitting. The agent critiques its render, fixes the defects it finds, re-renders, and re-checks until visual and audio checks pass cleanly.

Results vary, so review the final cut yourself.

## Quick tips before you let it loop

- **Give it the tools it needs once:** make sure `ffmpeg`, `ffprobe`, and a transcription tool (like Whisper) are installed in your environment so Claude can cut, measure loudness, transcribe, and extract frames on its own.
- **Keep raw footage truly raw:** you don't need to pre-cut mistakes or retakes. Tell Claude which hook/takes to keep only if you recorded multiple versions on purpose.
- **Check audio loudness:** if you're posting to IG Reels, TikTok, and YouTube Shorts, adding "normalize audio to -14 LUFS with true peak at or below -1.5 dBTP" gets you close to the loudness level most platforms normalize toward.
- **Start with one 45 to 60 second clip:** try this loop once on a single short video so you can watch how the agent critiques and improves its own frames.

## Want more like this?

More breakdowns and the full lessons are inside my Skool community, **Agent Architects**: https://www.skool.com/agent-architects
