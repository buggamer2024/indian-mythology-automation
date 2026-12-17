import os, glob, subprocess, sys, json, urllib.request, base64

LINES = [
    "Before the first sunrise, before the first breath of wind, and before time itself began to tick, there was only water.",
    "An endless, silent, pitch-black cosmic ocean—called the Karanodaka—stretching infinitely in every direction.",
    "No stars burned above. No earth existed below. There was only stillness.",
    "Yet floating upon those dark, timeless waters lay a colossal, thousand-headed serpent.",
    "His name was Ananta Shesha—the Endless One—whose massive coils formed a living throne upon the waves.",
    "And resting peacefully upon Shesha's coils was Lord Vishnu, the Preserver of all things yet to be born.",
    "In that cosmic night, Vishnu was in Yoga Nidra—a deep, sacred, dreamless sleep between universes.",
    "Ages passed—not in seconds or years, but in silent kalpas.",
    "Then, from Vishnu's navel, a single stem of light began to rise.",
    "At its tip bloomed a radiant, thousand-petaled golden lotus, glowing like a newborn sun against the dark ocean.",
    "And seated within that golden lotus was Brahma, the four-faced Creator.",
    "Brahma opened his eyes and looked out across the endless void, wondering: Who am I, and why am I here?",
    "He heard no answer—only the sacred sound of Om echoing across the waters.",
    "Guided by that vibration, Brahma looked inward, and within the golden cosmic egg—Hiranyagarbha—he saw the blueprint of creation.",
    "With a single thought, the cosmic egg shattered into pure, blinding light.",
    "From the upper half of the shell, Brahma formed the heavens. From the lower half, he shaped the earth.",
    "Between them, he poured the skies, ignited the sun, and scattered galaxies like sparks across the dark.",
    "And at that exact moment, time itself awakened—measuring the first day, the first night, and the turning of the Yugas.",
    "The endless cosmic ocean was no longer empty. Creation had begun.",
    "In the next episode, we witness how Brahma's first thought brings forth the Seven Rishis—and the dawn of life itself.",
]

def generate_tts(aud_dir):
    os.makedirs(aud_dir, exist_ok=True)
    for i, text in enumerate(LINES, start=1):
        out = os.path.join(aud_dir, f"scene_{i:02d}.mp3")
        if not os.path.exists(out):
            subprocess.run(["edge-tts", "--voice", "en-US-BrianNeural", "--text", text, "--write-media", out], check=True)

def generate_placeholder_images(img_dir, count=15):
    os.makedirs(img_dir, exist_ok=True)
    for i in range(1, count + 1):
        out = os.path.join(img_dir, f"scene_{i:02d}.png")
        if not os.path.exists(out):
            subprocess.run([
                "ffmpeg", "-y", "-f", "lavfi", "-i", "color=c=#0b1026:s=1080x1920:d=1",
                "-frames:v", "1", out
            ], check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)

def render_episode(ep_dir, delete_images=True):
    img_dir = os.path.join(ep_dir, "images")
    aud_dir = os.path.join(ep_dir, "audio")
    seg_dir = os.path.join(ep_dir, "segments")
    os.makedirs(seg_dir, exist_ok=True)

    if not glob.glob(os.path.join(aud_dir, "*.mp3")):
        generate_tts(aud_dir)
    if not glob.glob(os.path.join(img_dir, "*.png")) and not glob.glob(os.path.join(img_dir, "*.jpg")):
        generate_placeholder_images(img_dir)

    images = sorted(glob.glob(os.path.join(img_dir, "*.png")) + glob.glob(os.path.join(img_dir, "*.jpg")))
    audios = sorted(glob.glob(os.path.join(aud_dir, "*.mp3")))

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
        concat_lines.append(f"file '{seg}'")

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
