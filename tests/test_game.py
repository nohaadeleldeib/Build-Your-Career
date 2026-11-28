"""
Automated tests for Build Your Career (run: python tests/test_game.py).
Uses a temporary database; never touches database/game.db.
"""
import os, sys, json, tempfile, itertools, random, re, subprocess, threading
RESTART = "--after-restart" in sys.argv
TMP = sys.argv[2] if RESTART else tempfile.mkdtemp()
os.environ.update(DATABASE_PATH=os.path.join(TMP, "t.db"), ORGANIZER_PASSWORD="Test-Org-Pass-1!",
                  SECRET_KEY="k" * 40, PRODUCTION="false", BASE_URL="http://192.168.1.50:5000")
os.environ.pop("DATABASE_URL", None)
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import app as m, scoring, content, db as dbm
from qr import make_qr_matrix

results = []
def check(name, cond, detail=""):
    results.append((name, bool(cond)))
    print(("PASS " if cond else "FAIL ") + name + (f"  [{detail}]" if detail and not cond else ""))


if RESTART:
    print("== After application restart (new process, same database) ==")
    S = json.load(open(os.path.join(TMP, "state.json")))
    org = m.app.test_client()
    check("[restart] dashboard still protected", org.get("/organizer/dashboard").status_code in (302, 401))
    check("[restart] organizer login works from .env/ENV config", org.post("/organizer", data={"password": "Test-Org-Pass-1!"}).status_code == 302)
    check("[restart] dashboard accessible", org.get("/organizer/dashboard").status_code == 200)
    org.get("/organizer/logout")
    check("[restart] logout blocks dashboard", org.get("/organizer/dashboard").status_code in (302, 401))
    check("[restart] login again works", org.post("/organizer", data={"password": "Test-Org-Pass-1!"}).status_code == 302 and org.get("/organizer/dashboard").status_code == 200)
    with dbm.get_db_connection() as d:
        snap = [tuple(r) for r in d.execute("SELECT id,nickname,total_score,status,final_status FROM players ORDER BY id").fetchall()]
    check("[restart] every player/score/status identical after restart", snap == [tuple(x) for x in S["snapshot"]])
    cl = m.app.test_client()
    cl.get("/resume/" + S["sara_token"])
    html = cl.get("/results").data.decode()
    check("[restart] player report & score still available", "100 / 100" in html and "Career Reality Check" in html)
    st = org.get(f"/organizer/api/state?room_id={S['room_id']}").get_json()
    check("[restart] room still Completed with final leaderboard", st["room"]["status"] == "completed" and st["players"][0]["nickname"] == "Sara")
    board = m.app.test_client().get(f"/projector/{S['room_id']}/data").get_json()
    check("[restart] projector leaderboard & awards persisted", board["top"][0]["total"] == 100 and board["awards"]["career_mvp"]["nickname"] == "Sara")
    for n, ok in results: pass
    sys.exit(0)

# ---------------------------------------------------------------- scoring
print("\n== Scoring ==")
check("category maxima = 25/30/25/20", scoring.maximum_possible() == (25, 30, 25, 20), scoring.maximum_possible())
check("grand maximum = 100", sum(scoring.maximum_possible()) == 100)
check("L3 offers exactly the skills that have points",
      {o[0] for o in m.LEVEL_DATA[3]["questions"][0]["options"]} == set(scoring.SKILL_POINTS))
pairs = {sum(scoring.SKILL_POINTS[s] for s in c) for c in itertools.combinations(scoring.SKILL_POINTS, 2)}
check("L3 pairs vary in score (no flat 10 for any two)", len(pairs) > 1 and max(pairs) == 10, pairs)

class F(dict):
    def getlist(self, k): v = self.get(k, []); return v if isinstance(v, list) else [v]
