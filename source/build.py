"""Build the palaceof80.com static site from the markdown sources and the
game data (data/games.json, exported from the app: tools/export_site_data.gd).

Usage: python3 build.py SRC_DIR OUT_DIR
Set DRAFT = False once the Terms and Privacy Policy are final.
"""
import sys, pathlib, shutil, markdown
sys.path.insert(0, str(pathlib.Path(__file__).parent))
import games

DRAFT = True
SRC, OUT = map(pathlib.Path, sys.argv[1:3])
DOMAIN = "palaceof80.com"

NAV = [("index.html", "Home"), ("games.html", "Games"), ("terms.html", "Terms"),
       ("privacy.html", "Privacy"), ("support.html", "Support")]

DRAFT_NOTE = ('<div class="draft">Draft: this document is still being reviewed '
              'and may change before Palace of 80% launches.</div>')


def page(title, body, current, desc, home=False, path=""):
    nav = "".join(
        f'<a href="{href}"{" class=on" if href == current else ""}>{name}</a>'
        for href, name in NAV)
    cls = "home" if home else "doc"
    if current.startswith("games") or current in GAME_PAGES:
        nav = nav.replace('href="games.html">', 'href="games.html" class=on>') if current != "games.html" else nav
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{title}</title>
<meta name="description" content="{desc}">
<link rel="canonical" href="https://{DOMAIN}/{path}">
<link rel="icon" href="favicon.svg" type="image/svg+xml">
<link rel="stylesheet" href="style.css">
</head>
<body class="{cls}">
<header><a class="brand" href="index.html"><span class="mark">80%</span> Palace of 80%</a>
<nav>{nav}</nav></header>
<main>
{body}
</main>
<footer>&copy; 2026 Game Consolidation LLC &middot; Oakland County, Michigan &middot;
<a href="mailto:owner@palaceof80.com">owner@palaceof80.com</a></footer>
</body>
</html>
"""


def md(name):
    text = (SRC / name).read_text(encoding="utf-8")
    return markdown.markdown(text, extensions=["tables"])


OUT.mkdir(parents=True, exist_ok=True)
docs = [("terms", "Terms of Service", True,
         "Palace of 80% Terms of Service."),
        ("privacy", "Privacy Policy", True,
         "Palace of 80% Privacy Policy."),
        ("support", "Support", False,
         "Get help with Palace of 80%, delete your account, or send a privacy request.")]
GAME_PAGES = ["incremental-manager.html", "dangerous-corridors.html"]
for slug, title, legal, desc in docs:
    body = md(f"{slug}.md")
    if legal and DRAFT:
        body = DRAFT_NOTE + "\n" + body
    (OUT / f"{slug}.html").write_text(
        page(f"{title} | Palace of 80%", body, f"{slug}.html", desc, path=f"{slug}.html"), encoding="utf-8")

invite = (SRC / "invite.html").read_text(encoding="utf-8")
(OUT / "invite.html").write_text(
    page("You're invited | Palace of 80%", invite, "", "A friend invited you to Palace of 80%. Enter their invite code for bonus dust.", path="invite.html"),
    encoding="utf-8")

review = (SRC / "review.html").read_text(encoding="utf-8")
(OUT / "review.html").write_text(
    page("Request a review | Palace of 80%", review, "", "Ask Palace of 80% to review an action on your account, such as a frozen account or removed earnings.", path="review.html"),
    encoding="utf-8")

home = (SRC / "home.html").read_text(encoding="utf-8")
(OUT / "index.html").write_text(
    page("Palace of 80% | Build a palace, share the ad revenue", home, "index.html",
         "Palace of 80%: watch ads, play minigames, build a palace, and share 80% of the app's ad revenue.",
         home=True), encoding="utf-8")

# Game pages (numbers from the game itself).
data = games.load(SRC)
for out, title, body, desc in [
        ("games.html", "Games", games.hub(data), "The games in Palace of 80%: regular games and short games that pay dust."),
        ("incremental-manager.html", "Incremental Manager", games.incremental(data),
         "Incremental Manager guide: every job, what it costs to unlock, managers, branches, Retire and New Dynasty."),
        ("dangerous-corridors.html", "Dangerous Corridors", games.corridors(data),
         "Dangerous Corridors guide: weapons, upgrades and their costs, enemies, markets, gold and floors.")]:
    (OUT / out).write_text(page(f"{title} | Palace of 80%", body, out, desc, path=out), encoding="utf-8")
if (OUT / "img").resolve() != (SRC / "img").resolve():
    shutil.copytree(SRC / "img", OUT / "img", dirs_exist_ok=True)
(OUT / "CNAME").write_text(DOMAIN + "\n")
for extra in ("style.css", "favicon.svg"):
    (OUT / extra).write_bytes((SRC / extra).read_bytes())
(OUT / ".nojekyll").write_text("")
print("built", sorted(p.name for p in OUT.iterdir()))
