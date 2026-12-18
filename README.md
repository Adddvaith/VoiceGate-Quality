# VoiceGate Quality

Screen WAV recordings for clipping, silence and bandwidth loss before speech model inference.

Use a paths array of mono 16-bit PCM WAV files. Empty paths generates three synthetic signals. Frame RMS estimates quiet time and a Hann-windowed spectrum measures energy above 3.4 kHz. Flags indicate quality concerns only. A low high-band fraction is common for pure tones and some speakers. This does not detect deepfakes.

## Run locally

Use Python 3.12 in a virtual environment. The default run uses the included synthetic fixture.

```sh
python -m pip install -r requirements.txt
python main.py
python -m unittest -v
```

Copy [sample.json](sample.json) to `private-input.json`, edit the values and run `python main.py private-input.json`. Keep sensitive records out of version control.

## Example result

~~~json
{
  "silent": {
    "quiet": 1.0,
    "clipped": 0.0,
    "high_band": 0.0,
    "flags": [
      "mostly quiet"
    ]
  },
  "overloaded": {
    "quiet": 0.0,
    "clipped": 0.665,
    "high_band": 0.0006796963048939793,
    "flags": [
      "clipping",
      "limited bandwidth"
    ]
  },
  "wide": {
    "quiet": 0.0,
    "clipped": 0.0,
    "high_band": 0.0588235257246151,
    "flags": []
  }
}
~~~

