import os, glob, subprocess, sys, asyncio

DEFAULT_LINES = [
    "Before the first sunrise, before the first breath of wind, there was only water.",
    "An endless, silent, pitch-black cosmic ocean stretching infinitely in every direction.",
    "Floating upon those dark waters lay Ananta Shesha, the thousand-headed serpent.",
    "Resting peacefully upon Shesha's coils was Lord Vishnu, the Preserver.",
    "From Vishnu's navel, a radiant golden lotus bloomed against the dark ocean.",
    "Seated within that golden lotus was Brahma, the four-faced Creator.",
    "With a single thought, the golden cosmic egg shattered into blinding light.",
    "And at that exact moment, time itself awakened. Creation had begun."
]

async def gen_tts(aud_dir):
    import edge_tts
    os.makedirs(aud_dir, exist_ok=True)
    for i, text in enumerate(DEFAULT_LINES, start=1):
        out = os.path.join(aud_dir, f"scene_{i:02d}.mp3")
        comm = edge_tts.Communicate(text, "en-US-BrianNeural")
        await comm.save(out)

def gen_fallback_images(img_dir, count):
    os.makedirs(img_dir, exist_ok=True)
    for i in range(1, count + 1):
        out = os.path.join(img_dir, f"scene_{i:02d}.png")
        subprocess.run([
            "ffmpeg", "-y", "-f", "lavfi", "-i", "color=c=#0d1026:s=1080x1920:d=1",
            "-frames:v", "1", out
        ], check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)

def render_episode(ep_dir, delete_images=False):
    img_dir = os.path.join(ep_dir, "images")
    aud_dir = os.path.join(ep_dir, "audio")
    seg_dir = os.path.join(ep_dir, "segments")
    os.makedirs(seg_dir, exist_ok=True)

    audios = sorted(glob.glob(os.path.join(aud_dir, "*.mp3")))
    if not audios:
        asyncio.run(gen_tts(aud_dir))
        audios = sorted(glob.glob(os.path.join(aud_dir, "*.mp3")))

    images = sorted(glob.glob(os.path.join(img_dir, "*.png")) + glob.glob(os.path.join(img_dir, "*.jpg")))
    if not images:
        gen_fallback_images(img_dir, len(audios))
        images = sorted(glob.glob(os.path.join(img_dir, "*.png")))

    concat_lines = []
    for i, aud in enumerate(audios, start=1):
        img = images[(i - 1) % len(images)]
        dur_out = subprocess.check_output([
            "ffprobe", "-v", "error", "-show_entries", "format=duration",
            "-of", "default=noprint_wrappers=1:nokey=1", aud
        ], text=True).strip()
        dur = float(dur_out) + 0.2
        seg = os.path.join(seg_dir, f"seg_{i:02d}.mp4")
        frames = int(dur * 30)
        vf = f"crop=iw*0.94:ih*0.94:0:0,scale=1188:2112,zoompan=z='min(zoom+0.0005,1.08)':d={frames}:x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':s=1080x1920:fps=30,format=yuv420p"
        af = f"afade=t=in:st=0:d=0.03,afade=t=out:st={max(0.05, dur-0.03):.2f}:d=0.03"
        subprocess.run([
            "ffmpeg", "-y", "-loop", "1", "-i", img, "-i", aud,
            "-vf", vf, "-af", af,
            "-c:v", "libx264", "-preset", "fast", "-crf", "20",
            "-c:a", "aac", "-b:a", "192k", "-t", f"{dur:.2f}", seg
        ], check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        concat_lines.append(f"file 'segments/seg_{i:02d}.mp4'")

    concat_txt = os.path.join(ep_dir, "concat.txt")
    with open(concat_txt, "w", encoding="utf-8") as f:
        f.write("\n".join(concat_lines))

    final_mp4 = os.path.join(ep_dir, "final.mp4")
    subprocess.run(["ffmpeg", "-y", "-f", "concat", "-safe", "0", "-i", concat_txt, "-c", "copy", final_mp4], check=True)

    if delete_images:
        for img in images:
            os.remove(img)
    print("RENDER_COMPLETE:", final_mp4)

if __name__ == "__main__":
    ep = sys.argv[1] if len(sys.argv) > 1 else os.path.join(os.path.dirname(__file__), "ep01-endless-cosmic-ocean")
    render_episode(ep)
