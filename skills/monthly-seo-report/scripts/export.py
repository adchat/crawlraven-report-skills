#!/usr/bin/env python3
"""Turn the built deck into the skill's two downloads: PPTX and PDF.

Usage:
    python scripts/export.py "Monthly SEO report - example.com - Dec 2026.pptx" [out_dir]

Writes into out_dir (default: the deck's folder):
    <name>.pptx                    the editable PowerPoint (copied if out_dir differs)
    <name>.pdf                     rendered with LibreOffice, brand font installed first

Prints one line per file: "OUTPUT <kind> <path>", and WARNING lines for anything
that needs the user's attention. Exits non-zero only if the PPTX itself is missing.
"""
import glob
import os
import re
import shutil
import subprocess
import sys
import tempfile
import urllib.request
import zipfile

WARN = []


def warn(msg):
    WARN.append(msg)
    print("WARNING " + msg)


def deck_fonts(pptx):
    """Fonts the slides and charts actually use (not the theme's long fallback list)."""
    fonts = set()
    with zipfile.ZipFile(pptx) as z:
        for n in z.namelist():
            if n.endswith(".xml") and (n.startswith("ppt/slides/") or n.startswith("ppt/charts/")):
                fonts.update(re.findall(rb'typeface="([^"+][^"]*)"', z.read(n)))
    return {f.decode() for f in fonts}


def have_font(name):
    try:
        out = subprocess.run(["fc-list", "--format", "%{family}\\n"], capture_output=True, text=True, timeout=30).stdout
    except Exception:
        return False
    return any(name.lower() == fam.strip().lower() for line in out.splitlines() for fam in line.split(","))


def install_google_font(name):
    """Best effort: fetch a Google Font from the google/fonts repo so the PDF renders in the brand font."""
    if have_font(name):
        return True
    slug = name.lower().replace(" ", "")
    dest = os.path.expanduser("~/.fonts")
    os.makedirs(dest, exist_ok=True)
    apis = ["https://api.github.com/repos/google/fonts/contents/%s/%s" % (lic, slug) for lic in ("ofl", "apache", "ufl")]
    import json
    files = None
    for api in apis:
        try:
            with urllib.request.urlopen(api, timeout=20) as r:
                files = json.load(r)
            break
        except Exception:
            continue
    if not files:
        return False
    try:
        got = 0
        for f in files:
            if f["name"].lower().endswith(".ttf") and "italic" not in f["name"].lower():
                urllib.request.urlretrieve(f["download_url"], os.path.join(dest, f["name"]))
                got += 1
        if got:
            make_static(dest)
            subprocess.run(["fc-cache", "-f"], capture_output=True, timeout=120)
            return have_font(name)
    except Exception:
        pass
    return False


def make_static(folder):
    """Google Fonts ships variable fonts (e.g. Montserrat[wght].ttf). LibreOffice often renders those
    at their thinnest weight, so cut static Regular and Bold files from them and drop the variable file."""
    try:
        from fontTools.ttLib import TTFont
        from fontTools.varLib import instancer
    except ImportError:
        for cmd in ([sys.executable, "-m", "pip", "install", "-q", "fonttools"],
                    [sys.executable, "-m", "pip", "install", "-q", "--break-system-packages", "fonttools"]):
            if subprocess.run(cmd, capture_output=True, timeout=300).returncode == 0:
                break
        try:
            from fontTools.ttLib import TTFont
            from fontTools.varLib import instancer
        except ImportError:
            return
    for path in glob.glob(os.path.join(folder, "*[[]*[]].ttf")):
        try:
            base = os.path.basename(path).split("[")[0]
            axes = {a.axisTag: a for a in TTFont(path)["fvar"].axes}
            for weight, style in ((400, "Regular"), (700, "Bold")):
                f = TTFont(path)
                loc = {"wght": weight}
                if "wdth" in axes:
                    loc["wdth"] = 100
                for tag, a in axes.items():
                    loc.setdefault(tag, a.defaultValue)
                inst = instancer.instantiateVariableFont(f, loc, updateFontNames=True)
                inst.save(os.path.join(folder, f"{base}-{style}.ttf"))
            os.remove(path)
        except Exception as e:
            warn(f"Couldn't make static fonts from {os.path.basename(path)}: {e}")


def find_soffice():
    for c in ("soffice", "libreoffice"):
        p = shutil.which(c)
        if p:
            return p
    for p in glob.glob("/Applications/LibreOffice.app/Contents/MacOS/soffice") + glob.glob("/opt/libreoffice*/program/soffice"):
        return p
    # Try to install it (works in most Linux sandboxes with network access)
    for cmd in (["apt-get", "install", "-y", "-q", "libreoffice-impress"],
                ["sudo", "apt-get", "install", "-y", "-q", "libreoffice-impress"]):
        try:
            if subprocess.run(cmd, capture_output=True, timeout=600).returncode == 0:
                return shutil.which("soffice")
        except Exception:
            pass
    return None


def make_pdf(pptx, out_dir):
    soffice = find_soffice()
    if not soffice:
        warn("No LibreOffice here, so no PDF was made. Open the .pptx and use File > Export > PDF, or ask me to try again.")
        return None
    for f in deck_fonts(pptx):
        if not have_font(f) and not install_google_font(f):
            warn(f"Font '{f}' isn't installed here, so the PDF uses a stand-in font. The PPTX keeps '{f}'.")
    with tempfile.TemporaryDirectory() as prof:
        cmd = [soffice, f"-env:UserInstallation=file://{prof}", "--headless",
               "--convert-to", "pdf", "--outdir", out_dir, pptx]
        r = subprocess.run(cmd, capture_output=True, text=True, timeout=300)
    pdf = os.path.join(out_dir, os.path.splitext(os.path.basename(pptx))[0] + ".pdf")
    if r.returncode != 0 or not os.path.exists(pdf):
        warn("LibreOffice couldn't make the PDF: " + (r.stderr or r.stdout).strip()[:300])
        return None
    return pdf


def main():
    if len(sys.argv) < 2:
        print(__doc__)
        sys.exit(2)
    pptx = os.path.abspath(sys.argv[1])
    if not os.path.exists(pptx):
        print("ERROR deck not found: " + pptx)
        sys.exit(1)
    out_dir = os.path.abspath(sys.argv[2]) if len(sys.argv) > 2 else os.path.dirname(pptx)
    os.makedirs(out_dir, exist_ok=True)
    final_pptx = os.path.join(out_dir, os.path.basename(pptx))
    if final_pptx != pptx:
        shutil.copyfile(pptx, final_pptx)
    print("OUTPUT pptx " + final_pptx)
    pdf = make_pdf(final_pptx, out_dir)
    if pdf:
        print("OUTPUT pdf " + pdf)


if __name__ == "__main__":
    main()
