"""Read simple single-track Shotcut timelines."""

import re
import xml.etree.ElementTree as ET
from fractions import Fraction


def frames(value, fps):
    if value.isdigit():
        return int(value)
    m = re.fullmatch(r"(\d+):(\d{2}):(\d{2}[.,]\d+)", value)
    if not m:
        raise ValueError(f"Expected frames or HH:MM:SS.mmm, got {value!r}")
    h, minute, sec = m.groups()
    return round((int(h) * 3600 + int(minute) * 60 + Fraction(sec.replace(",", "."))) * fps)


def extract(path, track=None):
    """Read one linear video playlist. All end points in JSON are exclusive."""
    root = ET.parse(path).getroot()
    p = root.find("profile")
    if p is None:
        raise ValueError("Missing frame rate profile")
    fps = Fraction(int(p.attrib["frame_rate_num"]), int(p.attrib["frame_rate_den"]))
    if fps <= 0:
        raise ValueError("Invalid frame rate")
    sources = {s.attrib["id"]: s for s in root if s.tag in ("producer", "chain")}
    playlists = [
        s
        for s in root.findall("playlist")
        if (
            s.get("id") == track
            if track
            else s.findtext("property[@name='shotcut:video']") == "1"
        )
    ]
    if len(playlists) != 1:
        ids = [s.get("id") for s in root.findall("playlist")]
        raise ValueError(f"Select one video playlist using --track. Available IDs {ids}")
    cursor = 0
    rows = []
    for cut in playlists[0]:
        if cut.tag == "blank":
            cursor += frames(cut.attrib["length"], fps)
            continue
        if cut.tag != "entry":
            continue
        src = sources.get(cut.attrib["producer"])
        if src is None:
            raise ValueError("Nested playlists and transition tractors are unsupported")
        asset = src.findtext("property[@name='resource']")
        if not asset or src.findtext("property[@name='mlt_service']") == "timewarp":
            raise ValueError("Expected an ordinary media resource at normal speed")
        name = re.split(r"[/\\]", asset)[-1]
        label = src.findtext("property[@name='shotcut:caption']") or name
        start = frames(cut.get("in", "0"), fps)
        stop = frames(cut.get("out", src.get("out", "")), fps) + 1
        if stop <= start:
            raise ValueError("Invalid cut duration")
        rows.append(
            dict(
                id=f"s{len(rows) + 1:03d}",
                asset=name,
                caption=label,
                source_in=start,
                source_end=stop,
                timeline_in=cursor,
                timeline_end=cursor + stop - start,
                fps=str(fps),
            )
        )
        cursor += stop - start
    if not rows:
        raise ValueError("No cuts on this track")
    return rows
