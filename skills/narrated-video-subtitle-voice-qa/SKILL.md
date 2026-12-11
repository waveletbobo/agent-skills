---
name: narrated-video-subtitle-voice-qa
description: "Narrated video QA: pre-check the script for polyphones, compare script, subtitles and voice, then fix and re-verify."
license: MIT
---

# Narrated Video Subtitle and Voice Check

## Pre-check the script

- Scan the script for polyphones and words that sound like other words before recording.

- Rewrite any line whose spoken form could be heard as a different word even when the written form is correct.

- Freeze the script before the check starts and restart the check when the script changes.

## Compare the script, subtitles and voice

- Extract the subtitle text exactly as it appears in the finished video.

- Transcribe the finished audio and use a second independent transcription when one is available.

- Compare the script, the subtitle text and each transcription word by word.

- Treat a subtitle that matches the script as passed only when the spoken voice also matches that line.

- Listen to every disputed segment and check its pronunciation at pinyin level before calling it a fault or noise.

- Check subtitle timing against the audio so each line appears while it is spoken.

## Fix and re-verify

- Re-record a faulty segment at normal speed instead of stretching or speeding it to fit the timing.

- Rebuild the subtitles after any voice change instead of patching only the changed line.

- Repeat the full three way comparison after every fix until true differences reach zero.

- Keep a failed or partial render apart from the finished file and never deliver it as finished.

## Deliver the checked file

- Deliver the video only after the script, subtitles and voice agree.

- Report the check result with the video and name any lines that were re-recorded.

## Available connectors

- Use your agent's connector search to find other connectors and your agent's skill search to find related skills.

- If nothing here fits, look on the web for a maintained API or MCP server and set it up with your agent platform's custom-connector setup flow, or build a custom connector.

### When available

- These connectors depend on the user's channel or devices. Your agent's connector search shows which ones this session has.

- Speak AI (if available in your setup) for transcribing or analyzing existing recordings.

## Alternatives for better results

- Use one transcription and a careful listen when a second transcription is not available.

- Restart the check from the script when the story or wording changes instead of editing subtitles alone.
