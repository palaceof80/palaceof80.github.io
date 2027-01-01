"""Game pages for the site, built from data/games.json.

data/games.json comes straight from the game's code (the app repo's
tools/export_site_data.gd), so these pages show the same numbers as the game.
"""
import html, json, math

SUFFIX = ["", "K", "M", "B", "T", "Qa", "Qi", "Sx", "Sp", "Oc", "No", "Dc"]
TYPES = {"fight": "Fight", "elite": "Elite fight", "market": "Market", "sanctuary": "Sanctuary"}


def big(n):
    """1234 -> 1,234; 3.2e9 -> 3.2B (the game's short names)."""
    n = float(n)
    if n < 1e6:
        return f"{n:,.0f}" if n == int(n) else f"{n:,.2f}".rstrip("0").rstrip(".")
    k = min(int(math.log10(n) // 3), len(SUFFIX) - 1)
    v = n / 10 ** (3 * k)
    return (f"{v:.2f}".rstrip("0").rstrip(".")) + SUFFIX[k]


def secs(s):
    s = float(s)
    if s < 120:
        return f"{s:g} s"
    m, r = divmod(int(round(s)), 60)
    return f"{m} min {r} s" if r else f"{m} min"


def e(text):
    return html.escape(str(text))


def table(head, rows, cls=""):
    th = "".join(f"<th>{h}</th>" for h in head)
    tr = "".join("<tr>" + "".join(f"<td>{c}</td>" for c in r) + "</tr>" for r in rows)
    return f'<table class="{cls}"><thead><tr>{th}</tr></thead><tbody>{tr}</tbody></table>'


def load(src):
    return json.loads((src / "data" / "games.json").read_text(encoding="utf-8"))


# ---------------------------------------------------------------- the hub

def hub(d):
    reg = [g for g in d["games"] if g["category"] == "regular"]
    short = [g for g in d["games"] if g["category"] != "regular"]
    pages = {"capitalist": ("incremental-manager.html", "img/incremental.jpg"),
             "corridors": ("dangerous-corridors.html", "img/corridors-bombs.jpg")}
    cards = ""
    for g in reg:
        href, pic = pages.get(g["id"], ("", ""))
        cards += (f'<a class="gamecard" href="{href}"><img src="{pic}" alt="" loading="lazy">'
                  f'<div><h2>{e(g["name"])}</h2><p>{e(g["blurb"])}</p><span class="more">Read the guide ›</span></div></a>')
    items = "".join(f"<li><strong>{e(g['name'])}</strong>: {e(g['blurb'])}</li>" for g in short)
    dust = d["dust"]
    return f"""<h1>Games</h1>
<p>Palace of 80% has two kinds of games. Both pay dust, which you spend on your palace.
Each game pays at most {dust['per_game']:,} dust a day, and all games together at most {dust['all_games']:,}.</p>
<h2>Regular games</h2>
<p>Longer games you keep coming back to. Your progress stays on your phone.</p>
<div class="gamecards">{cards}</div>
<h2>Short games</h2>
<p>Quick rounds you can finish in a few minutes. Play in Dust mode to earn dust, or Freeplay just for fun.</p>
<ul>{items}</ul>
"""


# ---------------------------------------------------------------- Incremental Manager

def incremental(d):
    m = d["incremental"]
    rows = []
    for i, j in enumerate(m["jobs"]):
        icon = f'<img class="jobicon" src="img/job-{j["id"]}.png" alt="">'
        unlock = "Open from the start" if i == 0 else big(j["unlock"])
        rows.append([f'{icon}<strong>{e(j["name"])}</strong>', unlock, secs(j["time"]), big(j["base"]),
                     big(j["manager"]), big(j["level_10"]), e(j["resource"]), e(j["crew"])])
    jobs = table(["Job", "Gold to unlock", "Bar time", "Gold per bar (level 1)", "Manager", "Level-up at level 10",
                  "% branch", "Free-level branch"], rows, "jobs")
    first, second = m["jobs"][0], m["jobs"][1]
    return f"""<h1>Incremental Manager</h1>
<p class="lead">{e(m['blurb'])}</p>

<h2>How it works</h2>
<div class="shot right"><img src="img/incremental.jpg" alt="Incremental Manager in the app: the Limeade Stand and French Fries jobs with their managers"></div>
<ul>
<li><strong>Jobs.</strong> Tap a job to fill its bar. A full bar pays gold. Each job down the list takes twice as long to fill but pays far more.</li>
<li><strong>Levels.</strong> Every level adds the job's level-1 pay again. A level costs {m['level_cost_mult']:g} &times; the job's unlock cost &times; level&sup2;
(the Limeade Stand counts its cost as 1 gold), so the {e(first['name'])} costs {big(m['level_cost_mult'])} gold at level 1 and {big(first['level_10'])} at level 10.</li>
<li><strong>Managers.</strong> A manager fills the bar for you, even with the app closed, for up to {m['offline_hours']:g} hours.
A manager costs {m['manager_mult']:g} &times; the job's unlock cost.</li>
<li><strong>Ads (optional).</strong> One ad adds {m['boost_ad_minutes']:g} minutes of 2&times; gold (bank up to {m['boost_max_hours']:g} hours).
Another adds {m['afk_ad_hours']:g} hours of away time (up to {m['afk_max_hours'] + m['offline_hours']:g} hours away in all).</li>
</ul>

<h2>Jobs and what they cost</h2>
<p>All numbers are in gold. The game writes big numbers as K (thousand), M (million), B (billion), T (trillion), Qa, Qi, Sx, Sp and so on; you can switch to scientific notation or letters in its Options.</p>
{jobs}

<h2>Branches</h2>
<ul>
<li><strong>% branch</strong> (Limes, Potatoes, ...): opens at level {m['left_unlock']}. Its bar takes {m['left_time_mult']:g}&times; as long as the job's own bar; each full bar adds {m['left_step_pct']:g}% to the job's pay.
Its manager costs {m['left_manager_bars']} bars' worth ({m['left_manager_bars'] * m['left_step_pct']:g}% of the bonus).</li>
<li><strong>Free-level branch</strong> (Cashiers, Cooks, ...): opens at level {m['right_unlock']}. Its bar takes {m['right_time_mult']:g}&times; as long; each full bar adds a free level.
Its manager costs {m['right_manager_levels']} of the job's levels.</li>
</ul>

<h2>Retire and New Dynasty</h2>
<ul>
<li><strong>Retire</strong> opens once the {e(m['jobs'][m['retire_after_job']]['name'])} job is unlocked. It starts the run over and adds a lasting <strong>Legacy</strong> bonus:
{m['retire_step_pct']:g}% for every level of every job, counted by the job's place in the list (the {e(second['name'])}'s levels count twice, and so on).</li>
<li><strong>New Dynasty</strong> opens once every job has a manager. It starts everything over (Legacy too) for +{m['dynasty_all_pct']:g}% to every job, for good (they add up),
and spins the prize wheel. Prizes are drawn truly at random, and each can be won only once:
<ul><li><strong>&times;2 line</strong> for a job: the job pays &times;2, then its % bars give double, then its free-level bars give 2 levels.</li>
<li><strong>Manager line</strong> for a job: its manager is hired the moment the job opens, then its % manager, then its free-level manager.</li></ul>
That is {m['prize_steps'] * 2 * len(m['jobs'])} prizes in all ({m['prize_steps']} in each line for each job). Once all are won, each New Dynasty gives +{m['dynasty_empty_pct']:g}% to every job instead.</li>
</ul>

<h2>Dust</h2>
<p>+1 dust the first time a job reaches each level, and +1 more every {m['dust_every']} levels each run, up to level {m['dust_max_level']}.
The game's daily dust limit applies.</p>
<p class="fine">Numbers may change while the game is being balanced.</p>
"""


# ---------------------------------------------------------------- Dangerous Corridors

def corridors(d):
    c = d["corridors"]
    weapons = table(["Weapon", "Wait before the first attack", "Time between attacks", ""],
                    [[f"<strong>{e(w['name'])}</strong>", "none" if w["windup"] == 0 else f"{w['windup']:g} s", f"{w['every']:g} s", e(w["text"])]
                     for w in c["weapons"]], "weapons")
    ups = ""
    for g in c["groups"]:
        rows = []
        for u in g["upgrades"]:
            grow = f"+{big(u['step'])} each level" if u["grow"] == "add" else f"&times;{u['step']:g} each level"
            mx = f" (max level {u['max']})" if u["max"] else ""
            rows.append([f"<strong>{e(u['name'])}</strong>", e(u["blurb"]), f"{big(u['base'])}, then {grow}{mx}",
                         ", ".join(big(x) for x in u["costs"]) + ", ..."])
        ups += f"<h3>{e(g['name'])}</h3>" + table(["Upgrade", "What it does", "Cost", "First five levels"], rows, "ups")
    enemies = table(["Enemy", "From floor", "HP", "Hits for", "Elite HP", "Elite hits for", "How it fights"],
                    [[f"<strong>{e(k['name'])}</strong>", k["from"], k["hp"], k["touch"], k["elite_hp"], k["elite_touch"], e(k["text"])] for k in c["enemies"]],
                    "enemies")
    bosses = table(["Floor", "Boss", "How it fights"],
                   [[b["floor"], f"<strong>{e(b['name'])}</strong>", e(b["text"])] for b in c["bosses"]],
                   "bosses")
    deep = table(["Floor", "Rooms", "Gold phase", "Enemy HP", "Enemy damage", "A slime has"],
                 [[r["floor"], r["rooms"], f"&times;{r['phase']}", f"&times;{r['hp']:.1f}", f"&times;{r['dmg']:.2f}",
                   f"{r['normal_hp']:,} HP, hits for {r['normal_touch']:,}"] for r in c["deep"]], "deep")
    potions = "".join(f"<li><strong>{e(p['name'])}</strong> ({p['pct']:g}% of the run's gold): {e(p['text'])}</li>" for p in c["potions"])
    odds = ", ".join(f"{TYPES.get(o['type'], o['type'])} {o['pct']}%" for o in c["odds"])
    gd = c["gold"]
    dust = c["dust"]
    return f"""<h1>Dangerous Corridors</h1>
<p class="lead">{e(c['blurb'])}</p>
<div class="shotrow">
<img src="img/corridors-bombs.jpg" alt="A fight: bombs flying over a wall at goblins and a bull" loading="lazy">
<img src="img/corridors-market_potion.jpg" alt="A market with healing and potions" loading="lazy">
<img src="img/corridors-camp_upgrades.jpg" alt="The camp, with weapons and upgrades" loading="lazy">
</div>

<h2>How it works</h2>
<ul>
<li><strong>Move and attack.</strong> Touch and drag to move. Let go, and your dustball attacks the nearest enemy by itself. It never attacks while moving.</li>
<li><strong>Floors.</strong> There are {c['floors']} floors. Floor 1 is 3 &times; 3 rooms, and the floor grows every 5 floors. About {c['link_pct']:g}% of neighboring rooms have a door between them, so it's a light maze, but every room can be reached.</li>
<li><strong>Rooms.</strong> Rooms are dark until you step in. A fight shuts the doors until every enemy is down. Between the entrance and the stairs down, rooms are: {odds}. Fight rooms have 5&ndash;8 enemies; elite fights have 5&ndash;7, a third to two thirds of them elite.</li>
<li><strong>Bosses.</strong> Every fifth floor, a boss room guards the stairs down. The boss starts with {c['boss_hp']:,} HP (more deeper down) and calls in slimes: the first after 1 second, then the wait doubles for each enemy already in the room (2 s, 4 s, 8 s...).</li>
<li><strong>Hazards.</strong> Holes stop you walking (shots fly over them). Spikes are up half the time and hit for {c['spike']}; their tips show just before they rise.</li>
<li><strong>Starting over.</strong> Beat all {c['floors']} floors (the last boss included, then its stairs) and camp offers a full restart: banked gold, upgrades and floors reset, and you earn an upgrade token. Each token is a free level of any upgrade. The level counts, but its price doesn't, so the next level costs what it would have without it (a free Projectiles level means the next one costs what the first did). Tokens add up each time you start over.</li>
<li><strong>Leaving.</strong> At the stairs down, leave or go deeper. At the stairs you came in by, you can also leave. You can start a run on any floor up to the deepest one you've completed; skipped floors pay nothing.</li>
</ul>

<h2>Gold</h2>
<ul>
<li>{gd['normal']} gold for a normal enemy, {gd['elite']} for an elite, {gd['boss']} for a boss, times the floor's <strong>phase</strong>: floors 1&ndash;5 &times;1, 6&ndash;10 &times;2, 11&ndash;15 &times;3, and so on.
Enemies that other enemies bring in (a boss's slimes, a split slime, a roulette spawner's calls, a goblin hut's goblins, a lich's raised dead, a Gemini twin back on its feet) pay nothing. Gold a thief got away with is gone; beat it first to get it back.</li>
<li>Gold you pick up belongs to the run. Take the stairs out and it all goes to your bank. If you die (or quit in the middle), only {c['death_keep_pct']}% of it does. The first time you die in a run, you can watch an ad instead, either to keep going with half your HP (nearby enemies are pushed back and anything about to hit you is called off) or to take 75% of the gold back to camp. That's one choice a run: the next time you die, it's back to {c['death_keep_pct']}%.</li>
<li>Banked gold buys upgrades at camp.</li>
</ul>

<h2>Weapons</h2>
<p>All four weapons are open from the start; pick one at camp before a run. You start with {c['base_hp']} HP and {c['base_damage']} damage.
Bomb blasts reach {c['bomb_radius']:g} tiles from where they land; the sword &amp; shield reaches {c['sword_reach']:g} tiles around you (both grow with AOE Range).</p>
{weapons}

<h2>Upgrades</h2>
<p>Bought at camp with banked gold. They last for good.</p>
{ups}

<h2>Markets and sanctuaries</h2>
<p>Market prices are a share of all the gold you've earned in this run (spending doesn't lower it; banked gold doesn't count).</p>
<ul>
<li><strong>Healing</strong>: stand on the healing spot and slide to choose: {c['heal_step_pct']:g}% of your max HP for every {c['heal_price_pct']:g}% of the run's gold.</li>
{potions}
</ul>
<p>Potions last until the end of the floor. A <strong>sanctuary</strong> offers a choice of one: heal half your HP, or open its chest for a free potion.</p>

<h2>Enemies</h2>
<p>Elites are bigger, with a purple outline. Two new kinds of enemy join every five floors, starting on floor 6 (just after each boss), with the tougher ones deeper down.
On the floors after they join, about {c['new_share_pct']:g}% of fights include some of the newest pair. Every earlier kind can still turn up, but the older a kind is, the less often it does.
Red on the floor always means something is about to land there. HP and damage below are floor 1 numbers (they grow as shown under Deeper floors).</p>
{enemies}

<h3>Bosses</h3>
<p>Every fifth floor ends with a boss, alone or with helpers, in a room changed for the fight. The first time you ever beat each one, you also get {c['first_win_mult']} times its gold (only once per boss, even after starting over). Each one builds on the enemies from the floors just before it, and most change at half HP (the mark in the middle of the boss's bar).</p>
{bosses}

<h3>Deeper floors</h3>
<p>Enemy HP grows with floor<sup>1.2</sup>, and enemy damage by 12% of its floor-1 value every floor.</p>
{deep}

<h2>Dust</h2>
<p>+{dust['room']} dust for each fight room you clear, +{dust['elite']} for an elite room, +{dust['boss']} for a boss, +{dust['new_floor']} the first time you reach a new deepest floor, and +1 for the dust mote that about {dust['mote_pct']:g}% of rooms have floating in them (those rooms twinkle on the map from the start of the floor). The game's daily dust limit applies.</p>
<p class="fine">Numbers may change while the game is being balanced.</p>
"""
