#!/usr/bin/env python3
"""Publicér planlagte artikler: draft: ja -> nej, når dato og klokkeslæt er nået (Europe/Copenhagen)."""
import datetime, pathlib, re
from zoneinfo import ZoneInfo

tz = ZoneInfo("Europe/Copenhagen")
now = datetime.datetime.now(tz)
changed = []
for p in sorted(pathlib.Path("content/artikler").glob("*.md")):
    s = p.read_text(encoding="utf-8")
    m = re.search(r"^date:\s*(\d{4}-\d{2}-\d{2})(?:[ T](\d{2}):(\d{2}))?", s, re.M)
    if not m:
        continue
    d = datetime.date.fromisoformat(m.group(1))
    if m.group(2):
        due = datetime.datetime.combine(d, datetime.time(int(m.group(2)), int(m.group(3))), tzinfo=tz)
    else:
        due = datetime.datetime.combine(d, datetime.time.min, tzinfo=tz)
    if due <= now and re.search(r"^draft:\s*ja\s*$", s, re.M):
        s = re.sub(r"^draft:\s*ja\s*$", "draft: nej", s, count=1, flags=re.M)
        p.write_text(s, encoding="utf-8")
        changed.append(p.name)
print("\n".join(changed) if changed else "ingen")
