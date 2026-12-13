import os
import re
import sqlite3
from flask import Flask, request, render_template_string

DB_PATH = "/tmp/anime_search.db"
FLAG_FILE = "/flag.txt"

app = Flask(__name__)

IMAGES_DIR = os.path.join(app.root_path, "static", "images")
VALID_EXT = (".png",)

KNOWN_META = {
    "attack_on_titan": ("Attack on Titan", "Action, Dark Fantasy",
        "Humanity hides behind giant walls to survive man-eating titans."),
    "bleach": ("Bleach", "Action, Supernatural",
        "A teenager gains soul-reaper powers and starts clearing restless spirits."),
    "blue_lock": ("Blue Lock", "Sports, Psychological",
        "Young strikers compete in a brutal program to forge Japan's next ace."),
    "bocchi_the_rock": ("Bocchi the Rock!", "Comedy, Music",
        "A painfully shy guitarist is dragged into her first real band."),
    "code_geass": ("Code Geass", "Mecha, Political Drama",
        "An exiled prince gains a power of absolute command and leads a rebellion."),
    "cowboy_bebop": ("Cowboy Bebop", "Sci-Fi, Noir",
        "A crew of bounty hunters drifts between jobs on a run-down spaceship."),
    "death_note": ("Death Note", "Thriller, Supernatural",
        "A student who can kill with a name written in a notebook is hunted by a detective."),
    "demon_slayer": ("Demon Slayer", "Action, Supernatural",
        "A boy becomes a demon slayer to cure his sister and avenge his family."),
    "dragon_ball_z": ("Dragon Ball Z", "Action, Adventure",
        "Earth's strongest fighters train and clash against ever-stronger invaders."),
    "frieren": ("Frieren: Beyond Journey's End", "Fantasy, Drama",
        "An elf mage reflects on mortality after outliving her human companions."),
    "fullmetal_alchemist_brotherhood": ("Fullmetal Alchemist: Brotherhood", "Adventure, Fantasy",
        "Two brothers use alchemy hoping to restore their bodies after a forbidden ritual."),
    "haikyuu": ("Haikyuu!!", "Sports",
        "A short but driven player joins his school's volleyball team to chase a dream."),
    "jujutsu_kaisen": ("Jujutsu Kaisen", "Action, Supernatural",
        "A boy swallows a cursed object and joins a school fighting deadly curses."),
    "kaguya_sama_love_is_war": ("Kaguya-sama: Love Is War", "Romance, Comedy",
        "Two student council elites scheme endlessly rather than admit their feelings."),
    "mob_psycho_100": ("Mob Psycho 100", "Comedy, Supernatural",
        "A psychic middle schooler tries to live a normal life despite overwhelming power."),
    "my_hero_academia": ("My Hero Academia", "Action, Superhero",
        "A powerless boy inherits a legendary hero's power and enrolls in hero school."),
    "naruto_shippuden": ("Naruto: Shippuden", "Action, Adventure",
        "A young ninja grows stronger while chasing recognition and a missing friend."),
    "one_piece": ("One Piece", "Adventure, Fantasy",
        "A rubber-bodied pirate sails the seas in search of the ultimate treasure."),
    "psycho_pass": ("Psycho-Pass", "Sci-Fi, Thriller",
        "In a society that scores minds for criminal potential, an enforcer questions the system."),
    "re_zero": ("Re:Zero − Starting Life in Another World", "Fantasy, Drama",
        "A boy summoned to another world relives death after death to save those he cares for."),
    "spirited_away": ("Spirited Away", "Fantasy, Adventure",
        "A girl wanders into a spirit world and must work in a bathhouse to save her parents."),
    "spy_x_family": ("Spy x Family", "Comedy, Action",
        "A spy, an assassin and a telepath form a fake family, each hiding their secret."),
    "steins_gate": ("Steins;Gate", "Sci-Fi, Thriller",
        "A group of friends accidentally invent a way to send messages into the past."),
    "tokyo_ghoul": ("Tokyo Ghoul", "Horror, Dark Fantasy",
        "A student turned half-ghoul struggles to live between the human and ghoul worlds."),
    "violet_evergarden": ("Violet Evergarden", "Drama",
        "A former soldier learns to understand emotion by writing letters for other people."),
}


def _normalize_key(stem: str) -> str:
    return re.sub(r"[^a-z0-9]+", "_", stem.lower()).strip("_")


IMAGE_BY_TITLE = {}


def discover_anime():
    entries = []
    IMAGE_BY_TITLE.clear()
    if not os.path.isdir(IMAGES_DIR):
        return entries
    for fname in sorted(os.listdir(IMAGES_DIR)):
        stem, ext = os.path.splitext(fname)
        if ext.lower() not in VALID_EXT:
            continue
        if "poster" in stem.lower():
            continue
        key = _normalize_key(stem)
        if key in KNOWN_META:
            title, genre, synopsis = KNOWN_META[key]
        else:
            title = stem.replace("_", " ").strip()
            genre = "Anime"
            synopsis = "Synopsis coming soon."
        entries.append((title, genre, synopsis))
        IMAGE_BY_TITLE[title] = fname
    return entries


def get_flag() -> str:
    if os.path.exists(FLAG_FILE):
        content = open(FLAG_FILE, "r").read().strip()
        if content:
            return content
    return os.getenv("FLAG", "W1{local_dev_placeholder_flag}")


