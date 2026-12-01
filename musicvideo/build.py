"""Render "It Was Only a Dream" from the raw clips and the song.

Usage: python3 musicvideo/build.py <raw_dir> <song.mp3> <work_dir> [beats.json]
Writes <work_dir>/it_was_only_a_dream.mp4 (1920x1080, 30 fps, H.264 + AAC) and
<work_dir>/timeline.json (every shot with its final song time and source range).
beats.json ({"beats": [...]}) is made with librosa; without it cuts are not beat-snapped.
"""
import json
import os
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from edl import CRASH, END, SHOTS, TEXT  # noqa: E402

RAW, SONG, WORK = sys.argv[1], sys.argv[2], sys.argv[3]
BEATS = json.load(open(sys.argv[4]))["beats"] if len(sys.argv) > 4 else None
HERE = os.path.dirname(os.path.abspath(__file__))
FONTS = {"title": os.path.join(HERE, "fonts", "Cormorant.ttf"),
         "small": os.path.join(HERE, "fonts", "CormorantItalic.ttf")}
FPS, W, H = 30, 1920, 1080
BAR = 66  # letterbox height, px (gives a ~2.1:1 picture)
ENC = ["-c:v", "libx264", "-preset", "medium", "-crf", "17", "-pix_fmt", "yuv420p", "-r", str(FPS)]

GRADES = {
    # reality: warm golden, lifted blacks, soft highlights
    "warm": "eq=contrast=1.05:saturation=1.08:gamma=0.98,"
            "colorbalance=rs=0.05:gs=0.01:bs=-0.06:rm=0.06:gm=0.01:bm=-0.05:rh=0.05:gh=0.02:bh=-0.05,"
            "curves=master='0/0.035 0.5/0.51 1/0.96'",
    # the dream before it turns: still warm, a little softer and less saturated
    "dream": "eq=contrast=1.03:saturation=0.9:gamma=1.0,"
             "colorbalance=rs=0.03:bs=-0.02:rm=0.03:bm=-0.02:rh=0.03:bh=-0.02,"
             "curves=master='0/0.05 0.5/0.52 1/0.94'",
    # tension: drifting cooler
    "cool": "eq=contrast=1.06:saturation=0.7:gamma=0.97,"
            "colorbalance=rs=-0.03:bs=0.05:rm=-0.03:bm=0.04:rh=-0.02:bh=0.03,"
            "curves=master='0/0.04 0.5/0.49 1/0.95'",
    # nightmare: cold, desaturated blue
    "cold": "eq=contrast=1.1:saturation=0.38:gamma=0.95:brightness=-0.02,"
            "colorbalance=rs=-0.08:gs=-0.01:bs=0.12:rm=-0.07:bm=0.1:rh=-0.05:bh=0.07,"
            "curves=master='0/0.03 0.5/0.47 1/0.93'",
    # flashback inside the nightmare: faded memory
    "flash": "hue=s=0.25,eq=contrast=0.88:brightness=0.06,gblur=sigma=1.4,"
             "colorbalance=rs=0.04:bs=-0.03:rm=0.04:bm=-0.03",
    "none": "null",
}


def run(*args):
    subprocess.run(["ffmpeg", "-loglevel", "error", "-y", *args], check=True)


def probe(path):
    out = subprocess.check_output(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries",
                                   "stream=width,height:stream_side_data=rotation", "-of", "json", path])
    s = json.loads(out)["streams"][0]
    rot = next((abs(int(d.get("rotation", 0))) for d in s.get("side_data_list", []) if "rotation" in d), 0)
    w, h = s["width"], s["height"]
    return (h, w) if rot in (90, 270) else (w, h)


def snap(t, half):
    if not BEATS or t == 0:
        return t
    period = (BEATS[-1] - BEATS[0]) / (len(BEATS) - 1)
    grid = [BEATS[0] - k * period for k in range(int(BEATS[0] / period), 0, -1)] + BEATS
    if half:
        grid = sorted(grid + [a + period / 2 for a in grid])
    return min(grid, key=lambda g: abs(g - t))


