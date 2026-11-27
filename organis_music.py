import re
import shutil
from pathlib import Path
from mutagen import File

SRC = Path(r"C:\ios-music\raw")
DST = Path(r"C:\ios-music\organized")

def clean(s):
    s = re.sub(r'[<>:"/\\|?*]', "_", str(s)).strip().rstrip(".")
    return s or "Unknown"

def unique(path):
    if not path.exists():
        return path
    n = 2
    while True:
        p = path.with_name(f"{path.stem} ({n}){path.suffix}")
        if not p.exists():
            return p
        n += 1

ok = unsorted = 0
for f in SRC.rglob("*"):
    if not f.is_file():
        continue
    try:
        audio = File(f, easy=True)
    except Exception:
        audio = None

    if audio is None or not audio.tags:
        out = DST / "_unsorted" / f.name
        unsorted += 1
    else:
        t = audio.tags
        def get(key, default):
            v = t.get(key)
            return clean(v[0]) if v else default
        artist = get("artist", "Unknown Artist")
        album = get("album", "Unknown Album")
        title = get("title", f.stem)
        out = DST / artist / album / f"{title}{f.suffix.lower()}"
        ok += 1

    out.parent.mkdir(parents=True, exist_ok=True)
    shutil.copy2(f, unique(out))

print(f"Organised: {ok}, without tags (in _unsorted): {unsorted}")
