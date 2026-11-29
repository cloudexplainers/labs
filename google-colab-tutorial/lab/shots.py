#!/usr/bin/env python3
"""P195 browser captures: Colab's own public pages, signed out (no account of ours on screen).

- Colab's public "Welcome To Colab" notebook (colab.research.google.com/notebooks/intro.ipynb), its Runtime menu and
  its "Change runtime type" dialog (CPU / T4 GPU / TPU), opened without signing in.
- The Colab FAQ (research.google.com/colaboratory/faq.html): where code runs, and how long a notebook can run.
Run from remotion_shorts/: python3 videos/google-colab-tutorial/lab/shots.py
"""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[2]))
from browser_shots import Shots  # noqa: E402

NB = "https://colab.research.google.com/notebooks/intro.ipynb"
FAQ = "https://research.google.com/colaboratory/faq.html"

with Shots(HERE.parent) as s:
    p = s.page
    p.goto(NB, wait_until="networkidle")
    p.wait_for_timeout(5000)
    s.shot("notebook", boxes={
        "code": "#toolbar-add-code",
        "text": "#toolbar-add-text",
        "runtime": "text=Runtime >> nth=0",
        "files": "[aria-label='Files']",
        "copy": "text=Copy to Drive >> visible=true",
        "share": "text=Share >> visible=true",
        "signin": "text=Sign in >> visible=true",
    })
    p.locator("text=File").first.click()
    p.wait_for_timeout(1500)
    s.shot("file_menu", boxes={"signin": "text=Sign in >> visible=true", "new": "text=New notebook in Drive >> visible=true", "file": "text=File >> nth=0", "open": "text=Open notebook >> visible=true", "copy": "text=Save a copy in Drive >> visible=true", "download": "text=Download >> visible=true"})
    p.keyboard.press("Escape")
    p.wait_for_timeout(800)
    p.locator("text=Runtime").first.click()
    p.wait_for_timeout(1500)
    s.shot("runtime_menu", boxes={"change": "text=Change runtime type >> visible=true", "runtime": "text=Runtime >> nth=0", "restart": "text=Restart session >> visible=true", "runall": "text=Run all >> visible=true", "delete": "text=Disconnect and delete runtime >> visible=true"})
    p.locator("text=Change runtime type").first.click()
    p.wait_for_timeout(2500)
    s.shot("runtime_dialog", boxes={
        "cpu": "text=CPU >> visible=true",
        "t4": "text=T4 GPU >> visible=true",
        "heading": "text=Hardware accelerator >> visible=true",
    })
    p.goto(FAQ, wait_until="networkidle")
    q = p.locator("text=Where is my code executed?").first
    q.scroll_into_view_if_needed()
    p.evaluate("() => window.scrollBy(0, -120)")
    p.wait_for_timeout(600)
    s.shot("faq_vm", boxes={"question": "text=Where is my code executed?",
                            "answer": "text=Code is executed in a virtual machine private to your account"})
    q = p.locator("text=How long can notebooks run in Colab?").first
    q.scroll_into_view_if_needed()
    p.evaluate("() => window.scrollBy(0, -120)")
    p.wait_for_timeout(600)
    s.shot("faq_hours", boxes={"question": "text=How long can notebooks run in Colab?",
                               "answer": "text=Runtimes will time out if you are idle",
                               "hours": "text=/notebooks can run for at most 12 hours/ >> nth=0"})
print("shots done")
