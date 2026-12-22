import asyncio, os, re, shutil, subprocess, wave
import numpy as np
import edge_tts
import imageio_ffmpeg

ROOT = r"d:\Swiggy"
VIDEO_IN = os.path.join(ROOT, "Swiggy_Campus_Kitchen_Demo.mp4")
VIDEO_TMP = os.path.join(ROOT, "_demo_with_audio_tmp.mp4")
AUDIO_DIR = os.path.join(ROOT, "_audio_build")

# Warm, calm, natural male voice (smooth, unhurried, zero sharpness)
VOICE = "en-IN-PrabhatNeural"
RATE = "-4%"
PITCH = "-2Hz"

TOTAL_DUR = 81.77
SR = 44100

if os.path.exists(AUDIO_DIR):
    shutil.rmtree(AUDIO_DIR)
os.makedirs(AUDIO_DIR, exist_ok=True)

FF = imageio_ffmpeg.get_ffmpeg_exe()

# Minimal, unhurried lines synced to sheet.jpg — generous breathing room, zero speedup!
CUES = [
    ("01_intro",     0.3,  4.5, "Swiggy Campus Kitchen for IIT Gandhinagar."),
    ("02_pincode",   5.2, 10.6, "One pincode, one campus store."),
    ("03_browse",   11.6, 18.2, "Keep the mess meal. Just add a hot side."),
    ("04_cart",     19.0, 22.8, "Free drop. No group chat."),
    ("05_checkout", 24.0, 31.1, "Pick your desk, apply CAMPUS 10, and pay."),
    ("06_ticket",   32.4, 38.6, "Reserved instantly with a unique QR pass."),
    ("07_kitchen",  40.2, 47.6, "The kitchen sees exact counts and confirms."),
    ("08_prep",     49.0, 54.9, "Marked preparing, then ready for pickup."),
    ("09_scan",     56.2, 63.4, "Scan once to collect. Duplicates are blocked."),
    ("10_admin",    65.2, 71.0, "Admins control everything from one console."),
    ("11_matrix",   71.6, 75.5, "Stores, pincodes, and pricing."),
    ("12_outro",    76.2, 81.4, "Keep the mess. Upgrade the meal."),
]

def get_dur_sec(path):
    res = subprocess.run([FF, "-i", path], capture_output=True, text=True)
    m = re.search(r"Duration:\s*(\d+):(\d+):(\d+\.\d+)", res.stderr)
    if not m:
        return 0.0
    return int(m.group(1))*3600 + int(m.group(2))*60 + float(m.group(3))

def decode_to_mono_f32(path, af=None):
    cmd = [FF, "-i", path]
    if af:
        cmd += ["-af", af]
    cmd += ["-f", "f32le", "-acodec", "pcm_f32le", "-ac", "1", "-ar", str(SR), "-"]
    raw = subprocess.run(cmd, capture_output=True, check=True).stdout
    return np.frombuffer(raw, dtype=np.float32).copy()

async def generate_all_tts():
    clips = []
    for cid, start, max_end, text in CUES:
        mp3_path = os.path.join(AUDIO_DIR, f"{cid}.mp3")
        last_err = None
        for attempt in range(3):
            try:
                comm = edge_tts.Communicate(text, VOICE, rate=RATE, pitch=PITCH)
                await comm.save(mp3_path)
                if os.path.exists(mp3_path) and os.path.getsize(mp3_path) > 500:
                    last_err = None
                    break
            except Exception as e:
                last_err = e
                await asyncio.sleep(1.2 * (attempt + 1))
        if last_err is not None:
            raise last_err
        dur = get_dur_sec(mp3_path)
        fits = (start + dur) <= (max_end + 0.25)
        print(f"  {cid:12s} | start={start:5.1f}s | dur={dur:4.2f}s | end={start+dur:5.2f}s (max {max_end:5.1f}s) | {'OK' if fits else 'TIGHT!'}")
        clips.append((cid, start, dur, mp3_path))
        await asyncio.sleep(0.25)
    return clips