def plan():
    starts = [snap(s[0], s[5].get("h")) for s in SHOTS] + [END]
    frames = [round(t * FPS) for t in starts]
    shots = []
    for i, (t, clip, src, speed, grade, opts) in enumerate(SHOTS):
        n = frames[i + 1] - frames[i]
        shots.append(dict(i=i, start=frames[i] / FPS, frames=n, clip=clip, src=src, speed=speed,
                          grade=grade, opts=opts, src_len=round(n / FPS * speed, 3)))
    return shots


def shot_filter(s, size):
    o, d = s["opts"], s["frames"] / FPS
    f = []
    if o.get("stab"):
        f.append(f"vidstabtransform=input={WORK}/stab/{s['i']:03d}.trf:smoothing=20:zoom=4:optzoom=0,unsharp=5:5:0.6")
    if s["speed"] != 1:
        f.append(f"setpts=PTS/{s['speed']}")
        if o.get("interp"):
            f.append(f"minterpolate=fps={FPS}:mi_mode=mci:mc_mode=aobmc:me_mode=bidir:vsbmc=1")
    f.append(f"fps={FPS}")
    w, h = size
    if h > w:  # portrait clip: crop a 16:9 band
        f.append(f"crop=iw:iw*9/16:0:(ih-iw*9/16)*{o.get('cy', 0.5)}")
    f.append(f"scale={W}:{H}:force_original_aspect_ratio=increase:flags=lanczos,crop={W}:{H}")
    if o.get("push"):
        z = o["push"]
        f.append(f"scale={W * 2}:{H * 2}:flags=bicubic,"
                 f"zoompan=z='1+{z}*on/{s['frames']}':x='iw/2-iw/zoom/2':y='ih/2-ih/zoom/2':d=1:s={W}x{H}:fps={FPS}")
    if o.get("shake"):
        a = 30 * o["shake"]
        f.append(f"crop={W - 4 * a}:{H - 4 * a * 9 // 16}:x='{2 * a}+{a}*sin(t*41)+{a // 2}*sin(t*67)':"
                 f"y='{2 * a * 9 // 16}+{a // 2}*sin(t*53)+{a // 3}*sin(t*29)',scale={W}:{H},"
                 f"gblur=sigma={0.8 * o['shake']}")
    f.append(GRADES[s["grade"]])
    if s["grade"] != "none":
        f.append("vignette=angle=PI/5,noise=alls=3:allf=t")
    if o.get("fin"):
        c, t = o["fin"]
        f.append(f"fade=t=in:st=0:d={t}:color={c}")
    if o.get("fout"):
        c, t = o["fout"]
        f.append(f"fade=t=out:st={d - t:.3f}:d={t}:color={c}")
    f.append("setsar=1,format=yuv420p")
    return ",".join(f)


def render_shot(s):
    out = f"{WORK}/shots/{s['i']:03d}.mp4"
    if os.path.exists(out):
        return out
    d = s["frames"] / FPS
    if s["clip"] in ("BLACK", "WHITE"):
        src = ["-f", "lavfi", "-i", f"color=c={s['clip'].lower()}:s={W}x{H}:r={FPS}:d={d + 1}"]
        size = (W, H)
    else:
        path = os.path.join(RAW, s["clip"])
        size = probe(path)
        span = ["-ss", str(s["src"]), "-t", str(s["src_len"] + 0.6)]
        if s["opts"].get("stab"):
            os.makedirs(f"{WORK}/stab", exist_ok=True)
            run(*span, "-i", path, "-vf",
                f"vidstabdetect=shakiness=6:accuracy=12:result={WORK}/stab/{s['i']:03d}.trf", "-f", "null", "-")
        src = [*span, "-i", path]
    run(*src, "-vf", shot_filter(s, size), "-frames:v", str(s["frames"]), "-an", *ENC, out + ".tmp.mp4")
    os.replace(out + ".tmp.mp4", out)
    return out