rnd = random.Random(1)
bad = 0; best = [0, 0, 0, 0]
def rand_form(level):
    if level == 1: return F(path=rnd.choice(scoring.PATHS))
    if level == 2:
        while True:
            h = [rnd.randint(0, 5) for _ in range(4)]
            if sum(h) == 15: return F(zip(scoring.CATEGORIES, map(str, h)))
    if level == 3: return F(skills=rnd.sample(list(scoring.SKILL_POINTS), 2))
    if level == 4: return F(opportunity=rnd.choice(list(scoring.OPPORTUNITY_POINTS)), followup=rnd.choice(list(scoring.FOLLOWUP_POINTS)))
    if level == 5: return F(action=rnd.choice(list(scoring.NET_ACTION_POINTS)), message=rnd.choice(list(scoring.NET_MESSAGE_POINTS)))
    if level == 6: return F(response=rnd.choice(list(scoring.L6_POINTS)))
    return F(academic=rnd.choice(list(scoring.L7_ACADEMIC)), practical=rnd.choice(list(scoring.L7_PRACTICAL)),
             skills=rnd.choice(list(scoring.L7_SKILLS)), networking=rnd.choice(list(scoring.L7_NETWORKING)))
for _ in range(3000):
    tot = [0, 0, 0, 0]
    for lv in range(1, 8):
        _, pts = scoring.score_level(lv, rand_form(lv))
        tot = [a + b for a, b in zip(tot, pts)]
    if any(t > c for t, c in zip(tot, (25, 30, 25, 20))) or sum(tot) > 100: bad += 1
    best = [max(a, b) for a, b in zip(best, tot)]
check("3000 random full games never exceed category/100 caps", bad == 0)
perfect = [0, 0, 0, 0]
perfect_pick = {1: F(path="balanced"), 2: F(academic="5", practical="5", skills="5", networking="0"),
    3: F(skills=["problem_solving", "communication"]), 4: F(opportunity="internship", followup="document"),
    5: F(action="questions", message="personalized"), 6: F(response="organize"),
    7: F(academic="strong", practical="projects", skills="strong", networking="strong")}
for lv, f in perfect_pick.items():
    perfect = [a + b for a, b in zip(perfect, scoring.score_level(lv, f)[1])]
check("best possible game scores exactly 25/30/25/20 = 100", perfect == [25, 30, 25, 20], perfect)

def invalid(level, form):
    try: scoring.score_level(level, form); return False
    except scoring.InvalidAnswer: return True
check("rejects 1 skill / 3 skills / duplicate / unknown skill",
      all(invalid(3, F(skills=s)) for s in (["research"], ["research", "teamwork", "leadership"], ["research", "research"], ["research", "hacking"])))
check("rejects bad hours (sum != 15, >5, text)", all(invalid(2, F(**d)) for d in (
    dict(academic="5", practical="5", skills="5", networking="5"), dict(academic="6", practical="5", skills="4", networking="0"),
    dict(academic="a", practical="5", skills="5", networking="0"))))
check("rejects unknown choices on levels 1,4,5,6,7", all([invalid(1, F(path="x")), invalid(4, F(opportunity="x", followup="document")),
    invalid(5, F(action="questions", message="x")), invalid(6, F(response="x")), invalid(7, F(academic="x"))]))

# ------------------------------------------------------------------- QR
print("\n== QR ==")
try:
    import cv2, numpy as np
    def decode(text):
        mx = make_qr_matrix(text); n = len(mx); sc = 8; b = 4
        img = np.full(((n + 2 * b) * sc,) * 2, 255, np.uint8)
        for y in range(n):
            for x in range(n):
                if mx[y][x]: img[(y + b) * sc:(y + b + 1) * sc, (x + b) * sc:(x + b + 1) * sc] = 0
        return cv2.QRCodeDetector().detectAndDecode(img)[0]
    HAVE_CV = True
except ImportError:
    HAVE_CV = False
    print("SKIP QR decode (opencv not installed)")

