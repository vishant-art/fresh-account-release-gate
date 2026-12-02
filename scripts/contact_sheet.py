#!/usr/bin/env python3
"""Build one contact sheet from a folder of journey screenshots, for the owner to review.

Screenshots are shown in file-name order with their file name as the label, so name them
by step: 01-invite.png, 02-signup.png, 03-setup-step-1.png ...

  python3 contact_sheet.py shots/ --title "Release 2.4.0, fresh account, build abc1234"
  python3 contact_sheet.py shots/ --cols 3 --out sheet.html --pdf

Writes contact-sheet.html next to the shots (images are linked, not copied).
--pdf also prints it to contact-sheet.pdf with headless Chrome or Chromium if one is found.
Images whose names contain FAIL (upper case) are outlined in red; a summary line counts them.
Standard library only.
"""
import argparse, html, os, shutil, subprocess, sys
from datetime import datetime

EXT = (".png", ".jpg", ".jpeg", ".webp")
CHROMES = [
    "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome",
    "/Applications/Chromium.app/Contents/MacOS/Chromium",
    "google-chrome", "google-chrome-stable", "chromium", "chromium-browser",
]


def find_chrome():
    for c in CHROMES:
        if os.path.isabs(c) and os.access(c, os.X_OK):
            return c
        w = shutil.which(c)
        if w:
            return w
    return None


def main():
    p = argparse.ArgumentParser(description="Make an HTML (and optional PDF) contact sheet from screenshots.")
    p.add_argument("folder", help="folder of screenshots")
    p.add_argument("--title", default="Release journey, fresh account")
    p.add_argument("--cols", type=int, default=4)
    p.add_argument("--out", help="output HTML path (default: <folder>/contact-sheet.html)")
    p.add_argument("--pdf", action="store_true", help="also print a PDF with headless Chrome")
    a = p.parse_args()

    folder = os.path.abspath(a.folder)
    if not os.path.isdir(folder):
        print(f"Not a folder: {folder}", file=sys.stderr)
        return 2
    shots = sorted(f for f in os.listdir(folder) if f.lower().endswith(EXT))
    if not shots:
        print(f"No images in {folder}", file=sys.stderr)
        return 2

    out = os.path.abspath(a.out or os.path.join(folder, "contact-sheet.html"))
    rel = os.path.relpath(folder, os.path.dirname(out))
    fails = [s for s in shots if "FAIL" in s]  # upper case only, so "payment-failed-page.png" is not a failure
    cells = []
    for s in shots:
        src = html.escape(os.path.join(rel, s).replace(os.sep, "/"))
        bad = " fail" if s in fails else ""
        cells.append(f'<figure class="cell{bad}"><a href="{src}"><img src="{src}" alt="{html.escape(s)}"></a>'
                     f'<figcaption>{html.escape(os.path.splitext(s)[0])}</figcaption></figure>')

    page = f"""<!doctype html><html><head><meta charset="utf-8"><title>{html.escape(a.title)}</title>
<style>
@page {{ size: A4 landscape; margin: 10mm; }}
body {{ font: 13px/1.4 -apple-system, "Segoe UI", Arial, sans-serif; margin: 16px; color: #111; background: #fff; }}
h1 {{ font-size: 18px; margin: 0 0 4px; }}
p.meta {{ color: #555; margin: 0 0 14px; }}
.grid {{ display: grid; grid-template-columns: repeat({a.cols}, 1fr); gap: 12px; }}
.cell {{ margin: 0; border: 1px solid #ddd; padding: 6px; break-inside: avoid; }}
.cell.fail {{ border: 3px solid #c62828; }}
.cell img {{ width: 100%; height: auto; display: block; }}
figcaption {{ font-size: 12px; margin-top: 4px; }}
</style></head><body>
<h1>{html.escape(a.title)}</h1>
<p class="meta">{len(shots)} screens, {len(fails)} marked FAIL. Made {datetime.now():%Y-%m-%d %H:%M}. Click a screen for full size.</p>
<div class="grid">
{chr(10).join(cells)}
</div></body></html>"""
    os.makedirs(os.path.dirname(out), exist_ok=True)
    with open(out, "w") as f:
        f.write(page)
    print(f"{out}  ({len(shots)} screens, {len(fails)} FAIL)")

    if a.pdf:
        chrome = find_chrome()
        if not chrome:
            print("NO_CHROME: install Chrome or Chromium for --pdf", file=sys.stderr)
            return 1
        pdf = os.path.splitext(out)[0] + ".pdf"
        subprocess.run([chrome, "--headless", "--disable-gpu", "--no-pdf-header-footer",
                        f"--print-to-pdf={pdf}", "file://" + out],
                       stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        print(pdf if os.path.exists(pdf) else "PDF failed", file=sys.stderr)
    return 1 if fails else 0


if __name__ == "__main__":
    sys.exit(main())
