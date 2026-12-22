import asyncio, os, re, shutil, subprocess, wave
import numpy as np
import edge_tts
import imageio_ffmpeg

ROOT = r"d:\Swiggy"
VIDEO_IN = os.path.join(ROOT, "Swiggy_Campus_Kitchen_Demo.mp4")
VIDEO_TMP = os.path.join(ROOT, "_demo_with_audio_tmp.mp4")
AUDIO_DIR = os.path.join(ROOT, "_audio_build")
VOICE = "en-IN-NeerjaExpressiveNeural"
TOTAL_DUR = 81.77
SR = 44100

if os.path.exists(AUDIO_DIR):
    shutil.rmtree(AUDIO_DIR)
os.makedirs(AUDIO_DIR, exist_ok=True)

FF = imageio_ffmpeg.get_ffmpeg_exe()

# Exact screen-synced cues mapped from sheet.jpg (0s to 81.77s)
# Tuple: (id, target_start_sec, max_end_sec, rate, text)
CUES = [
    ("01_intro",     0.2,  3.9, "+10%", "Welcome to Swiggy Campus Kitchen, built for IIT Gandhinagar."),
    ("02_pincode",   4.1, 10.6, "+12%", "Each pincode maps to one college store. Switching to 382355 loads the live campus menu."),
    ("03_browse",   10.9, 18.2, "+12%", "Keep your mess rice and dal, and upgrade just the sabzi. Here we add Paneer Butter Masala and a Raita combo."),
    ("04_cart",     18.7, 22.8, "+10%", "Open the cart drawer to see your total — free shared drop, no group chat."),
    ("05_checkout", 23.2, 31.1, "+14%", "At checkout, pick your hostel desk, apply coupon CAMPUS 10 to save ten rupees, and select Campus Wallet."),
    ("06_ticket",   31.5, 38.6, "+10%", "Order placed! You get a single-use QR pass, C K 5510, held as Reserved until cutoff."),
    ("07_kitchen",  39.2, 47.6, "+12%", "Now inside the Restaurant Partner Portal, SpiceCraft Kitchen checks batch weights and confirms reserved orders for cooking."),
    ("08_prep",     48.2, 54.9, "+12%", "The kitchen moves C K 5510 from Confirmed to Preparing, and marks it Ready for the 8 PM pickup."),
    ("09_scan",     55.4, 63.4, "+14%", "At the hostel desk, one scan marks the meal Collected. Re-scanning the same code is instantly rejected!"),
    ("10_admin",    64.2, 71.0, "+12%", "Next, the Admin Console gives operations full control across the campus."),
    ("11_matrix",   71.4, 75.3, "+14%", "Update pincodes and dish availability from one live matrix."),
    ("12_outro",    75.6, 81.4, "+12%", "Test the 61-portion trip cliff live before scaling. Keep the mess. Upgrade the meal."),
]

def get_dur_sec(path):
    res = subprocess.run([FF, "-i", path], capture_output=True, text=True)
    m = re.search(r"Duration:\s*(\d+):(\d+):(\d+\.\d+)", res.stderr)
    if not m:
        return 0.0
    return int(m.group(1))*3600 + int(m.group(2))*60 + float(m.group(3))

def decode_to_mono_f32(path):
    raw = subprocess.run(
        [FF, "-i", path, "-f", "f32le", "-acodec", "pcm_f32le", "-ac", "1", "-ar", str(SR), "-"],
        capture_output=True, check=True
    ).stdout
    return np.frombuffer(raw, dtype=np.float32).copy()

async def generate_all_tts():
    clips = []
    for cid, start, max_end, rate, text in CUES:
        mp3_path = os.path.join(AUDIO_DIR, f"{cid}.mp3")
        comm = edge_tts.Communicate(text, VOICE, rate=rate)
        await comm.save(mp3_path)
        dur = get_dur_sec(mp3_path)
        budget = max_end - start
        # If slightly over budget, speed up gently using ffmpeg atempo so zero overlap!
        final_path = mp3_path
        if dur > budget and budget > 0.5:
            tempo = min(1.32, dur / (budget - 0.15))
            sped_path = os.path.join(AUDIO_DIR, f"{cid}_fit.wav")
            subprocess.run(
                [FF, "-y", "-i", mp3_path, "-filter:a", f"atempo={tempo:.3f}", "-ar", str(SR), "-ac", "1", sped_path],
                stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, check=True
            )
            final_path = sped_path
            dur = get_dur_sec(final_path)
        print(f"  {cid:12s} | start={start:5.1f}s | dur={dur:4.2f}s | end={start+dur:5.2f}s (max {max_end:5.1f}s)")
        clips.append((cid, start, dur, final_path))
    return clips