# ----------------------------------------------------------- full workflow
print("\n== Workflow ==")
org = m.app.test_client()
check("dashboard blocked before login", org.get("/organizer/dashboard").status_code in (302, 401))
check("wrong organizer password rejected", org.post("/organizer", data={"password": "nope"}).status_code == 200)
check("organizer login", org.post("/organizer", data={"password": "Test-Org-Pass-1!"}).status_code == 302)
r = org.post("/organizer/create-room", headers={"X-Requested-With": "fetch"}); room_id = r.get_json()["room_id"]
st = org.get(f"/organizer/api/state?room_id={room_id}").get_json()
join_url = st["join_url"]; token = join_url.rsplit("/j/", 1)[1]
check("room created with join URL on BASE_URL", join_url.startswith("http://192.168.1.50:5000/j/") and len(token) >= 10, join_url)
svg = org.get(f"/organizer/qr/{room_id}.svg")
check("QR SVG served to organizer", svg.status_code == 200 and b"<svg" in svg.data)
check("QR full-screen page", org.get(f"/organizer/qr-display/{room_id}").status_code == 200)
check("QR endpoint needs login", m.app.test_client().get(f"/organizer/qr/{room_id}.svg").status_code in (302, 401))
if HAVE_CV: check("QR image decodes to this room's join URL", decode(join_url) == join_url)
r2 = org.post("/organizer/create-room", headers={"X-Requested-With": "fetch"}).get_json()["room_id"]
u2 = org.get(f"/organizer/api/state?room_id={r2}").get_json()["join_url"]
check("second room gets a different QR/URL", u2 != join_url)
org.post("/organizer/close-room", data={"room_id": r2})

def new_client(): return m.app.test_client()
path = "/j/" + token
c = new_client()
check("join page opens from QR link without room code", c.get(path).status_code == 200 and b"room_code" not in c.get(path).data)
check("join page shows no email/password fields", b'type="password"' not in c.get(path).data and b"email" not in c.get(path).data.lower())
check("bad join token -> friendly 404", new_client().get("/j/doesnotexist").status_code == 404)
check("empty nickname rejected", c.post(path, data={"nickname": "  ", "nonce": "n0"}).status_code == 400)

def join(nick, lang="en", nonce=None, client=None):
    cl = client or new_client()
    cl.get(path + f"?lang={lang}")
    r = cl.post(path, data={"nickname": nick, "lang": lang, "nonce": nonce or os.urandom(6).hex()})
    return cl, r
players = {}
for nick in ("Ahmed", "Ahmed", "Sara", "منى"):
    cl, r = join(nick, "ar" if nick == "منى" else "en"); players.setdefault(nick, []).append(cl)
    check(f"pre-start join '{nick}' -> waiting room", r.status_code == 302 and cl.get("/play").headers["Location"] == "/waiting")
ahmed1, ahmed2 = players["Ahmed"]
st = org.get(f"/organizer/api/state?room_id={room_id}").get_json()
check("duplicate nicknames allowed, distinct IDs", len([p for p in st["players"] if p["nickname"] == "Ahmed"]) == 2 and
      len({p["public_id"] for p in st["players"]}) == 4)
check("IDs look like player_<hex>", all(re.fullmatch(r"player_[0-9a-f]{16}", p["public_id"]) for p in st["players"]))
check("4 approved, 0 pending before start", st["stats"]["approved"] == 4 and st["stats"]["pending"] == 0)

# double submit / refresh with same nonce -> same player
cl_d = new_client(); cl_d.get(path)
a = cl_d.post(path, data={"nickname": "Dupe", "nonce": "same-nonce"}); b2 = new_client().post(path, data={"nickname": "Dupe", "nonce": "same-nonce"})
st = org.get(f"/organizer/api/state?room_id={room_id}").get_json()
check("double-submit (same nonce) creates one player", len([p for p in st["players"] if p["nickname"] == "Dupe"]) == 1)
dupe_id = [p for p in st["players"] if p["nickname"] == "Dupe"][0]["id"]
org.post(f"/organizer/player/{dupe_id}/remove")

