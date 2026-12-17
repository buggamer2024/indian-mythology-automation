import os, glob, subprocess, sys

def render_episode(ep_dir, delete_images=True):
    img_dir = os.path.join(ep_dir, "images")
    aud_dir = os.path.join(ep_dir, "audio")
    seg_dir = os.path.join(ep_dir, "segments")
    os.makedirs(seg_dir, exist_ok=True)

    images = sorted(glob.glob(os.path.join(img_dir, "*.png")) + glob.glob(os.path.join(img_dir, "*.jpg")))
    audios = sorted(glob.glob(os.path.join(aud_dir, "*.mp3")))
    if not images or not audios:
        raise RuntimeError(f"Missing images ({len(images)}) or audios ({len(audios)}) in {ep_dir}")

    concat_lines = []
    for i, (img, aud) in enumerate(zip(images, audios), start=1):
        dur_out = subprocess.check_output([
            "ffprobe", "-v", "error", "-show_entries", "format=duration",
            "-of", "default=noprint_wrappers=1:nokey=1", aud
        ], text=True).strip()
        dur = float(dur_out) + 0.2
        seg = os.path.join(seg_dir, f"seg_{i:02d}.mp4")
        frames = int(dur * 30)
        # Crop 5% corner watermark, scale to 9:16 (1080x1920), subtle zoompan + 30ms audio fades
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
