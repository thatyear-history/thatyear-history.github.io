#!/usr/bin/env python3
"""Fetch live corpus telemetry from thatyear.net/api/health and render open history README + GitHub Pages HTML."""
from __future__ import annotations

import html
import json
import urllib.request
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
UA = "ThatYear-OpenIndex-Bot/1.0 (+https://thatyear.net)"

FEATURED_YEARS = [
    (1088, "Shen Kuo's Dream Pool Essays ⇄ Founding of University of Bologna", "沈括《梦溪笔谈》⇄ 博洛尼亚大学建校"),
    (1280, "Guo Shoujing's Shoushi Calendar (365.2425 days)", "郭守敬颁行《授时历》"),
    (1092, "Su Song's Astronomical Water-Driven Clocktower", "苏颂建成水运仪象台"),
    (1405, "Zheng He's First Treasure Voyage ⇄ Early Renaissance Florence", "郑和首次下西洋 ⇄ 文艺复兴初兴"),
    (1600, "Battle of Sekigahara & East India Company Charter", "关原之战与东印度公司成立"),
]


def fetch_health() -> dict:
    try:
        req = urllib.request.Request("https://thatyear.net/api/health", headers={"User-Agent": UA})
        with urllib.request.urlopen(req, timeout=15) as resp:
            return json.loads(resp.read().decode("utf-8"))
    except Exception:
        return {}


def main() -> None:
    now = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M UTC")
    health = fetch_health()
    entries = health.get("entries") or 38731
    translated = health.get("cached_translations") or "Live AI"

    md_items = "\n".join(
        f"- **[{y} CE](https://thatyear.net/en/year/{y})** ([中文](https://thatyear.net/year/{y})): {en} / {zh}"
        for y, en, zh in FEATURED_YEARS
    )
    html_items = "".join(
        f'<li><a href="https://thatyear.net/en/year/{y}"><strong>{y} CE</strong></a> '
        f'(<a href="https://thatyear.net/year/{y}">中文</a>) — {html.escape(en)}</li>'
        for y, en, _ in FEATURED_YEARS
    )

    readme = f"""# ThatYear · 通鉴寰宇 — Open Parallel World History Atlas (2070 BCE – 1911 CE)

> Updated `{now}` · **{entries:,}** classical annal entries (646 volumes, 7.26M chars) · Cached translations: `{translated}` · 100% Wikidata QID verified.

## Explore Live Interactive Maps
- 🌍 **[Parallel Chronology (EN)](https://thatyear.net/en/)** · **[中文通鉴主页](https://thatyear.net/)**
- ⚙️ **[196 Global Inventions & Diffusion Routes](https://thatyear.net/tech)** ([EN](https://thatyear.net/en/tech/))
- ⚔️ **[139 Decisive World Battles Map](https://thatyear.net/wars)** ([EN](https://thatyear.net/en/wars/))
- 👤 **[386 Historical Figures & Life Trajectories](https://thatyear.net/people)** ([EN](https://thatyear.net/en/people/))
- 📚 **[AP World History Parallel Timeline](https://thatyear.net/en/topic/ap-world-history)** · **[高考历史中外对照](https://thatyear.net/topic/gaokao-history)**
- 🌱 **[Stripe Climate Member (0.5% Carbon Removal)](https://climate.stripe.com/yluXBR)**

## Highlighted Anchor Years
{md_items}

![ThatYear 1088 Badge](https://thatyear.net/api/badge/year-sync.svg?y=1088)
"""
    (ROOT / "README.md").write_text(readme, encoding="utf-8")

    page = f"""<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8" />
  <meta name="viewport" content="width=device-width,initial-scale=1" />
  <title>ThatYear Open History Atlas — 3,981 Years of Parallel China &amp; World History</title>
  <meta name="description" content="Open index for ThatYear (thatyear.net): 646 classical Chinese annals aligned with global history, 386 figures, 196 inventions, and 139 decisive battles." />
  <style>
    body{{font-family:Georgia,serif;max-width:880px;margin:0 auto;padding:36px 20px;background:#f7f3eb;color:#1e1b18;line-height:1.7}}
    a{{color:#9a3412;text-decoration:none;font-weight:600}} a:hover{{text-decoration:underline}}
    .box{{background:#fffdf8;border:1px solid #e2d8c3;border-radius:10px;padding:20px;margin:18px 0}}
  </style>
</head>
<body>
  <h1>ThatYear · 通鉴寰宇 — Parallel World History Open Index</h1>
  <p>Last synced {html.escape(now)} · <strong>{entries:,}</strong> primary-source entries across 646 public-domain volumes (Wikidata QID verified).</p>
  <div class="box">
    <h2>Interactive Channels</h2>
    <ul>
      <li><a href="https://thatyear.net/en/">Parallel World History Timeline (English)</a> · <a href="https://thatyear.net/">中文主页</a></li>
      <li><a href="https://thatyear.net/tech">World Science &amp; Inventions Atlas (196 items)</a> · <a href="https://thatyear.net/invention/tech_shoushi_calendar">Shoushi Calendar</a> · <a href="https://thatyear.net/invention/tech_susong_clocktower">Su Song Clocktower</a></li>
      <li><a href="https://thatyear.net/wars">World Decisive Battles Map (139 battles)</a></li>
      <li><a href="https://thatyear.net/people">World Historical Figures Map (386 figures)</a></li>
      <li><a href="https://thatyear.net/en/topic/ap-world-history">AP World History Curriculum Guide</a></li>
    </ul>
  </div>
  <div class="box">
    <h2>Featured Anchor Years</h2>
    <ul>{html_items}</ul>
  </div>
</body>
</html>
"""
    (ROOT / "index.html").write_text(page, encoding="utf-8")


if __name__ == "__main__":
    main()
