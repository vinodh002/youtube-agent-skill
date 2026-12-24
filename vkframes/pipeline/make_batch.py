"""Package rendered videos into a dated batch folder and rebuild the HTML page.

Usage:
  python make_batch.py <batch-name> <first-date YYYY-MM-DD> [--series ID --topic "Name"] <spec> [<spec> ...]

With --series, the set is recorded as the next episode of that series in
../series.json, and the topic is removed from that series' next_topics.

Each <spec> is a video JSON name in ../videos (e.g. long3 short8). They are
scheduled one per day starting at <first-date>, in the order given, at 8 PM IST.
Writes ../to-upload/<batch-name>/batch.json, copies the mp4/thumbnail there,
then rebuilds ../VK-FRAMES.html.
"""
import datetime as dt
import json
import shutil
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def main():
    args = sys.argv[1:]
    series_id = topic = None
    if "--series" in args:
        k = args.index("--series"); series_id = args[k + 1]; del args[k:k + 2]
    time = "8:00 PM IST"
    if "--time" in args:
        k = args.index("--time"); time = args[k + 1]; del args[k:k + 2]
    if "--topic" in args:
        k = args.index("--topic"); topic = args[k + 1]; del args[k:k + 2]
    name, first, specs = args[0], args[1], args[2:]
    day0 = dt.date.fromisoformat(first)
    out = ROOT / "to-upload" / name
    out.mkdir(parents=True, exist_ok=True)
    items = []
    n_day = 0
    plain_specs = []
    for i, raw in enumerate(specs):
        # "long4@2027-01-03@7:00 PM IST" pins a date (and time) and does not use up a day slot
        spec, *pin = raw.split("@")
        plain_specs.append(spec)
        j = json.loads((ROOT / "videos" / f"{spec}.json").read_text(encoding="utf-8"))
        vid = j["id"]
        u = j["upload"]
        if pin:
            day = dt.date.fromisoformat(pin[0])
        else:
            day = day0 + dt.timedelta(days=n_day)
            n_day += 1
        item_time = pin[1] if len(pin) > 1 else time
        prefix = f"{i + 1}_{day.strftime('%d%b')}"
        src = ROOT / "output" / vid
        video_file = f"{prefix}_{vid}.mp4"
        shutil.copy(src / f"{vid}.mp4", out / video_file)
        desc = u["description"]
        if "{chapters}" in desc:
            desc = desc.replace("{chapters}", (src / "chapters.txt").read_text(encoding="utf-8").strip())
        thumb = None
        if (src / "thumbnail.png").exists():
            thumb = f"{prefix}_thumbnail.png"
            shutil.copy(src / "thumbnail.png", out / thumb)
        items.append({
            "day": i + 1,
            "date": day.isoformat(),
            "time": item_time,
            "kind": "Video" if j["format"] == "long" else "Short",
            "title": u["title"],
            "description": desc,
            "tags": ", ".join(u["tags"]),
            "pin_comment": u.get("first_comment", ""),
            "video": video_file,
            "thumbnail": thumb,
        })
    items.sort(key=lambda x: (x["date"], x["time"]))
    batch = {"name": name, "created": dt.date.today().isoformat(), "items": items,
             "series": series_id, "topic": topic}
    if series_id:
        reg_path = ROOT / "series.json"
        reg = json.loads(reg_path.read_text(encoding="utf-8"))
        ser = next(x for x in reg["series"] if x["id"] == series_id)
        if not any(e.get("batch") == name for e in ser["episodes"]):
            last = max(dt.date.fromisoformat(x["date"]) for x in items)
            ser["episodes"].append({
                "n": len(ser["episodes"]) + 1, "topic": topic or name,
                "dates": f"{day0.strftime('%d %b %Y')} – {last.strftime('%d %b %Y')}",
                "how": "You upload (page)", "videos": plain_specs, "batch": name})
            ser["status"] = "running"
            if topic in ser.get("next_topics", []):
                ser["next_topics"].remove(topic)
            reg_path.write_text(json.dumps(reg, ensure_ascii=False, indent=2), encoding="utf-8")
        batch["episode"] = next(e["n"] for e in ser["episodes"] if e.get("batch") == name)
        batch["series_name"] = ser["name"]
    (out / "batch.json").write_text(json.dumps(batch, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"batch {name}: {len(items)} items, {items[0]['date']} to {items[-1]['date']}")
    import build_page
    build_page.main()


if __name__ == "__main__":
    main()