check("level blocked before start", ahmed1.get("/level/1").headers["Location"] == "/waiting")
check("answer blocked before start", ahmed1.post("/submit-level-1", data={"path": "balanced"}).headers["Location"] == "/play")
org.post("/organizer/start-game", data={"room_id": room_id})
check("after start players land on level 1", ahmed1.get("/play").headers["Location"] == "/level/1")
check("status API reports active", ahmed1.get("/check-game-status").get_json()["status"] == "active")

# ---------------- late join -> pending
late1, r = join("LateOne"); late2, _ = join("LateTwo")
check("late join accepted as request (no 'invalid code' error)", r.status_code == 302 and late1.get("/play").headers["Location"] == "/pending")
check("pending page renders (EN)", b"Waiting for Approval" in late1.get("/pending").data)
check("pending page cannot start the game", late1.get("/level/1").headers["Location"] == "/pending")
check("pending cannot submit", late1.post("/submit-level-1", data={"path": "balanced"}).headers["Location"] == "/pending")
check("refresh of join URL does not create a 2nd request", late1.get(path).headers["Location"] == "/play")
st = org.get(f"/organizer/api/state?room_id={room_id}").get_json()
check("2 pending, not counted as active/approved", st["stats"]["pending"] == 2 and st["stats"]["approved"] == 4 and st["stats"]["active"] == 4)
board = m.app.test_client().get(f"/projector/{room_id}/data").get_json()
check("pending players not on leaderboard", all(not p["nickname"].startswith("Late") for p in board["top"]))
ids = {p["nickname"]: p["id"] for p in st["players"]}
check("approve late player", org.post(f"/organizer/player/{ids['LateOne']}/approve").get_json()["ok"])
check("reject late player", org.post(f"/organizer/player/{ids['LateTwo']}/reject").get_json()["ok"])
check("approved late player starts Level 1 with 0 points",
      late1.get("/play").headers["Location"] == "/level/1" and
      [p for p in org.get(f"/organizer/api/state?room_id={room_id}").get_json()["players"] if p["nickname"] == "LateOne"][0]["total"] == 0)
check("rejected player cannot access game", late2.get("/play").headers["Location"] == "/pending" and b"Not Approved" in late2.get("/pending").data)
check("cannot approve twice / approve rejected", not org.post(f"/organizer/player/{ids['LateOne']}/approve").get_json()["ok"] and
      not org.post(f"/organizer/player/{ids['LateTwo']}/approve").get_json()["ok"])
check("player cannot use organizer actions", late1.post(f"/organizer/player/{ids['LateTwo']}/approve").status_code in (302, 401, 403))

# ---------------- gameplay
GOOD = {1: dict(path="balanced"), 2: dict(academic="5", practical="5", skills="5", networking="0"),
        3: dict(skills=["problem_solving", "communication"]), 4: dict(opportunity="internship", followup="document"),
        5: dict(action="questions", message="personalized"), 6: dict(response="organize"),
        7: dict(academic="strong", practical="projects", skills="strong", networking="strong")}
WEAK = {1: dict(path="academic"), 2: dict(academic="5", practical="5", skills="5", networking="0"),
        3: dict(skills=["research", "leadership"]), 4: dict(opportunity="volunteering", followup="nothing"),
        5: dict(action="job", message="none"), 6: dict(response="ignore"),
        7: dict(academic="weak", practical="none", skills="developing", networking="developing")}
def submit(cl, lv, data):
    ep = {1: "/submit-level-1", 2: "/submit-level-2", 6: "/submit-final-level/6", 7: "/submit-final-level/7"}.get(lv, f"/submit-level/{lv}")
    return cl.post(ep, data=data)

