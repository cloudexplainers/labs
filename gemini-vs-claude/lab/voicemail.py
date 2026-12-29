#!/usr/bin/env python3
"""Makes voicemail.mp3: a made-up vet's voicemail with two slips of the tongue, phone sound, a room and one meow. Needs the voice key, so it runs on the Mac.
  python3 voicemail.py            # voice it (one call), then mix; keeps voicemail_dry.wav and only re-mixes if that exists
"""
import pathlib, subprocess, sys
HERE = pathlib.Path(__file__).resolve().parent; RS = HERE.parents[2]
TEXT = ("Hi! This is Maple Street Vet, calling about your cat. Good news: the hair tie is out, and she's doing fine. "
        "So, you can pick her up today, at four fifteen. ... Oh, hang on. No, four fifteen just went. Make it five forty. "
        "Please don't give her any food before eight tonight. "
        "And the front door is stuck, so come to the side door. The code is seven, three, nine, two. ... Sorry! Seven, three, two, nine. Okay. Bye!")
if __name__ == "__main__":
    dry, out = HERE / "voicemail_dry.wav", HERE / "voicemail.mp3"
    if not dry.exists():
        sys.path[:0] = [str(RS), str(RS.parent)]
        import generate_voiceover as g
        dry.write_bytes(g.gemini_tts(TEXT, "Sulafat", g.gemini_key()))
    # the phone band, a soft room under it, and a cat who has opinions
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", str(dry), "-f", "lavfi", "-i", "anoisesrc=color=brown:amplitude=0.05:seed=7", "-i", str(RS / "public/sfx/meow.wav"), "-filter_complex",
        "[0]aresample=24000,highpass=f=300,lowpass=f=3400,volume=1.5[v];[1]aresample=24000,volume=0.5[n];[2]aresample=24000,adelay=6200|6200,volume=0.35[m];[v][n]amix=inputs=2:duration=first:normalize=0[a];[a][m]amix=inputs=2:duration=first:normalize=0",
        "-ac", "1", "-b:a", "128k", str(out)], check=True)
    print(out)
