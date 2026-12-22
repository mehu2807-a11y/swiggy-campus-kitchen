import asyncio, os, shutil, subprocess, wave
import numpy as np
import edge_tts
import imageio_ffmpeg

ROOT = r"d:\Swiggy"
VIDEO_IN = os.path.join(ROOT, "Swiggy_Campus_Kitchen_Demo.mp4")
HERO_IMG = os.path.join(ROOT, "assets", "web-storefront.png")
VIDEO_TMP = os.path.join(ROOT, "_demo_short_tmp.mp4")
WORK = os.path.join(ROOT, "_trim_work")
if os.path.exists(WORK):
    shutil.rmtree(WORK)
os.makedirs(WORK, exist_ok=True)

FF = imageio_ffmpeg.get_ffmpeg_exe()
SR = 48000
CUT_AT = 61.10      # Ends right after duplicate-scan rejection ("Scan once to collect. Duplicates are blocked.")
OUTRO_DUR = 4.60    # Clean Hero storefront outro (zero Admin HUD)
TOTAL_DUR = CUT_AT + OUTRO_DUR

async def make_outro_tts():
    mp3 = os.path.join(WORK, "outro.mp3")
    comm = edge_tts.Communicate("Keep the mess. Upgrade the meal.", "en-IN-PrabhatNeural", rate="-4%", pitch="-2Hz")
    await comm.save(mp3)
    return mp3

def decode_stereo(path, af=None, dur=None):
    cmd = [FF, "-i", path]
    if dur:
        cmd += ["-t", str(dur)]
    if af:
        cmd += ["-af", af]
    cmd += ["-f", "f32le", "-acodec", "pcm_f32le", "-ac", "2", "-ar", str(SR), "-"]
    raw = subprocess.run(cmd, capture_output=True, check=True).stdout
    return np.frombuffer(raw, dtype=np.float32).reshape(-1, 2).copy()

async def main():
    # 1. Extract first 61.10s of existing calm audio seamlessly
    print("Extracting first", CUT_AT, "s of existing calm audio...")
    main_aud = decode_stereo(VIDEO_IN, dur=CUT_AT)

    # 2. Generate calm closing line for the clean Hero card
    print("Generating calm outro voiceover line...")
    outro_mp3 = await make_outro_tts()
    outro_vo = decode_stereo(outro_mp3, af="highpass=f=80,equalizer=f=3200:t=q:w=2:g=-3,lowpass=f=6800")
    pk = np.max(np.abs(outro_vo)) + 1e-6
    outro_vo = outro_vo * (0.68 / pk)

    # 3. Synthesize matching warm tail pad (4.6s) fading out cleanly
    n_outro = int(OUTRO_DUR * SR)
    t = np.arange(n_outro, dtype=np.float32) / SR
    pad = np.zeros(n_outro, dtype=np.float32)
    for f in [130.81, 196.00, 246.94, 329.63]:
        pad += 0.25 * np.sin(2 * np.pi * f * t)
    pad /= (np.max(np.abs(pad)) + 1e-6)
    pad *= np.linspace(1.0, 0.0, n_outro) ** 1.4
    outro_bed = np.stack([pad, pad], axis=1) * 0.055

    # Mix outro voiceover slightly after cut (0.35s breath)
    outro_mix = outro_bed.copy()
    start_i = int(0.35 * SR)
    end_i = min(n_outro, start_i + len(outro_vo))
    outro_mix[start_i:end_i] += outro_vo[:end_i - start_i]

    # Tiny 15ms crossfade at the splice boundary so zero clicks
    xf = int(0.015 * SR)
    main_aud[-xf:] *= np.linspace(1, 0, xf)[:, None]
    outro_mix[:xf] *= np.linspace(0, 1, xf)[:, None]
    full_aud = np.concatenate([main_aud, outro_mix], axis=0)
    full_aud = np.clip(full_aud, -0.96, 0.96)

    mix_wav = os.path.join(WORK, "full_audio.wav")
    pcm = (full_aud * 32767.0).astype(np.int16)
    with wave.open(mix_wav, "wb") as wf:
        wf.setnchannels(2)
        wf.setsampwidth(2)
        wf.setframerate(SR)
        wf.writeframes(pcm.tobytes())

    # 4. Build clean video: first 61.10s + smooth fade to crisp Hero screenshot (4.60s) + gentle ending fade-out
    print("Rendering trimmed 1080p video (~65.7s, NO Admin section)...")
    fc = (
        f"[0:v]trim=0:{CUT_AT},setpts=PTS-STARTPTS,fade=t=out:st={CUT_AT-0.35:.2f}:d=0.35[v0];"
        f"[1:v]scale=1920:1080:force_original_aspect_ratio=increase,crop=1920:1080,"
        f"setsar=1,fps=30,format=yuv420p,"
        f"fade=t=in:st=0:d=0.35,fade=t=out:st={OUTRO_DUR-0.75:.2f}:d=0.75[v1];"
        f"[v0][v1]concat=n=2:v=1:a=0[vout]"
    )
    cmd = [
        FF, "-y",
        "-i", VIDEO_IN,
        "-loop", "1", "-t", str(OUTRO_DUR), "-i", HERO_IMG,
        "-i", mix_wav,
        "-filter_complex", fc,
        "-map", "[vout]",
        "-map", "2:a:0",
        "-c:v", "libx264", "-preset", "medium", "-crf", "20", "-pix_fmt", "yuv420p",
        "-c:a", "aac", "-b:a", "192k", "-ar", "48000",
        "-shortest",
        "-movflags", "+faststart",
        VIDEO_TMP
    ]
    subprocess.run(cmd, check=True)
    shutil.move(VIDEO_TMP, VIDEO_IN)
    shutil.rmtree(WORK, ignore_errors=True)
    print("DONE! Quick video saved:", VIDEO_IN, "Size:", os.path.getsize(VIDEO_IN), "bytes")

asyncio.run(main())
