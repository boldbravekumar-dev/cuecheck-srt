# CueCheck SRT

Check subtitle timing before you export a video. CueCheck reads a UTF-8 SubRip file locally, prints findings by block number and leaves your captions untouched. No uploads, packages or API keys. Requires Python 3.9+.

## Try it

Run these commands from the project directory.

```sh
python3 cuecheck.py example.srt
python3 cuecheck.py example.srt --min-gap 400 --json
```

The Hindi and English sample has a 300 ms pause. The first command passes. The second reports the actual gap and exits with status 1.

```json
[{"block": 2, "issue": "short_gap", "ms": 300}]
```

For your own file, replace example.srt with its path. Quote paths containing spaces. The default minimum gap is zero, so adjacent cues can touch. Choose a larger value only if your edit needs breathing room.

## Reading the report

Block numbers start at 1 and follow file order, even when the written cue numbers are incorrect. Block 0 denotes an empty file. The checker expects consecutive indices, blank lines between cues and timestamps like `00:00:01,500 --> 00:00:03,000`.

It flags malformed timing, missing dialogue, unexpected numbering, missing separators, reversed or zero durations, out-of-order starts, overlaps and short gaps. Overlaps are measured against the furthest previous end. Fix ordering and separators first and rerun for accurate gap measurements. Extended cue positioning and WebVTT are unsupported. The tool cannot determine whether the text matches the audio.

Exit codes are 0 for clean input, 1 for findings and 2 for usage or file errors.

## Contributing

Run `python3 -m unittest -v` before submitting a change. For parser bugs, include a minimal synthetic SRT example and the expected finding. Please keep private recordings and real transcripts out of issues.

MIT licensed. See LICENSE.