def init_db():
    if os.path.exists(DB_PATH):
        os.remove(DB_PATH)
    conn = sqlite3.connect(DB_PATH)
    cur = conn.cursor()
    cur.execute("""
        CREATE TABLE anime (
            id INTEGER PRIMARY KEY,
            title TEXT,
            genre TEXT,
            synopsis TEXT
        )
    """)
    cur.execute("""
        CREATE TABLE users (
            id INTEGER PRIMARY KEY,
            username TEXT,
            password TEXT,
            flag TEXT
        )
    """)
    anime = discover_anime()
    if not anime:
        anime = [("Attack on Titan", "Action, Dark Fantasy",
                   "Humanity hides behind giant walls to survive man-eating titans.")]
    cur.executemany(
        "INSERT INTO anime (title, genre, synopsis) VALUES (?, ?, ?)", anime
    )
    cur.execute(
        "INSERT INTO users VALUES (1, 'admin', 'S3cr3tP@ss!', ?)",
        (get_flag(),),
    )
    conn.commit()
    conn.close()


BLOCKED_WS = [" ", "\n", "\r", "\f", "\v"]


def waf_block(q: str) -> bool:
    return any(ch in q for ch in BLOCKED_WS)


PAGE = """
<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<title>Anime Search</title>
<style>
  :root {
    --bg: #0b0e14;
    --card: #141925;
    --border: #232b3d;
    --accent: #ff4d6d;
    --accent2: #7dd3fc;
    --text: #e6e9ef;
    --muted: #8892a6;
  }
  * { box-sizing: border-box; }
  body {
    font-family: 'Segoe UI', system-ui, sans-serif;
    max-width: 760px;
    margin: 48px auto;
    background: radial-gradient(circle at top, #11141d, var(--bg));
    color: var(--text);
    padding: 0 20px;
  }
  h1 {
    font-size: 1.9em;
    letter-spacing: 0.5px;
    background: linear-gradient(90deg, var(--accent), var(--accent2));
    -webkit-background-clip: text;
    background-clip: text;
    color: transparent;
    margin-bottom: 4px;
  }
  .subtitle { color: var(--muted); margin-top: 0; margin-bottom: 24px; font-size: 0.95em; }
  form { display: flex; gap: 10px; margin-bottom: 28px; }
  input[type=text] {
    flex: 1;
    padding: 10px 14px;
    border-radius: 8px;
    border: 1px solid var(--border);
    background: var(--card);
    color: var(--text);
    font-size: 1em;
  }
  input[type=text]:focus { outline: none; border-color: var(--accent2); }
  button {
    padding: 10px 20px;
    border-radius: 8px;
    border: none;
    background: linear-gradient(90deg, var(--accent), #ff8fa3);
    color: #140a0d;
    font-weight: 600;
    cursor: pointer;
  }
  button:hover { filter: brightness(1.08); }
  .card {
    display: flex;
    gap: 14px;
    background: var(--card);
    border: 1px solid var(--border);
    border-left: 3px solid var(--accent2);
    border-radius: 10px;
    padding: 14px 18px;
    margin-bottom: 12px;
  }
  .card img {
    width: 72px;
    height: 100px;
    object-fit: cover;
    border-radius: 6px;
    flex-shrink: 0;
    background: #0e1119;
  }
  .card-body { min-width: 0; }
  .card h3 { margin: 0 0 6px 0; color: #fff; font-size: 1.1em; }
  .tag {
    display: inline-block;
    font-size: 0.75em;
    color: var(--accent2);
    border: 1px solid var(--accent2);
    border-radius: 999px;
    padding: 2px 10px;
    margin-bottom: 8px;
  }
  .synopsis { color: var(--muted); font-size: 0.92em; line-height: 1.4; margin: 0; }
  .err { color: #ff6b6b; font-weight: 600; }
  .empty { color: var(--muted); font-style: italic; }
</style>
</head>
<body>
  <h1>🎬 Anime Search</h1>
  <p class="subtitle">Find your next anime to binge-watch.</p>
  <form method="get" action="/search">
    <input type="text" name="title" placeholder="Search by title..." value="{{ q|e }}">
    <button type="submit">Search</button>
  </form>

  {% if blocked %}
    <p class="err">403 Forbidden — request blocked by WAF.</p>
  {% elif error %}
    <p class="err">Query error: {{ error }}</p>
  {% elif results is not none %}
    {% if results %}
      {% for row in results %}
        <div class="card">
          {% if row[1] in images %}
            <img src="/static/images/{{ images[row[1]] }}" alt="{{ row[1] }}">
          {% endif %}
          <div class="card-body">
            <span class="tag">{{ row[2] }}</span>
            <h3>{{ row[1] }}</h3>
            <p class="synopsis">{{ row[3] }}</p>
          </div>
        </div>
      {% endfor %}
    {% else %}
      <p class="empty">No anime found.</p>
    {% endif %}
  {% endif %}
</body>
</html>
"""


def run_search(q):
    if waf_block(q):
        return render_template_string(
            PAGE, q=q, blocked=True, error=None, results=None, images=IMAGE_BY_TITLE
        ), 403

    sql = "SELECT id, title, genre, synopsis FROM anime WHERE title LIKE '%{}%'".format(q)

    conn = sqlite3.connect(DB_PATH)
    cur = conn.cursor()
    try:
        cur.execute(sql)
        rows = cur.fetchall()
        err = None
    except sqlite3.Error as e:
        rows = []
        err = str(e)
    conn.close()

    return render_template_string(
        PAGE, q=q, blocked=False, error=err,
        results=(rows if err is None else None), images=IMAGE_BY_TITLE
    )


@app.route("/")
def index():
    return run_search("")


@app.route("/search")
def search():
    q = request.args.get("title", "")
    return run_search(q)


if __name__ == "__main__":
    init_db()
    app.run(host="0.0.0.0", port=8081, debug=False)
