import json

import wave
import numpy as np


def inspect(x, sr):
    n = sr // 50
    if sr < 8000 or len(x) < n:
        raise ValueError("Need at least 20 ms at 8 kHz or higher")
    frames = x[: len(x) // n * n].reshape(-1, n)
    quiet = float(np.mean(np.mean(frames**2, axis=1) < 1e-5))
    clip = float(np.mean(abs(x) >= 0.999))
    power = (abs(np.fft.rfft(frames * np.hanning(n))) ** 2).sum(axis=0)
    high = float(
        power[np.fft.rfftfreq(n, 1 / sr) > 3400].sum() / max(power.sum(), 1e-12)
    )
    return dict(
        quiet=quiet,
        clipped=clip,
        high_band=high,
        flags=[
            k
            for k, v in {
                "mostly quiet": quiet > 0.6,
                "clipping": clip > 0.01,
                "limited bandwidth": high < 0.001 and quiet < 0.6,
            }.items()
            if v
        ],
    )


def run(d):
    if not d["paths"]:
        t = np.arange(16000) / 16000
        tone = np.sin(2 * np.pi * 440 * t)
        return {
            k: inspect(x, 16000)
            for k, x in {
                "silent": 0 * t,
                "overloaded": np.clip(2 * tone, -1, 1),
                "wide": 0.4 * tone + 0.1 * np.sin(2 * np.pi * 4000 * t),
            }.items()
        }
    out = {}
    for path in d["paths"]:
        with wave.open(path, "rb") as w:
            if w.getnchannels() != 1 or w.getsampwidth() != 2:
                raise ValueError("Expected mono PCM16")
            out[path] = inspect(
                np.frombuffer(w.readframes(w.getnframes()), dtype="<i2") / 32768,
                w.getframerate(),
            )
    return out


if __name__ == "__main__":
    import argparse
    from pathlib import Path

    parser = argparse.ArgumentParser(
        description="Screen WAV recordings for clipping, silence and bandwidth loss before speech model inference."
    )
    parser.add_argument("input", nargs="?", default="sample.json")

    args = parser.parse_args()
    payload = json.loads(Path(args.input).read_text(encoding="utf-8-sig"))
    print(json.dumps(run(payload), indent=2, ensure_ascii=False, allow_nan=False))
