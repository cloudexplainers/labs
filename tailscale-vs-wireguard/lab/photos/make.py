"""Draws the album page (index.html): nine little pictures, all ours, so nothing on camera belongs to anybody else."""
from pathlib import Path
I = "#1d2433"
def p(bg, art, name): return f'<figure><svg viewBox="0 0 320 220"><rect width="320" height="220" fill="{bg}"/>{art}</svg><figcaption>{name}</figcaption></figure>'
S = f'stroke="{I}" stroke-width="5" stroke-linejoin="round" stroke-linecap="round"'
def cat(c, x=160, y=130, s=1): return f'<g transform="translate({x} {y}) scale({s})"><path d="M-58 70C-70 10-52-22-46-64L-22-42Q0-50 22-42L46-64C52-22 70 10 58 70Z" fill="{c}" {S}/><circle cx="-20" cy="-10" r="7" fill="{I}"/><circle cx="20" cy="-10" r="7" fill="{I}"/><path d="M-8 6Q0 14 8 6M0 2v6M-34 6l-30-6M-34 14l-30 4M34 6l30-6M34 14l30 4" fill="none" {S}/></g>'
hill = lambda c, d: f'<path d="{d}" fill="{c}" {S}/>'
A = [
 p("#ffd9a0", '<circle cx="230" cy="80" r="38" fill="#ff8a5c"/>' + hill("#4aa3a2", "M-10 150Q80 120 170 150T340 145V230H-10Z") + hill("#ffe9c7", "M-10 186Q120 160 340 190V230H-10Z") + f'<path d="M70 176V96M70 96Q30 100 24 128Q70 108 116 128Q110 100 70 96Z" fill="#ff5f6d" {S}/>', "Beach, last summer"),
 p("#bfe3ff", cat("#ffb35c"), "Biscuit"),
 p("#ffc9d9", f'<rect x="86" y="104" width="148" height="78" rx="10" fill="#fff3dc" {S}/><path d="M86 132q18 20 37 0t37 0 37 0 37 0" fill="#ff7fa2" {S}/><path d="M124 104V72M160 104V64M196 104V72" {S}/><circle cx="124" cy="60" r="8" fill="#ffd166"/><circle cx="160" cy="52" r="8" fill="#ffd166"/><circle cx="196" cy="60" r="8" fill="#ffd166"/>', "Birthday"),
 p("#d5ecd0", hill("#7fb77e", "M-10 160L70 60L140 150L210 40L330 170V230H-10Z") + '<path d="M196 62L210 40L226 60L212 70Z" fill="#fff"/>' + hill("#4f8a5b", "M-10 186Q100 160 340 188V230H-10Z"), "The long hike"),
 p("#fff0b8", f'<rect x="60" y="86" width="200" height="86" rx="26" fill="#ff7a59" {S}/><path d="M100 86L122 50H200L226 86Z" fill="#c9ecff" {S}/><circle cx="108" cy="174" r="22" fill="{I}"/><circle cx="214" cy="174" r="22" fill="{I}"/><circle cx="108" cy="174" r="8" fill="#fff"/><circle cx="214" cy="174" r="8" fill="#fff"/>', "Road trip"),
 p("#d9d2ff", cat("#8b93a7", 110, 138, .8) + cat("#ffb35c", 214, 132, .9), "Biscuit and Mo"),
 p("#c8f0ea", f'<path d="M160 190V120" {S}/><circle cx="160" cy="84" r="18" fill="#ffd166" {S}/>' + "".join(f'<ellipse cx="160" cy="44" rx="17" ry="24" fill="#ff8fb1" {S} transform="rotate({a} 160 84)"/>' for a in range(0, 360, 60)) + f'<path d="M160 160Q196 130 214 156Q190 180 160 172Z" fill="#6bbf7a" {S}/>', "From the garden"),
 p("#27305a", '<circle cx="240" cy="54" r="24" fill="#fff3c4"/>' + "".join(f'<circle cx="{(i*83)%310+6}" cy="{(i*47)%110+8}" r="3" fill="#fff"/>' for i in range(16)) + f'<path d="M92 184L160 78L228 184Z" fill="#ff9e4f" {S}/><path d="M160 78V184L186 184Z" fill="{I}"/>', "First camping night"),
 p("#ffe0ce", f'<path d="M84 96H214V150Q214 184 180 184H118Q84 184 84 150Z" fill="#fff" {S}/><path d="M214 108Q252 106 248 136T212 156" fill="none" {S}/><path d="M118 72q-12-16 0-32M150 72q-12-16 0-32M182 72q-12-16 0-32" fill="none" {S}/>', "Sunday"),
]
Path(__file__).with_name("index.html").write_text(f"""<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width"><link rel="icon" href="data:,"><title>Our photos</title>
<style>*{{box-sizing:border-box}}body{{margin:0;font-family:Inter,"DejaVu Sans",sans-serif;background:#fffaf1;color:{I}}}header{{display:flex;align-items:center;gap:18px;padding:22px 40px 14px}}h1{{font-size:40px;margin:0;letter-spacing:-.02em}}header span{{margin-left:auto;font-size:21px;font-weight:600;background:#dff4e4;border:3px solid {I};border-radius:99px;padding:8px 20px}}
main{{display:grid;grid-template-columns:repeat(3,1fr);gap:22px;padding:10px 40px 40px}}figure{{margin:0;background:#fff;border:4px solid {I};border-radius:18px;overflow:hidden}}svg{{display:block;width:100%}}figcaption{{font-weight:700;font-size:22px;padding:10px 16px 12px}}@media(max-width:700px){{main{{grid-template-columns:1fr 1fr;padding:8px 16px;gap:14px}}header{{padding:16px;flex-wrap:wrap}}h1{{font-size:30px}}header span{{margin:0;font-size:17px}}figcaption{{font-size:16px}}}}</style>
<header><h1>Our photos</h1><span>on the server at home</span></header><main>{''.join(A)}</main></html>""")
