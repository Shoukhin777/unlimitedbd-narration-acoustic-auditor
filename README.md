# UnlimitedBD Narration Acoustic Auditor

Created and owned by Shoukhin.

Measure speech-track loudness variation, long quiet intervals and clipping indicators from PCM samples without claiming a subjective voice naturalness score.

## Quick start

Python 3.10+; no third-party Python packages.

~~~sh
python tool.py example.json
python tool.py --media LOCAL_FILE
python -m unittest -v
~~~

See [example.json](example.json) for the synthetic input schema and configurable thresholds. Exit code 0 means the input was processed, not that a release has been approved. Exit code 2 means invalid input or analysis unavailable.

## Scope and limitations

Measures signal-level proxies, not pronunciation, language fluency, emotion, prosody quality or naturalness. A clean signal does not establish human-sounding narration. Silence may be intentional.

Media mode uses only trusted local files up to 512 MiB, installed FFmpeg/FFprobe, and bounded sample windows (generally first 30 seconds; native frames capped at 1800). No video upload or modification. External FFmpeg distribution licenses apply.

This is an original standalone community implementation. It contains no production credentials, private deployment data or third-party media. Synthetic fixture generation is included where applicable. Local tests do not certify live production, subjective media quality or external services.

## Search topics

#Narration #AudioAnalysis #SpeechQuality #Pcm #Python #OpenSource #UnlimitedbdLabs #Automation

## License

MIT. See LICENSE.
