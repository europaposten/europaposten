#!/usr/bin/env python3
"""Publicér planlagte artikler: draft: ja -> nej, når datoen er nået (Europe/Copenhagen)."""
import datetime, pathlib, re
from zoneinfo import ZoneInfo

today = datetime.datetime.now(ZoneInfo("Europe/Copenhagen")).date()
changed = []
for p in sorted(pathlib.Path("content/artikler").glob("*.md")):
    s = p.read_text(encoding="utf-8")
    m = re.search(r"^date:\s*(\d{4}-\d{2}-\d{2})", s, re.M)
    if not m:
        continue
    d = datetime.date.fromisoformat(m.group(1))
    if d <= today and re.search(r"^draft:\s*ja\s*$", s, re.M):
        s = re.sub(r"^draft:\s*ja\s*$", "draft: nej", s, count=1, flags=re.M)
        p.write_text(s, encoding="utf-8")
        changed.append(p.name)
print("\n".join(changed) if changed else "ingen")
