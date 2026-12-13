"""Build the palaceof80.github.io static site from the markdown sources.

Usage: python3 build.py SRC_DIR OUT_DIR
Set DRAFT = False once the Terms and Privacy Policy are final.
"""
import sys, pathlib, markdown

DRAFT = True
SRC, OUT = map(pathlib.Path, sys.argv[1:3])

NAV = [("index.html", "Home"), ("terms.html", "Terms"),
       ("privacy.html", "Privacy"), ("support.html", "Support")]

DRAFT_NOTE = ('<div class="draft">Draft: this document is still being reviewed '
              'and may change before Palace of 80% launches.</div>')


def page(title, body, current, desc, home=False):
    nav = "".join(
        f'<a href="{href}"{" class=on" if href == current else ""}>{name}</a>'
        for href, name in NAV)
    cls = "home" if home else "doc"
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{title}</title>
<meta name="description" content="{desc}">
<link rel="icon" href="favicon.svg" type="image/svg+xml">
<link rel="stylesheet" href="style.css">
</head>
<body class="{cls}">
<header><a class="brand" href="index.html"><span class="mark">80%</span> Palace of 80%</a>
<nav>{nav}</nav></header>
<main>
{body}
</main>
<footer>&copy; 2026 Idea Consolidation LLC &middot; Oakland County, Michigan &middot;
<a href="mailto:palaceof80@gmail.com">palaceof80@gmail.com</a></footer>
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
for slug, title, legal, desc in docs:
    body = md(f"{slug}.md")
    if legal and DRAFT:
        body = DRAFT_NOTE + "\n" + body
    (OUT / f"{slug}.html").write_text(
        page(f"{title} | Palace of 80%", body, f"{slug}.html", desc), encoding="utf-8")

invite = (SRC / "invite.html").read_text(encoding="utf-8")
(OUT / "invite.html").write_text(
    page("You're invited | Palace of 80%", invite, "", "A friend invited you to Palace of 80%. Enter their invite code for bonus dust."),
    encoding="utf-8")

home = (SRC / "home.html").read_text(encoding="utf-8")
(OUT / "index.html").write_text(
    page("Palace of 80% | Build a palace, share the ad revenue", home, "index.html",
         "Palace of 80%: watch ads, play minigames, build a palace, and share 80% of the app's ad revenue.",
         home=True), encoding="utf-8")
for extra in ("style.css", "favicon.svg"):
    (OUT / extra).write_bytes((SRC / extra).read_bytes())
(OUT / ".nojekyll").write_text("")
print("built", sorted(p.name for p in OUT.iterdir()))