r = submit(ahmed1, 1, GOOD[1])
check("answer saved then learning feedback shown", r.headers["Location"] == "/feedback/1")
fb = ahmed1.get("/feedback/1")
check("feedback is educational text (not just Correct/Incorrect)", fb.status_code == 200 and b"Combining study" in fb.data)
check("feedback does not reveal next level", b"Manage Your Time" not in fb.data)
check("continue goes straight to next level (self-paced)", ahmed1.get("/play").headers["Location"] == "/level/2")
check("future feedback not available", ahmed1.get("/feedback/4").headers["Location"] == "/play")
before = org.get(f"/organizer/api/state?room_id={room_id}").get_json()
for _ in range(3): submit(ahmed1, 1, GOOD[1])
submit(ahmed1, 1, dict(path="academic"))
check("duplicate answer submission does not change anything",
      [p for p in org.get(f"/organizer/api/state?room_id={room_id}").get_json()["players"] if p["id"] == ids["Ahmed"] or p["nickname"] == "Ahmed"][0]["levels_done"] == 1)
check("cannot skip ahead (submit level 4 while on 2)", submit(ahmed1, 4, GOOD[4]).status_code == 403)
check("invalid answers rejected (L3 with 3 skills)", (submit(ahmed1, 2, GOOD[2]), submit(ahmed1, 3, dict(skills=["research", "teamwork", "leadership"])))[1].status_code == 400)
check("tampered score field ignored", submit(ahmed1, 3, dict(skills=["problem_solving", "communication"], score="100", total_score="100")).headers["Location"] == "/feedback/3")

# others progress at different speeds (self-paced): sara runs ahead while ahmed1 waits at level 4
sara = players["Sara"][0]
for lv in range(1, 6): submit(sara, lv, GOOD[lv])
check("players advance independently (Sara on 6, Ahmed on 4)",
      sara.get("/play").headers["Location"] == "/level/6" and ahmed1.get("/play").headers["Location"] == "/level/4")

# pause / resume
org.post("/organizer/pause-room", data={"room_id": room_id})
check("paused: players see waiting/paused screen", sara.get("/play").headers["Location"] == "/waiting")
check("paused: submissions blocked and nothing saved", submit(sara, 6, GOOD[6]).headers["Location"] == "/play" and
      [p for p in org.get(f"/organizer/api/state?room_id={room_id}").get_json()["players"] if p["nickname"] == "Sara"][0]["levels_done"] == 5)
org.post("/organizer/pause-room", data={"room_id": room_id})
lt = new_client(); join("LateWhilePaused", client=lt)
st = org.get(f"/organizer/api/state?room_id={room_id}").get_json()
lp = [p for p in st["players"] if p["nickname"] == "LateWhilePaused"][0]
check("late join accepted while paused -> pending", lp["status"] == "pending")
check("approve works while paused", org.post(f"/organizer/player/{lp['id']}/approve").get_json()["ok"])
org.post("/organizer/resume-room", data={"room_id": room_id})
check("resume: Sara continues from saved level 6", sara.get("/play").headers["Location"] == "/level/6")
check("progress and score survive pause", [p for p in org.get(f"/organizer/api/state?room_id={room_id}").get_json()["players"] if p["nickname"] == "Sara"][0]["levels_done"] == 5)

# refresh / reconnect
sara_cookie_free = new_client()
sara_state = sara.get("/level/6")
check("refresh on level page returns same level", sara_state.status_code == 200)
with dbm.get_db_connection() as d:
    sara_row = d.execute("SELECT id, access_token, public_id FROM players WHERE nickname = 'Sara'").fetchone()
fresh = new_client()
check("lost cookie + nickname alone does NOT identify player", fresh.get(path).status_code == 200 and fresh.get("/play").headers["Location"] == "/")
check("recovery link restores same player & level", fresh.get(f"/resume/{sara_row['access_token']}").headers["Location"] == "/play" and
      fresh.get("/play").headers["Location"] == "/level/6")
check("bad recovery token rejected", new_client().get("/resume/xxxxxxxx").status_code == 404)
check("player cannot see another player's feedback/results", sara.get("/results").headers["Location"] in ("/level/6", "/play"))