def build_warm_ambient_bed(total_samples):
    """Very gentle, soft, low-frequency warm pad (zero sharpness)."""
    t = np.arange(total_samples, dtype=np.float32) / SR
    chords = [
        [130.81, 196.00, 246.94, 329.63],  # Cmaj7 (warm lower octave)
        [110.00, 164.81, 196.00, 261.63],  # Am7
        [174.61, 220.00, 261.63, 329.63],  # Fmaj7
        [146.83, 196.00, 246.94, 293.66],  # G6
    ]
    chord_len = 5.0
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
            seg += 0.30 * np.sin(2 * np.pi * f * local_t)
        env = np.ones(s1 - s0, dtype=np.float32)
        atk = min(int(0.9 * SR), len(env))
        rel = min(int(1.0 * SR), len(env))
        env[:atk] = np.linspace(0, 1, atk)
        env[-rel:] = np.linspace(1, 0, rel)
        bed[s0:s1] = seg * env

    bed /= (np.max(np.abs(bed)) + 1e-6)
    fi = int(1.5 * SR)
    fo = int(3.0 * SR)
    bed[:fi] *= np.linspace(0, 1, fi)
    bed[-fo:] *= np.linspace(1, 0, fo)
    return bed

async def main():
    print(f"Generating calm, warm voiceover ({VOICE}, rate={RATE}, pitch={PITCH}) ...")
    clips = await generate_all_tts()

    total_samples = int(TOTAL_DUR * SR)
    vo_track = np.zeros(total_samples, dtype=np.float32)
    duck_env = np.ones(total_samples, dtype=np.float32)

    for cid, start, dur, path in clips:
        # Gentle warmth EQ: soften highs above 6.5 kHz, tame harshness around 3.2 kHz
        samples = decode_to_mono_f32(path, af="highpass=f=80,equalizer=f=3200:t=q:w=2:g=-3,lowpass=f=6800")
        i0 = int(start * SR)
        i1 = min(total_samples, i0 + len(samples))
        if i0 < total_samples:
            seg = samples[:i1 - i0]
            pk = np.max(np.abs(seg)) + 1e-6
            seg = seg * (0.82 / pk)
            # Soft 25ms fade-in/out on each line so zero clicks
            f_n = min(int(0.025 * SR), len(seg) // 4)
            if f_n > 0:
                seg[:f_n] *= np.linspace(0, 1, f_n)
                seg[-f_n:] *= np.linspace(1, 0, f_n)
            vo_track[i0:i1] += seg
            d0 = max(0, i0 - int(0.35 * SR))
            d1 = min(total_samples, i1 + int(0.45 * SR))
            duck_env[d0:d1] = 0.42

    win = int(0.25 * SR)
    duck_env = np.convolve(duck_env, np.ones(win, dtype=np.float32) / win, mode="same")

    print("Synthesizing soft, warm ambient background pad...")
    bed = build_warm_ambient_bed(total_samples)
    mix = vo_track + bed * 0.09 * duck_env
    peak = np.max(np.abs(mix)) + 1e-6
    if peak > 0.95:
        mix = mix * (0.94 / peak)

    mix_wav = os.path.join(AUDIO_DIR, "mix_raw.wav")
    pcm = np.clip(mix * 32767.0, -32768, 32767).astype(np.int16)
    with wave.open(mix_wav, "wb") as wf:
        wf.setnchannels(1)
        wf.setsampwidth(2)
        wf.setframerate(SR)
        wf.writeframes(pcm.tobytes())

    print("Mastering & muxing into Swiggy_Campus_Kitchen_Demo.mp4 ...")
    cmd = [
        FF, "-y",
        "-i", VIDEO_IN,
        "-i", mix_wav,
        "-map", "0:v:0",
        "-map", "1:a:0",
        "-c:v", "copy",
        "-af", "loudnorm=I=-16:TP=-1.5:LRA=11,pan=stereo|c0=c0|c1=c0",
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
