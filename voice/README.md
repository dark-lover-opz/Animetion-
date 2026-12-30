# Voice tool: credits and licences

| Part | Made by | Licence |
| --- | --- | --- |
| `encoder.onnx`, `decoder.part0-3`, `tokens.json` | [ZipVoice](https://github.com/k2-fsa/ZipVoice) distill, 8-bit version from the [sherpa-onnx](https://github.com/k2-fsa/sherpa-onnx) releases. The decoder is one file cut into four parts. | Apache-2.0 |
| `vocoder.onnx` | [Vocos](https://github.com/gemelo-ai/vocos) 24 kHz, made smaller (8-bit) for this studio | MIT |
| `../vendor/ort*` | [ONNX Runtime Web](https://github.com/microsoft/onnxruntime) 1.31.1 | MIT |
| `../vendor/phonemizer.js` | [phonemizer.js](https://github.com/xenova/phonemizer.js) 1.2.1, which contains [eSpeak NG](https://github.com/espeak-ng/espeak-ng) | Apache-2.0, and GPL-3.0 for eSpeak NG |
| `voices/*.mp3` | Made by a computer with [Kokoro](https://github.com/hexgrad/kokoro). They are not recordings of people. | Apache-2.0 |

Only copy a voice that is yours, or the voice of someone who said yes.