def esc(t):
    return t.replace("\\", "\\\\").replace(":", "\\:").replace("'", "’")


def finish(shots, video):
    # letterbox + titles
    vf = [f"drawbox=x=0:y=0:w=iw:h={BAR}:color=black:t=fill",
          f"drawbox=x=0:y=ih-{BAR}:w=iw:h={BAR}:color=black:t=fill"]
    for a, b, text, font, size, y in TEXT:
        spaced = "  ".join(" ".join(word) for word in text.split(" ")) if font == "title" else text
        alpha = f"if(lt(t,{a}+1),(t-{a}),if(gt(t,{b}-1),({b}-t),1))"
        vf.append(f"drawtext=fontfile={FONTS[font]}:text='{esc(spaced)}':fontsize={size}:fontcolor=white:"
                  f"shadowcolor=black@0.7:shadowx=0:shadowy=3:borderw=1:bordercolor=black@0.35:"
                  f"x=(w-text_w)/2:y={y}:alpha='{alpha}':enable='between(t,{a},{b})'")
    # audio: song, then muffled hearing after the crash, plus impact + ringing
    c = CRASH
    full = f"if(lt(t,{c}),1,if(lt(t,{c + 8}),0,min(1,(t-{c + 8})/4)))"
    muff = f"if(lt(t,{c + 2}),0,if(lt(t,{c + 8}),0.6*min(1,(t-{c + 2})/2),0.6*max(0,1-(t-{c + 8})/4)))"
    rise = f"if(between(t,{c - 2},{c}),pow((t-{c - 2})/2,3),0)"
    fc = (
        f"[1:a]asplit=2[s1][s2];"
        f"[s1]volume='{full}':eval=frame[a1];"
        f"[s2]lowpass=f=450,lowpass=f=450,volume='{muff}':eval=frame[a2];"
        f"aevalsrc='0.9*sin(2*PI*48*t)*exp(-3.5*t)+0.45*(random(0)*2-1)*exp(-14*t)':s=44100:d=4,"
        f"adelay={int(c * 1000)}|{int(c * 1000)},aformat=channel_layouts=stereo[boom];"
        f"aevalsrc='0.07*sin(2*PI*3600*t)*min(1,t/0.2)*max(0,1-t/6)':s=44100:d=6,"
        f"adelay={int((c + 0.1) * 1000)}|{int((c + 0.1) * 1000)},aformat=channel_layouts=stereo[ring];"
        f"anoisesrc=d={END}:c=pink:a=0.25,highpass=f=800,volume='{rise}':eval=frame,"
        f"aformat=channel_layouts=stereo[whoosh];"
        f"[a1][a2][boom][ring][whoosh]amix=inputs=5:normalize=0:duration=first,"
        f"afade=t=out:st={END - 3}:d=3,alimiter=limit=0.95[aout]"
    )
    final = f"{WORK}/it_was_only_a_dream.mp4"
    run("-i", video, "-i", SONG, "-filter_complex", fc + ";[0:v]" + ",".join(vf) + "[vout]",
        "-map", "[vout]", "-map", "[aout]", "-t", str(END), *ENC, "-c:a", "aac", "-b:a", "256k",
        "-movflags", "+faststart", final)
    return final


def main():
    os.makedirs(f"{WORK}/shots", exist_ok=True)
    shots = plan()
    json.dump([{k: v for k, v in s.items() if k != "opts"} | {"opts": {k: str(v) for k, v in s["opts"].items()}}
               for s in shots], open(f"{WORK}/timeline.json", "w"), indent=1)
    with ThreadPoolExecutor(4) as ex:
        outs = list(ex.map(render_shot, shots))
    lst = f"{WORK}/shots.txt"
    with open(lst, "w") as fh:
        fh.writelines(f"file '{o}'\n" for o in outs)
    video = f"{WORK}/video.mp4"
    run("-f", "concat", "-safe", "0", "-i", lst, "-c", "copy", video)
    print(finish(shots, video))


if __name__ == "__main__":
    main()
