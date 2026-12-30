"""Write the pages for the desk's old address (Andrew, 30 Dec 2026: the desks run from the main website).

    python3 tools/old_address.py DIR    then copy DIR onto the `main` branch of
                                        Afritech-Advisory/Afritech-Advisory-afritech-tournament-desk

The old address stays up for good, because its links are in posts, emails and PDFs. Every page forwards to the same page
at the new address, in the same language and at the same section, and keeps its title, description and share picture so an
old link still shows its preview. Films, stills and other files stay where they are. The phone app stays a working page,
because people may have it on their home screen.
"""
import pathlib, re, shutil, subprocess, sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
SITE = "https://afritechsports.github.io/tournament-desk/"
WORKSHOP = ("src/", "tools/", "league-tables/", ".github/", ".claude/")
KEEP_META = re.compile(r'<meta[^>]*(?:property="og:|name="(?:twitter:|description|robots))[^>]*>')


def stub(f, h):
    u = SITE + (f[: -len("index.html")] if f.endswith("index.html") else f)
    head = h[: h.index("</head>")]
    t = re.search(r"<title>(.*?)</title>", head, re.S).group(1).strip()
    lang = re.search(r'<html[^>]*lang="([^"]+)"', h).group(1)
    return (f'<!doctype html><html lang="{lang}"><head><meta charset="utf-8"><title>{t}</title>'
            f'<script>location.replace("{u}"+location.search+location.hash)</script>'
            f'<noscript><meta http-equiv="refresh" content="0; url={u}"></noscript>'
            f'<meta name="viewport" content="width=device-width,initial-scale=1"><link rel="canonical" href="{u}">'
            + "".join(KEEP_META.findall(head)) + f'</head><body><p><a href="{u}">{t}</a></p></body></html>\n')


def main(dest):
    dest = pathlib.Path(dest).resolve()
    n = {"pages": 0, "files": 0}
    out = subprocess.run(["git", "ls-files", "-z"], cwd=ROOT, capture_output=True, check=True).stdout.decode()
    for f in filter(None, out.split("\0")):
        if f.startswith(WORKSHOP) or f in ("build.py", "README.md", "CLAUDE.md", "sitemap.xml", "robots.txt") or f.startswith("requirements-"):
            continue
        d = dest / f
        d.parent.mkdir(parents=True, exist_ok=True)
        if f.endswith(".html") and not f.startswith(("google", "app/", "docs/")):
            d.write_text(stub(f, (ROOT / f).read_text(encoding="utf-8")), encoding="utf-8")
            n["pages"] += 1
        else:
            shutil.copyfile(ROOT / f, d)
            n["files"] += 1
    print(n)


if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    main(sys.argv[1])
