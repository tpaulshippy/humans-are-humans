# Humans Are Humans

**Human From the Start** — a 93-second animated film (1920×1080, 60fps) about
human development and dignity, made with the
[Bloodshot](https://github.com/anomalyco/bloodshot) engine.

The animation follows one continuous human body from fertilization to infancy,
at true relative scales (with a log size readout and a true-proportion weeks
timeline): shaded cells cleave 1→2→4→8, form a blastocyst, rearrange into the
embryonic disc and differentiate into a solid body — heart beating (audibly,
from its formation) — grow through the fetus, and uncurl at birth into the
infant. Af_heart narration and a slow D-major music bed run throughout.

> Humans are humans. Let them live.

## Contents

- `film/human_from_start.blood` — the complete Bloodshot film source
  (animation, developmental morphs, timeline/scale indicators, score,
  heartbeat, and the voice/music mix).
- `assets/human_from_start_vo.wav` — the Kokoro `af_heart` voiceover track
  the film reads at build time.
- `scripts/generate_voiceover.py` — regenerates the voiceover (segment texts,
  placements, DC removal) from the Kokoro model.
- The rendered film is attached to the
  [v1.0 release](https://github.com/tpaulshippy/humans-are-humans/releases).

## Building the film

The film is a Bloodshot film, so it builds inside a Bloodshot checkout
([engine repo](https://github.com/anomalyco/bloodshot); macOS 15+ / Apple
Silicon):

```sh
git clone https://github.com/anomalyco/bloodshot && cd bloodshot
./scripts/bloodshot setup

# place this repo's film + voiceover into the checkout:
cp /path/to/humans-are-humans/film/human_from_start.blood src/examples/flagship/
cp /path/to/humans-are-humans/assets/human_from_start_vo.wav target/

./scripts/bloodshot verify human_from_start   # expect CLEAN, 5580 frames
./scripts/bloodshot render human_from_start target/human_from_start.mp4
```

## Regenerating the voiceover

Requires Python with `kokoro-onnx` and `soundfile`, `espeak-ng` on PATH, and
the Kokoro v1.0 model files (`kokoro-v1.0.onnx`, `voices-v1.0.bin`):

```sh
pip install kokoro-onnx soundfile
python3 scripts/generate_voiceover.py \
    --models-dir /path/to/models \
    --out assets/human_from_start_vo.wav
```

Segment texts, start times, and the phoneme-encoded closing line
(/lɪv/ in "live") are all in the script.

## Notes

- Narration: Kokoro TTS, voice `af_heart`, speed 0.9.
- Music: composed in-engine with Bloodshot's Score package (D-major FM pluck
  chords + sub bass), ducked under the voice.
- Heartbeat: synthesized lub-dub ticks synced to the animated heart pulse,
  from its formation (~31s) to the end of the film.

## License

Film source and scripts are MIT licensed (see `LICENSE`). The Bloodshot
engine itself is MIT licensed by Anomaly and lives in its own repository.
