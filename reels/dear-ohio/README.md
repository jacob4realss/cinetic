# Dear Ohio: moving storyboard

`SCRIPT.md` is the full script. The code turns four still frames (`img/`) into an 11-second test with blinks,
voice-driven mouths, depth parallax and light effects. No paid service is used.

Work in a scratch folder holding these scripts:

1. Convert `img/*.jpg` to `img/*.png` and create `models depth hi vo qa fonts`.
2. `pip install kokoro-onnx soundfile onnxruntime opencv-python-headless numpy pillow scipy`
3. Models: `models/kokoro.onnx` and `models/voices.bin` (kokoro-onnx v1.0 release), `models/depth.onnx`
   (onnx-community/depth-anything-v2-small), `models/sr.onnx` (gagni/real-esrgan-general-x4v3-onnx).
   Font: `fonts/f.ttf` is Fredoka SemiBold (`@expo-google-fonts/fredoka`).
4. `python depth.py`, `python vo.py`, and `python sr.py <horse|couch|galaxy|street>` for each frame.
5. `python puppet.py still 3.5 7.0` checks single moments. `python puppet.py render <i> 4` for i = 0 to 3
   renders the clip in four parts. `python sound.py` writes `mix.wav`. Join the parts and the sound with ffmpeg.