def build_ambient_bed(total_samples):
    """Synthesize a clean, warm, copyright-free ambient chord pad (C - Am - F - G) in Python."""
    t = np.arange(total_samples, dtype=np.float32) / SR
    chords = [
        [261.63, 329.63, 392.00, 493.88],  # Cmaj7
        [220.00, 261.63, 329.63, 392.00],  # Am7
        [174.61, 220.00, 261.63, 329.63],  # Fmaj7
        [196.00, 246.94, 293.66, 392.00],  # G6
    ]
    chord_len = 4.0  # seconds per chord
    bed = np.zeros(total_samples, dtype=np.float32)
    n_chords = int(np.ceil(TOTAL_DUR / chord_len))
    for i in range(n_chords):
        s0 = int(i * chord_len * SR)
        s1 = min(total_samples, int((i + 1) * chord_len * SR))
        if s0 >= total_samples:
            break
        local_t = t[s0:s1] - i * chord_len
        seg = np.zeros(s1 - s0, dtype=np.float32)
        for f in chords[i % len(chords)]:
            # soft warm sine + subtle 2nd harmonic
            seg += 0.28 * np.sin(2 * np.pi * f * local_t)
            seg += 0.06 * np.sin(2 * np.pi * (f * 2.0) * local_t)
        # gentle attack/release envelope per chord
        env = np.ones(s1 - s0, dtype=np.float32)
        atk = min(int(0.45 * SR), len(env))
        rel = min(int(0.65 * SR), len(env))
        env[:atk] = np.linspace(0, 1, atk)
        env[-rel:] = np.linspace(1, 0, rel)
        bed[s0:s1] = seg * env

    # Subtle gentle pulse for modern product-demo energy
    pulse = 0.85 + 0.15 * np.sin(2 * np.pi * 1.0 * t)
    bed *= pulse
    # Normalize peak to modest level
    bed /= (np.max(np.abs(bed)) + 1e-6)
    # Global fade in (1.2s) & fade out (2.5s)
    fi = int(1.2 * SR)
    fo = int(2.5 * SR)
    bed[:fi] *= np.linspace(0, 1, fi)
    bed[-fo:] *= np.linspace(1, 0, fo)
    return bed

async def main():
    print("Actual input video duration:", get_dur_sec(VIDEO_IN), "s")
    print("Generating neural voiceover clips with", VOICE, "...")
    clips = await generate_all_tts()

    total_samples = int(TOTAL_DUR * SR)
    vo_track = np.zeros(total_samples, dtype=np.float32)
    duck_env = np.ones(total_samples, dtype=np.float32)

    for cid, start, dur, path in clips:
        samples = decode_to_mono_f32(path)
        i0 = int(start * SR)
        i1 = min(total_samples, i0 + len(samples))
        if i0 < total_samples:
            seg = samples[:i1 - i0]
            # Normalize each clip peak gently for consistent loudness
            pk = np.max(np.abs(seg)) + 1e-6
            seg = seg * (0.85 / pk)
            vo_track[i0:i1] += seg
            # Duck background music softly while narrator speaks
            d0 = max(0, i0 - int(0.15 * SR))
            d1 = min(total_samples, i1 + int(0.25 * SR))
            duck_env[d0:d1] = 0.35

    # Smooth duck envelope slightly
    win = int(0.12 * SR)
    kernel = np.ones(win, dtype=np.float32) / win
    duck_env = np.convolve(duck_env, kernel, mode="same")

    print("Synthesizing warm copyright-free ambient music bed...")
    bed = build_ambient_bed(total_samples)
    # Keep music gentle (-21 dB base, ducked further under speech!)
    mix = vo_track + bed * 0.11 * duck_env
    peak = np.max(np.abs(mix)) + 1e-6
    if peak > 0.96:
        mix = mix * (0.95 / peak)

    mix_wav = os.path.join(AUDIO_DIR, "mix_raw.wav")
    pcm = np.clip(mix * 32767.0, -32768, 32767).astype(np.int16)
    with wave.open(mix_wav, "wb") as wf:
        wf.setnchannels(1)
        wf.setsampwidth(2)
        wf.setframerate(SR)
        wf.writeframes(pcm.tobytes())

    # Master to broadcast -14 LUFS stereo AAC and mux cleanly without re-encoding video
    print("Mastering audio (-14 LUFS) & muxing into Swiggy_Campus_Kitchen_Demo.mp4 ...")
    cmd = [
        FF, "-y",
        "-i", VIDEO_IN,
        "-i", mix_wav,
        "-map", "0:v:0",
        "-map", "1:a:0",
        "-c:v", "copy",
        "-af", "loudnorm=I=-14:TP=-1.5:LRA=11,pan=stereo|c0=c0|c1=c0",
        "-c:a", "aac",
        "-b:a", "192k",
        "-ar", "48000",
        "-shortest",
        "-movflags", "+faststart",
        VIDEO_TMP
    ]
    subprocess.run(cmd, check=True)
    shutil.move(VIDEO_TMP, VIDEO_IN)
    shutil.rmtree(AUDIO_DIR, ignore_errors=True)
    print("DONE! Updated:", VIDEO_IN, "Size:", os.path.getsize(VIDEO_IN), "bytes")

asyncio.run(main())
