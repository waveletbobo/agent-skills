---
name: ffmpeg-probe-verify
description: "Verify a rendered or edited video before delivery: probe the real streams with ffprobe, prefer lossless stream copy, re-probe the output, check it against the delivery spec, measure loudness, and look at a contact sheet. Use before shipping any video file, after any cut/merge/transcode, or when a platform rejects or mangles an upload."
---

# FFmpeg Probe-Verify

An agent that renders video tends to report the parameters it *asked for*,
not the file it *produced*. Encoders fall back, aspect ratios flip, audio
streams vanish, and the render log still says success. This gate measures
the file itself, before and after every operation, and makes the agent
look at frames from the actual output.

Method adapted from the public workflow of `kajisho5/ffmpeg-skill`
(MIT): probe first, lossless where possible, re-probe after, spec check,
contact sheet. This text is our own distillation; no third-party code is
copied or executed. The commands below call only your local
`ffmpeg`/`ffprobe` with fixed argument lists.

## When it fires

- Before delivering, uploading, or scheduling any rendered video.
- After any cut, merge, resize, or transcode — the output is a new file
  and gets measured as one.
- When a platform rejects, crops, or re-encodes an upload unexpectedly:
  probe what you actually sent before blaming the platform.

## The five steps

### 1. Probe first — measure, never guess

```bash
ffprobe -v quiet -print_format json -show_format -show_streams input.mp4
```

Record from the output, not from your render settings: duration,
width×height, frame rate, video codec, audio codec, sample rate,
channels. If there is no audio stream, that is a finding, not a detail.

### 2. Lossless where possible

Cutting or concatenating without changing pixels? Use stream copy
(`-c copy`) and skip the re-encode: faster, and it cannot degrade
quality or shift colours. Re-encode only when the picture itself must
change (resize, overlay, frame-rate conversion). State which one you
did and why in the delivery note.

### 3. Re-probe the output

Run step 1 again on the produced file and diff it against the source
probe. Every changed field must be one you intended to change. An
unintended change (1920×1080 in, 1080×1920 out; stereo in, mono out;
76s in, 74s out) stops delivery until explained.

### 4. Check against the delivery spec, field by field

Write the spec down before checking — for example a vertical short:
1080×1920, h264, aac, ≤180s. Then one line per field, pass or fail,
with the measured value as evidence:

```text
resolution  FAIL  1920x1080, spec 1080x1920
video_codec PASS  h264
audio_codec PASS  aac
duration    PASS  76.00s, max 180s
```

A spec with no written values is not a spec. A fail is reported as a
fail; it is never averaged away by the passes.

### 5. Measure loudness, then look at the frames

```bash
ffmpeg -nostdin -i input.mp4 -af loudnorm=print_format=json -f null -
```

Record `input_i` (integrated loudness, LUFS) and `input_tp` (true
peak). Then extract a contact sheet and actually look at it:

```bash
ffmpeg -nostdin -y -i input.mp4 -vf "fps=2,scale=360:-2,tile=3x2" -frames:v 1 contact-sheet.jpg
```

(Adjust `fps` so you get about six frames across the duration.) Black
frames, flipped text, cropped titles, and frozen segments are visible
in the sheet and invisible in every log. No sheet, no delivery claim.

## Receipt

Delivery is claimed only with a receipt containing: source probe,
output probe, the field-by-field spec lines, loudness numbers, and the
contact sheet path. "Rendered successfully" without the receipt counts
as unverified.

## Dated check (2026-12-12)

Run against two synthetic files generated the same day
(`testsrc2` + 440 Hz sine, 3s, libx264/aac): a 1080×1920 file passed
all four spec fields, and a 1920×1080 file failed resolution against
the vertical spec while passing codec and duration — the exact
landscape-for-vertical mix-up this gate exists to catch. Loudness
(`input_i` −21.82 LUFS, `input_tp` −17.69 on both, ffmpeg 8.1.2) and
contact-sheet extraction ran on both. Earlier production use
(2026-12-05) caught a real 76.00s landscape render being prepared for
a vertical slot; h264/aac/duration passed, resolution failed,
`input_i` measured −16.12 LUFS.

## Hard exclusions

- Never accept a shell string or filtergraph from untrusted input;
  fixed argument lists only.
- Never install third-party ffmpeg skill packs by piping a remote
  script into a shell. Read the method, re-implement the one operation
  you need, verify it with this gate.
- This gate measures and verifies; it does not choose your renderer,
  editor, or platform settings.
