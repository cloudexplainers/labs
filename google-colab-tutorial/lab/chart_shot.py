#!/usr/bin/env python3
"""The chart Colab drew in the lab (lab/chart.png, saved by `colab exec --output-image`), captured as a browser
shot so the video shows the real picture. The address bar shows the file's name in Colab, not our Mac's path.
Run from remotion_shorts/: python3 videos/google-colab-tutorial/lab/chart_shot.py"""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[2]))
from browser_shots import Shots  # noqa: E402

page = HERE / "chart_page.html"
page.write_text('<html><body style="margin:0;background:#fff;display:flex;justify-content:center;align-items:center;'
                'height:100vh"><img id="chart" src="chart.png" style="max-height:92vh"></body></html>')
with Shots(HERE.parent) as s:
    s.page.goto(page.as_uri())
    s.page.wait_for_timeout(500)
    s.shot("chart", boxes={"chart": "#chart"}, url="/content/top_seeds.png (Colab)")
print("chart shot done")
