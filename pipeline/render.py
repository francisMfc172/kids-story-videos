import json, os, subprocess, sys, numpy as np, soundfile as sf
# usage: render.py workdir out.mp4
wd, out = sys.argv[1], sys.argv[2]
chunks = json.load(open(f"{wd}/chunks.json"))
LEAD, GAP, SCENE_GAP, TAIL, FADE = [float(x) for x in os.environ.get('TIMING', '1.0,0.7,1.2,6.0,0.6').split(',')]
SCENES = os.environ.get('SCENES', os.path.join(os.path.dirname(os.path.abspath(__file__)), 'kit_kids.py')); MUSIC = os.environ.get('MUSIC', os.path.join(os.path.dirname(os.path.abspath(__file__)), 'music.py')); MVOL = os.environ.get('MUSIC_VOL', '0.13')
scenes = [s for s, _ in chunks]
voice, sr = [], None
durs = []
for i in range(len(chunks)):
    a, sr = sf.read(f"{wd}/audio/{i:02d}.wav")
    pre = LEAD if i == 0 else 0
    post = TAIL if i == len(chunks)-1 else (SCENE_GAP if scenes[i+1] != scenes[i] else GAP)
    if scenes[i] == 'title': post = float(os.environ.get('TITLE_GAP', '1.5'))
    voice += [np.zeros(int(pre*sr)), a, np.zeros(int(post*sr))]
    durs.append(pre + len(a)/sr + post)
v = np.concatenate(voice); total = len(v)/sr
sf.write(f"{wd}/voice.wav", v, sr)
subprocess.run(["python3", MUSIC, str(total+0.5), f"{wd}/music.wav"], check=True)
os.makedirs(f"{wd}/clips", exist_ok=True)
VT = os.environ.get('VERTICAL_TITLE')
if VT:  # YouTube Short: landscape scenes without captions -> 1080x1920 frames
    subprocess.run(["python3", SCENES, f"{wd}/chunks.json", f"{wd}/frames_land"], check=True, env=dict(os.environ, NO_CAPTION="1"))
    subprocess.run(["python3", os.path.join(os.path.dirname(os.path.abspath(__file__)), "vertical.py"), f"{wd}/chunks.json", f"{wd}/frames_land", f"{wd}/frames", VT], check=True, env=os.environ)
else:
    subprocess.run(["python3", SCENES, f"{wd}/chunks.json", f"{wd}/frames"], check=True)
lst = open(f"{wd}/clips/list.txt", "w")
for i, d in enumerate(durs):
    fin = i == 0 or scenes[i-1] != scenes[i]
    fout = i == len(chunks)-1 or scenes[i+1] != scenes[i]
    vf = f"format=yuv420p,loop=-1:1,trim=duration={d:.3f}"
    if fin: vf += f",fade=t=in:st=0:d={FADE}"
    if fout: vf += f",fade=t=out:st={d-FADE:.3f}:d={FADE}"
    tmp, dst = f"{wd}/clips/{i:02d}.tmp.mp4", f"{wd}/clips/{i:02d}.mp4"
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-framerate", "30", "-i", f"{wd}/frames/{i:02d}.png", "-vf", vf,
                    "-r", "30", "-c:v", "libx264", "-crf", "20", "-preset", "veryfast", "-pix_fmt", "yuv420p", "-tune", "stillimage", tmp], check=True)
    os.rename(tmp, dst); lst.write(f"file '{i:02d}.mp4'\n")
lst.close()
subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", f"{wd}/clips/list.txt", "-c", "copy", f"{wd}/video_only.mp4"], check=True)
subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", f"{wd}/video_only.mp4", "-i", f"{wd}/voice.wav", "-i", f"{wd}/music.wav",
                "-filter_complex", "[1:a]aresample=44100,volume=1.0[v];[2:a]volume=" + MVOL + "[m];[v][m]amix=inputs=2:duration=first:normalize=0,alimiter=limit=0.95[a]",
                "-map", "0:v", "-map", "[a]", "-c:v", "copy", "-c:a", "aac", "-b:a", "128k", "-shortest", out + ".pre.mp4"], check=True)
subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", out + ".pre.mp4", "-af", "loudnorm=I=-16:TP=-1.5:LRA=11,aresample=44100", "-c:v", "copy", "-c:a", "aac", "-b:a", "128k", out + ".tmp.mp4"], check=True)
os.remove(out + ".pre.mp4"); os.rename(out + ".tmp.mp4", out)
print("total", round(total, 1), "s")
if VT and total > 175: print("WARNING: longer than a YouTube Short allows (180 s). Shorten the story.")