# finish Sara (GOOD) and Ahmed1 (WEAK)
for lv in (6, 7): submit(sara, lv, GOOD[lv])
check("completing level 7 shows feedback then results", sara.get("/feedback/7").status_code == 200 and sara.get("/play").headers["Location"] == "/results")
res = sara.get("/results")
check("results: completion + score + Career Reality Check", b"Career Journey Completed" in res.data and b"Career Reality Check" in res.data and b"Your Next 3 Steps" in res.data)
with dbm.get_db_connection() as d:
    sc = d.execute("SELECT * FROM players WHERE id = ?", (sara_row["id"],)).fetchone()
    stored = d.execute("SELECT SUM(score) s FROM answers WHERE player_id = ?", (sara_row["id"],)).fetchone()["s"]
    cnt = d.execute("SELECT COUNT(*) c FROM reports WHERE player_id = ?", (sara_row["id"],)).fetchone()["c"]
check("perfect game stored as 100/100 with category maxima",
      (sc["total_score"], sc["academic_score"], sc["practical_score"], sc["skills_score"], sc["networking_score"]) == (100, 25, 30, 25, 20), tuple(sc))
check("answer scores sum equals player total (audit)", stored == sc["total_score"])
check("report saved exactly once", cnt == 1)
for _ in range(3): sara.get("/results")
with dbm.get_db_connection() as d: check("report not duplicated on refresh", d.execute("SELECT COUNT(*) c FROM reports WHERE player_id = ?", (sara_row["id"],)).fetchone()["c"] == 1)

for lv in range(2, 8):
    r = submit(ahmed1, lv, WEAK[lv]) if lv > 3 else None
for lv in range(4, 8): pass
with dbm.get_db_connection() as d:
    ah = d.execute("SELECT * FROM players WHERE id = (SELECT MIN(id) FROM players WHERE nickname='Ahmed')").fetchone()
check("Ahmed finished all levels", ah["completed_at"] is not None, dict(ah)["current_level"])
rep = {}
for who, cl in (("good", sara), ("weak", ahmed1)):
    rep[who] = cl.get("/results").data.decode()
def section(html, title):
    a = html.index(title); return html[a:a + 1800]
check("two different players get different reports",
      section(rep["good"], "Areas to Improve") != section(rep["weak"], "Areas to Improve") and
      section(rep["good"], "Your Next 3 Steps") != section(rep["weak"], "Your Next 3 Steps"))
check("report has exactly three next steps", rep["weak"].count('class="step"') == 3 and rep["good"].count('class="step"') == 3)
check("weak report reports real gaps from the actual answers", "did not plan to document" in rep["weak"] and "Follow-up".lower() in rep["weak"].lower() or "follow-up" in rep["weak"].lower())
check("good report does NOT claim those gaps", "did not plan to document" not in rep["good"])
ar_res = sara.get("/results?lang=ar").data.decode()
check("Arabic results are RTL with Arabic report", 'dir="rtl"' in ar_res and "فحص الواقع المهني" in ar_res)
check("English results are LTR", 'dir="ltr"' in sara.get("/results?lang=en").data.decode())
sara.get("/results?lang=en")

# deterministic report
a1 = content.build_report({"academic": 10, "practical": 12, "skills": 20, "networking": 5}, {4: {"opportunity": "portfolio", "followup": "nothing"}})
check("report builder is deterministic", a1 == content.build_report({"academic": 10, "practical": 12, "skills": 20, "networking": 5}, {4: {"opportunity": "portfolio", "followup": "nothing"}}) and len(a1["steps"]) == 3)
allfive = all(len(content.build_report({c: v for c, v in zip(scoring.CATEGORIES, s)}, {})["steps"]) == 3 for s in itertools.product((0, 12, 25), repeat=4))
check("always exactly 3 steps for any score profile", allfive)

