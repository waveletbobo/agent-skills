---
name: visual-delivery-acceptance-gate
description: "Visual delivery acceptance gate: check finished images and films side by side against a named benchmark, with a full end-to-end watch and music source check."
license: MIT
---

# Visual Delivery Acceptance Gate

## Name the benchmark before you check

- Name one same category benchmark original before you check any finished image or film.

- Record that benchmark norm in numbers before you start the check and use those numbers as the check standard.

- Stop the check when no benchmark original is available and do not substitute a description or a remembered sample for it.

- Treat a scorecard as a self check only and never let it decide pass or fail on its own.

## Check the finished image beside the benchmark

- Open the finished image yourself in the main session before you present it.

- Place the benchmark original and the finished image side by side and compare them at the same size.

- Measure the benchmark proportions first and compare the finished image against them.

- Re-measure the benchmark original for each finished film and do not reuse proportions measured for an earlier film or a template.

- Check every text element against the playback safe area of the platform where the film will publish and view the frame with that platform overlay in place.

- Rework any text that falls into the platform overlay or sits closer to the edge than the benchmark text does.

- Rework the finished image when any measured share differs from the benchmark by more than 10 percent.

- Write a difference list that names every visible difference and states for each one whether it was changed or kept and why it was kept.

- Present the side by side pair and the difference list with the image and do not present the image alone as accepted.

## Watch the finished film end to end

- Watch the finished film itself from start to finish before you present it.

- Do not decide motion, rhythm or stiffness from still frames or from a cover image alone.

- Build a per segment action beat table that names one explicit action for each plot point and the movement that carries it.

- Compare each segment against the benchmark shot structure and rework any segment that has no action, no movement or no new beat where the benchmark has one.

- Present the film only after the full watch and the action beat table are complete.

## Measure the motion density of the finished film against the benchmark

- Measure the finished film itself and record its motion events per minute and its camera hold and move shares beside the same numbers measured from the benchmark original for this film.

- Record both sets of numbers in the acceptance sheet and never pass a film on still frames or on the benchmark numbers alone.

- Rework the film when its motion density is less than half the benchmark density and the shortfall is not covered by the substitution rule below.

- Name the movement that carries each visual beat and check that the beat lands on a music beat of the finished track.

- Rework a beat that lands off the music beat or a track whose tempo and momentum do not match the benchmark track measured for this film.

## Scan the background for banned effects and substitute instead of deleting dynamics

- Scan frames from the start, middle and end of the finished film for glow, neon gradients, glow particles, coloured dot backgrounds and bokeh dot backgrounds.

- Hold the film when any banned effect is present and rework the background to a clean solid colour before delivery.

- Record the gap in numbers when part of the benchmark motion comes from a banned effect layer and name the substitute motion you used instead, such as camera movement, scale change, stroke drawing or physics movement.

- Never remove a banned effect by deleting the dynamics with it and rework the segment until the substitute motion carries the beat.

## Compare the motion skeleton across a batch

- Name the motion engine or skeleton used by each film when you accept more than one film from the same batch.

- Compare the skeletons across the batch and hold the batch when two films share the same skeleton with only the background or parameters changed.

- Rework a held film on a different skeleton and record the new skeleton name in the acceptance sheet before delivery.

## Check the music source before you present a film

- Read the original sound name and its creator from the same topic hit video page before you choose music for the film.

- Use only that exact original sound in the film and do not substitute a library track or a generated pad or a classical piece you picked yourself.

- Listen to the finished film audio from start to finish and confirm the track matches the named original sound in style and vocal form.

- Hold the film when you cannot read the hit page sound or when the audio does not match and rework the audio before delivery instead of presenting it for the user to reject.

- Check the creator own official upload of the same recording on another platform before you ask the user to record or capture the sound.

- Never hand the user a recording or capture step when that official upload carries the same recording and solve the capture on your side instead.

- Name the original sound and its hit source when you deliver the film.

## Three-point sync check for numeric and text beats

- For every beat that pairs a sentence with a number or animated value, extract three frames — beat start, beat middle, and settled end — and verify the on-screen text and the value agree at all three points, not only at the settled frame.
- A count-up or roll animation must land on its final value within the first 40% of the beat and hold it for the remaining 60%; a sentence displayed in full while its number is still mid-roll counts as a mismatch and fails the beat.
- The main session's own verification must include mid-beat frames; settled-frame-only checks do not count as personal verification.
- The acceptance sheet lists the three-point result for every numeric beat; a missing entry blocks delivery.

## Word-timing sync check for numeric beats

- For every numeric beat, extract the narration's per-word timestamps from the finished film's own audio (Whisper word_timestamps; local faster-whisper tiny model, CPU, no key, no upload) and check each spoken number-word against the frame at that timestamp.
- A conclusion line or settled value must not appear on screen more than 0.5s before the narration speaks the number it states; a number spoken while its on-screen value is still mid-roll is a mismatch unless the roll lands within the same beat.
- Timing/evidence scripts, if used, live outside this skill package; bring your own word-timing tool.
- Record the check in the acceptance sheet as: spoken number-word, its timestamp, the frame read at that timestamp, pass or fail. A fail blocks delivery the same way a three-point mismatch does.
- Example failure this catches: the narration speaks a number several seconds after the on-screen conclusion line showing that number already appears, so the visual leads the narration. The method catches audio-visual desync the eye misses; word-timestamp tools carry about ±0.2s error, so only gaps above 0.5s count as fails.

## Report acceptance only after both checks

- Report a visual deliverable as accepted only after the side by side check and, for a film, the full watch, the motion density measurement, the banned effect scan, the batch skeleton comparison when the batch has more than one film, and the music source check are all complete.

- Name any defect you found and fixed during those checks when you deliver the item.

- Hold an item that fails either check and rework it before delivery instead of presenting it for the user to find its defects.

## Available connectors

- Use your agent's connector search to find other connectors and your agent's skill search to find related skills.

- If nothing here fits, look on the web for a maintained API or MCP server and set it up with your agent platform's custom-connector setup flow, or build a custom connector.

## Alternatives for better results

- View the finished image at the size viewers will see it first and rework a hook that cannot be read at that size.

- Rework a failing film from the benchmark shot skeleton instead of patching isolated frames.
