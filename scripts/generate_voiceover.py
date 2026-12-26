#!/usr/bin/env python3
"""Generate the af_heart voiceover for Human From the Start (93s film).

Segments are synthesized with Kokoro (kokoro-onnx) at speed 0.9, placed at
fixed timestamps, DC-bias removed per segment (Kokoro outputs carry a DC
offset), edge-faded, and assembled into one 24 kHz mono WAV that the Blood
film reads as its voice bus (MixGraph resamples to 48 kHz).

Usage:
    pip install kokoro-onnx soundfile   # plus espeak-ng on PATH
    # download kokoro-v1.0.onnx + voices-v1.0.bin into a models directory
    python3 scripts/generate_voiceover.py \
        --models-dir /path/to/models \
        --out assets/human_from_start_vo.wav
"""
import argparse
import pathlib

import numpy as np
import soundfile as sf
from kokoro_onnx import Kokoro

SR = 24000
TOTAL_S = 93.0

# (start_seconds, text) — closing segment is given as explicit IPA phonemes
# so "live" is pronounced with the short vowel /lɪv/.
SEGMENTS_TEXT = [
    (0.3, "This is one human life, from conception to infant. Life begins at fertilization."),
    (7.7, "Egg and sperm are body parts. They are cells from the mother and the father."),
    (12.6, "Together, egg and sperm form one new cell. A new human body has begun, with complete DNA that is distinct from both parents."),
    (22.7, "Cells multiply and organs form slowly: heart, brain, arms, and legs. The child has her own distinct body, she is not a part of the mother."),
    (34.0, "Her lungs, liver, kidneys, limbs, and face each develop at just the right time."),
    (40.3, "Birth changes location, not identity. The infant is the same human as the embryo and the fetus before birth."),
    (48.6, "Pregnancy costs the mother time, energy, and blood. The mother's body supports her own body and the child's body. Dependence does not decide humanity, because a newborn is dependent too."),
    (64.6, "Consider a kidney patient who needs a transplant. If no donor gives a kidney, the patient may die from disease, and no person kills the patient. Ending a pregnancy directly ends a child's life, so ending a pregnancy is killing."),
]
SEG8_PHONEMES = (
    "ðə sˈeɪm hjˈuːmən lˈɪvz frəm kənsˈɛpʃən ˈɑnwɚd θruː "
    "ðə zˈaɪɡoʊt, ˈɛmbriˌoʊ, fˈiːtəs, ənd ˈɪnfənt stˈeɪdʒəz. "
    "hjˈuːmənz ɑɹ hjˈuːmənz. lˈɛt ðəm lˈɪv."
)
SEG8_START = 82.2


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--models-dir", required=True, help="dir containing kokoro-v1.0.onnx and voices-v1.0.bin")
    ap.add_argument("--out", default="assets/human_from_start_vo.wav")
    ap.add_argument("--voice", default="af_heart")
    args = ap.parse_args()

    models = pathlib.Path(args.models_dir)
    kokoro = Kokoro(str(models / "kokoro-v1.0.onnx"), str(models / "voices-v1.0.bin"))

    placements = []
    for start_s, text in SEGMENTS_TEXT:
        samples, sr = kokoro.create(
            text, voice=args.voice, speed=0.9, lang="en-us",
            sentence_pause=0.35, clause_pause=0.15,
        )
        placements.append((start_s, samples, sr))
    samples, sr = kokoro.create(
        SEG8_PHONEMES, voice=args.voice, speed=0.9, lang="en-us",
        is_phonemes=True, sentence_pause=0.35, clause_pause=0.15,
    )
    placements.append((SEG8_START, samples, sr))

    out = np.zeros(int(TOTAL_S * SR), dtype=np.float32)
    fade_n = int(0.08 * SR)
    ramp = (0.5 - 0.5 * np.cos(np.linspace(0, np.pi, fade_n))).astype(np.float32)
    for start_s, samples, sr in placements:
        assert sr == SR, sr
        seg = samples.astype(np.float32).copy()
        if seg.ndim > 1:
            seg = seg[:, 0]
        seg -= np.float32(np.mean(seg))  # remove Kokoro DC bias
        n = min(len(seg), fade_n)
        seg[:n] *= ramp[:n]
        seg[-n:] *= ramp[:n][::-1]
        a = int(start_s * SR)
        b = min(len(out), a + len(seg))
        out[a:b] += seg[: b - a]
        print(f"segment at {start_s:5.1f}s  ends {(a + len(seg)) / SR:5.2f}s")

    peak = float(np.max(np.abs(out)))
    if peak > 0.89:
        out *= 0.89 / peak
    pathlib.Path(args.out).parent.mkdir(parents=True, exist_ok=True)
    sf.write(args.out, out, SR)
    print(f"wrote {args.out} ({TOTAL_S:.0f}s @ {SR} Hz, peak {peak:.3f} before trim)")


if __name__ == "__main__":
    main()
