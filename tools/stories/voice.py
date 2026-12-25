#!/usr/bin/env python3
"""Narrate a story with Kokoro (Apache 2.0) through sherpa-onnx: one take per sentence or two, one track, one timeline.

    python3 tools/stories/voice.py lucy MODEL_DIR lucy-voice.wav [FOLDER_OF_RECORDINGS]

MODEL_DIR is kokoro-multi-lang-v1_0 from the sherpa-onnx releases on GitHub (tag tts-models).
The rests are part of the script: "pause" is the silence after a line, about a second between thoughts and two
where the picture changes. "say" is the spoken form of a line that is written differently, such as a number.
Reads tools/stories/scripts.json and pronounce.txt. Writes the wav and public/stories/<id>/words.json.
"""
import json
import subprocess
import sys
import tempfile
from pathlib import Path

import numpy as np
import sherpa_onnx
import soundfile as sf

HERE = Path(__file__).resolve().parent
RATE, HEART, SPEED = 24000, 3, .84


def main():
    story, model, target = sys.argv[1], Path(sys.argv[2]), sys.argv[3]
    script = json.loads((HERE / "scripts.json").read_text())[story]
    # A word missing from the lexicon is skipped without a warning, so names go in pronounce.txt.
    with tempfile.NamedTemporaryFile("w", suffix=".txt", delete=False) as lexicon:
        lexicon.write((model / "lexicon-us-en.txt").read_text() + (HERE / "pronounce.txt").read_text())
    kokoro = sherpa_onnx.OfflineTtsKokoroModelConfig(
        model=str(model / "model.onnx"), voices=str(model / "voices.bin"), tokens=str(model / "tokens.txt"),
        data_dir=str(model / "espeak-ng-data"), lexicon=lexicon.name)
    tts = sherpa_onnx.OfflineTts(sherpa_onnx.OfflineTtsConfig(
        model=sherpa_onnx.OfflineTtsModelConfig(kokoro=kokoro, num_threads=2)))
    at, track, lines = script["lead"], [np.zeros(int(RATE * script["lead"]))], []
    for line in script["lines"]:
        if "take" in line:  # a recording made elsewhere, such as Old Persian from the 3D place: "span" is the part to use
            a, b = line["span"]
            raw = subprocess.run(["ffmpeg", "-v", "error", "-ss", str(a), "-t", str(b - a), "-i", str(Path(sys.argv[4]) / line["take"]),
                                  "-ac", "1", "-ar", str(RATE), "-f", "f32le", "-"], capture_output=True, check=True).stdout
            take = np.frombuffer(raw, np.float32).copy()
            take *= .062 / np.sqrt(np.mean(take ** 2))  # about as loud as the narrator
        else:
            take = np.array(tts.generate(line.get("say", line["text"]), sid=HEART, speed=line.get("speed", SPEED)).samples)
        loud = np.where(abs(take) > .006)[0]
        take = take[max(0, loud[0] - 600):loud[-1] + 1800]
        take[-900:] *= np.linspace(1, 0, len(take[-900:]))
        end, rest = at + len(take) / RATE, int(RATE * line.get("pause", .55))
        lines.append({"id": line["id"], "start": round(at, 3), "end": round(end, 3), "text": line["text"]})
        track += [take, np.zeros(rest)]
        at = end + rest / RATE
    track.append(np.zeros(int(RATE * script["tail"])))
    at += script["tail"]
    sf.write(target, np.concatenate(track), RATE)
    words = {"duration": round(at, 3), "lines": lines}
    (HERE.parents[1] / f"public/stories/{story}/words.json").write_text(json.dumps(words, indent=1, ensure_ascii=False))
    print(story, round(at, 1), "seconds")


if __name__ == "__main__":
    main()
