# palaceof80.com

Website for Palace of 80% (Idea Consolidation LLC): home, the game guides
(Games, Incremental Manager, Dangerous Corridors), Terms of Service, Privacy
Policy, Support and the invite page. Hosted on GitHub Pages at
https://palaceof80.com (the `CNAME` file); the old palaceof80.github.io
address redirects there.

Edit the files in `source/`, then rebuild the pages:

    python3 source/build.py source .

The game pages take their numbers from `source/data/games.json`. To refresh it
after changing the game, run this in the app project and copy the file over:

    godot --headless -s res://tools/export_site_data.gd -- games.json

Set `DRAFT = False` in `source/build.py` once the Terms and Privacy Policy are final.