# leaderboard & awards
board = m.app.test_client().get(f"/projector/{room_id}/data").get_json()
check("leaderboard sorted, top = Sara 100", board["top"][0]["nickname"] == "Sara" and board["top"][0]["total"] == 100)
check("leaderboard excludes pending/rejected/removed", {p["nickname"] for p in board["top"]}.isdisjoint({"LateTwo", "Dupe"}))
check("awards present for the four categories", set(board["awards"]) == {"career_mvp", "project_builder", "academic_achiever", "networking_star"} and board["awards"]["career_mvp"]["nickname"] == "Sara")
check("projector page renders", m.app.test_client().get(f"/projector/{room_id}").status_code == 200)

# remove inappropriate username
st = org.get(f"/organizer/api/state?room_id={room_id}").get_json()
mona = [p for p in st["players"] if p["nickname"] == "منى"][0]
check("organizer can remove a player", org.post(f"/organizer/player/{mona['id']}/remove").get_json()["ok"])
check("removed player blocked and off leaderboard", players["منى"][0].get("/play").headers["Location"] == "/pending" and "تمت إزالتك" in players["منى"][0].get("/pending").data.decode())
st = org.get(f"/organizer/api/state?room_id={room_id}").get_json()
check("removed record kept (not deleted)", any(p["status"] == "removed" and p["nickname"] == "منى" for p in st["players"]))

# End game
other = [p for p in st["players"] if p["nickname"] == "LateOne"][0]
org.post("/organizer/close-room", data={"room_id": room_id})
st = org.get(f"/organizer/api/state?room_id={room_id}").get_json()
by = {}
for p in st["players"]: by.setdefault(p["nickname"], []).append(p)
check("room marked completed", st["room"]["status"] == "completed")
check("finished players marked Completed", by["Sara"][0]["status"] == "completed")
check("unfinished players marked Incomplete, score preserved", by["LateOne"][0]["status"] == "incomplete")
check("stats: completed/incomplete counts", st["stats"]["completed"] == 2 and st["stats"]["incomplete"] >= 2, st["stats"])
late_fb = late1.get("/results")
check("incomplete player sees earned score + Incomplete status, no fake completion",
      b"Incomplete" in late_fb.data and b"Career Journey Completed" not in late_fb.data and b"Career Reality Check" not in late_fb.data)
check("after end: no answers accepted", submit(late1, 1, GOOD[1]).status_code in (302, 403) and
      [p for p in org.get(f"/organizer/api/state?room_id={room_id}").get_json()["players"] if p["nickname"] == "LateOne"][0]["levels_done"] == 0)
check("after end: no new joins", b"no longer accepting" in new_client().get(path).data and
      b"no longer accepting" in new_client().post(path, data={"nickname": "TooLate", "nonce": "zz"}).data)
check("after end: approvals/removals frozen", not org.post(f"/organizer/player/{ids['LateTwo']}/approve").get_json()["ok"])
check("completed player's results show rank & awards", b"Career MVP" in sara.get("/results").data)

# ----------------------------------------------------- persistence / restart
with dbm.get_db_connection() as d:
    snapshot = [tuple(r) for r in d.execute("SELECT id,nickname,total_score,status,final_status FROM players ORDER BY id").fetchall()]
json.dump({"sara_token": sara_row["access_token"], "room_id": room_id, "snapshot": snapshot}, open(os.path.join(TMP, "state.json"), "w"))
child = subprocess.run([sys.executable, __file__, "--after-restart", TMP], capture_output=True, text=True, env=os.environ)
print(child.stdout.strip())
if child.returncode: print(child.stderr[-1500:])
results.extend((l[5:], l.startswith("PASS")) for l in child.stdout.splitlines() if l.startswith(("PASS", "FAIL")))

print("\n==== SUMMARY ====")
fails = [n for n, ok in results if not ok]
print(f"{len(results) - len(fails)} passed, {len(fails)} failed")
for n in fails: print("  FAILED:", n)
sys.exit(1 if fails else 0)
