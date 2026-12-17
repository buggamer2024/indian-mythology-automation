import os, subprocess

dl = r'C:\Users\Divy\.gemini\antigravity\brain\1311099d-14f8-4f82-ae46-a9e89304020b\browser_sandbox\downloads'
aud_dir = r'C:\Users\Divy\.gemini\antigravity\scratch\ep01-endless-cosmic-ocean\audio'
out_dir = r'C:\Users\Divy\Downloads\Antigravity CLI\indian-mythology-series\ep01-endless-cosmic-ocean'
seg_dir = os.path.join(out_dir, 'segments')
os.makedirs(seg_dir, exist_ok=True)

imgs = [
    'Cosmic_ocean_with_dark_waves_c77d7f1c.png',
    'Serpent_throne_on_cosmic_waves_cdc82cde.png',
    'Lord_Vishnu_resting_on_Shesha_c5adeacf.png',
    'Light_rising_from_navel_blooming__63b0eb4b.png',
    'Brahma_seated_in_golden_lotus_c80759e5.png',
    'Lord_Brahma_opening_eyes_7fb812ef.png',
    'Sound_waves_rippling_across_cosm__5efacfbc.png',
    'Golden_cosmic_egg_floating_7a1fbe65.png',
    'Cosmic_egg_shattering_in_light_ff9b312d.png',
    'Celestial_heavens_over_cosmic_wa__e0781a67.png',
    'Cosmic_shell_shaping_into_Earth_70d98194.png',
    'Sun_igniting_over_clouds_be6b5b4c.png',
    'Celestial_wheel_of_time_turning_c6ad82a2.png',
    'Newly_created_universe_in_harmony_b054b8ea.png',
    'Brahma_meditating_in_golden_lotus_01d0882d.png',
]

concat_lines = []
for i in range(1, 21):
    img = os.path.join(dl, imgs[(i - 1) % len(imgs)])
    aud = os.path.join(aud_dir, f'scene_{i:02d}.mp3')
    dur_out = subprocess.check_output([
        'ffprobe', '-v', 'error', '-show_entries', 'format=duration',
        '-of', 'default=noprint_wrappers=1:nokey=1', aud
    ], text=True).strip()
    dur = float(dur_out) + 0.2
    seg = os.path.join(seg_dir, f'seg_{i:02d}.mp4')
    frames = int(dur * 30)
    vf = f"crop=iw*0.94:ih*0.94:0:0,scale=1188:2112,zoompan=z='min(zoom+0.0005,1.08)':d={frames}:x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':s=1080x1920:fps=30,format=yuv420p"
    af = f"afade=t=in:st=0:d=0.03,afade=t=out:st={max(0.05, dur-0.03):.2f}:d=0.03"
    subprocess.run([
        'ffmpeg', '-y', '-loop', '1', '-i', img, '-i', aud,
        '-vf', vf, '-af', af,
        '-c:v', 'libx264', '-preset', 'fast', '-crf', '20',
        '-c:a', 'aac', '-b:a', '192k', '-t', f'{dur:.2f}', seg
    ], check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    concat_lines.append(f"file '{seg}'")

concat_txt = os.path.join(out_dir, 'concat.txt')
with open(concat_txt, 'w', encoding='utf-8') as f:
    f.write('\n'.join(concat_lines))

final_mp4 = os.path.join(out_dir, 'final.mp4')
subprocess.run(['ffmpeg', '-y', '-f', 'concat', '-safe', '0', '-i', concat_txt, '-c', 'copy', final_mp4], check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)

for fn in imgs:
    p = os.path.join(dl, fn)
    if os.path.exists(p):
        os.remove(p)

print('EP01_RENDER_COMPLETE:', final_mp4)
