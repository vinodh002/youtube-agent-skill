"""Join finished Shorts into one 16:9 compilation video.

Usage:
    python make_compilation.py ../videos/longN.json

The spec has "format": "long", "compilation": ["short12", "short13", ...] and an
"upload" block whose description may contain {chapters}. Each vertical Short is
placed in the centre of a blurred, darkened copy of itself at 1920x1080.
Writes ../output/<id>/<id>.mp4 and chapters.txt.
"""
import json, os, subprocess, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def dur(p):
    return float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration",
                                 "-of", "csv=p=0", p], capture_output=True, text=True).stdout)


def main(spec_path):
    spec = json.load(open(spec_path, encoding="utf-8"))
    out_dir = os.path.join(ROOT, "output", spec["id"])
    os.makedirs(out_dir, exist_ok=True)
    parts, chapters, t = [], [], 0.0
    for name in spec["compilation"]:
        s = json.load(open(os.path.join(ROOT, "videos", f"{name}.json"), encoding="utf-8"))
        src = os.path.join(ROOT, "output", s["id"], f"{s['id']}.mp4")
        seg = os.path.join(out_dir, f"_{name}.mp4")
        vf = ("[0:v]split[a][b];[a]scale=1920:1080:force_original_aspect_ratio=increase,crop=1920:1080,"
              "boxblur=30:2,eq=brightness=-0.25[bg];[b]scale=-2:1080[fg];"
              "[bg][fg]overlay=(W-w)/2:0,setsar=1,fps=30,format=yuv420p[v]")
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", src, "-filter_complex", vf, "-map", "[v]",
                        "-map", "0:a", "-c:v", "libx264", "-preset", "medium", "-crf", "21",
                        "-maxrate", "8M", "-bufsize", "16M", "-c:a", "aac", "-b:a", "160k",
                        "-ar", "48000", "-ac", "2", seg], check=True)
        title = s["upload"]["title"]
        title = "".join(ch for ch in title if ord(ch) < 0x2000).strip().strip('"')
        m, sec = divmod(int(t), 60)
        chapters.append(f"{m}:{sec:02d} {title}")
        t += dur(seg)
        parts.append(seg)
    lst = os.path.join(out_dir, "_list.txt")
    with open(lst, "w", encoding="utf-8") as f:
        for p in parts:
            f.write(f"file '{p.replace(os.sep, '/')}'\n")
    final = os.path.join(out_dir, f"{spec['id']}.mp4")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", lst,
                    "-c", "copy", "-movflags", "+faststart", final], check=True)
    for p in parts + [lst]:
        os.remove(p)
    open(os.path.join(out_dir, "chapters.txt"), "w", encoding="utf-8").write("\n".join(chapters) + "\n")
    print(final, f"{t:.1f}s")
    print("\n".join(chapters))


if __name__ == "__main__":
    main(sys.argv[1])
