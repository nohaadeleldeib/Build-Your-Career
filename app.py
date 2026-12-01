
import os
import time
import hmac
import hashlib
import logging
import secrets
import json
import re
from datetime import datetime, timedelta, timezone
from functools import wraps

from flask import (
    Flask, Response, render_template, request, redirect,
    url_for, session
)

import config  # must come first: loads .env before anything reads the environment
from db import (
    get_db_connection, now_iso, new_public_id,
    new_access_token, new_join_token, IntegrityErrors,
    init_db
)
import content
import scoring
from qr import make_qr_svg


app = Flask(__name__)


config.validate()
init_db()
SECRET_KEY = config.SECRET_KEY
ORGANIZER_PASSWORD = config.ORGANIZER_PASSWORD
PRODUCTION = config.is_production()

app.secret_key = SECRET_KEY

# اسم كوكي مخصص لهذا التطبيق حتى لا يتعارض مع تطبيقات Flask أخرى على localhost،
# وحتى تُبطَل أي كوكيز قديمة باسم "session" من نسخ سابقة.
app.config.update(
    SESSION_COOKIE_NAME="byc_session",
    SESSION_COOKIE_HTTPONLY=True,
    SESSION_COOKIE_SAMESITE="Lax",
    SESSION_COOKIE_SECURE=PRODUCTION,
    # Players keep their identity for a week (refresh / reconnect / reopen browser).
    PERMANENT_SESSION_LIFETIME=timedelta(days=7),
)

# ---------------------------------------------------------------------------
# Logging: يذهب إلى stderr (غير مخزَّن) ولا يحتوي أبداً على كلمات المرور.
# ---------------------------------------------------------------------------
INSTANCE_ID = f"{os.getpid()}-{int(time.time())}"
app.logger.setLevel(logging.INFO)

app.logger.info(
    "Build Your Career started: instance=%s file=%s",
    INSTANCE_ID, os.path.abspath(__file__)
)

# مدة صلاحية جلسة المنظّم (بالثواني)
ORGANIZER_SESSION_MAX_AGE = 8 * 60 * 60


def organizer_session_token():
    """
    بصمة مشتقة من كلمة المرور الحالية + SECRET_KEY (HMAC-SHA256).
    تُخزَّن في الجلسة بدل True، فإذا تغيّرت ORGANIZER_PASSWORD
    تتغير البصمة وتصبح كل جلسات المنظّم القديمة غير صالحة فوراً.
    لا يمكن استخراج كلمة المرور منها بدون SECRET_KEY.
    """
    return hmac.new(
        app.secret_key.encode("utf-8"),
        b"organizer-session-v1:" + ORGANIZER_PASSWORD.encode("utf-8"),
        hashlib.sha256
    ).hexdigest()


def clear_organizer_session():
    session.pop("organizer_auth", None)
    session.pop("organizer_auth_at", None)
    session.pop("organizer_logged_in", None)  # مفتاح النسخة القديمة


def is_organizer_authenticated():
    token = session.get("organizer_auth")
    issued_at = session.get("organizer_auth_at")

    if not isinstance(token, str) or not isinstance(issued_at, (int, float)):
        return False

    now = time.time()

    if issued_at > now + 60 or now - issued_at > ORGANIZER_SESSION_MAX_AGE:
        return False

    return secrets.compare_digest(
        token.encode("utf-8"),
        organizer_session_token().encode("utf-8")
    )


def organizer_required(view):
    @wraps(view)
    def wrapped(*args, **kwargs):
        if not is_organizer_authenticated():
            clear_organizer_session()
            return redirect(url_for("organizer_login"))
        return view(*args, **kwargs)
    return wrapped


@app.after_request
def organizer_response_headers(response):
    # صفحات المنظّم لا تُخزَّن أبداً في كاش المتصفح
    if request.path.startswith("/organizer"):
        response.headers["Cache-Control"] = "no-store, no-cache, must-revalidate, max-age=0"
        response.headers["Pragma"] = "no-cache"
        response.headers["Expires"] = "0"

    # Player pages must never be shown from a stale browser cache (back button etc.)
    if not request.path.startswith("/static"):
        response.headers.setdefault("Cache-Control", "no-store")
    response.headers.setdefault("X-Content-Type-Options", "nosniff")
    response.headers.setdefault("Referrer-Policy", "same-origin")

    # للتشخيص فقط: DEBUG_INSTANCE_HEADER=1 يُظهر أي عملية (process) ردّت على الطلب
    if os.environ.get("DEBUG_INSTANCE_HEADER") == "1":
        response.headers["X-Instance-Id"] = INSTANCE_ID

    return response


import content as _content_for_jinja
app.jinja_env.globals.update(
    ui=_content_for_jinja.ui,
    pick=_content_for_jinja.pick,
)

# Level definitions (levels 3-7), unchanged content from the original game.
LEVEL_DATA = {
    3: {
        "title_en": "Develop Your Skills",
        "title_ar": "طوّر مهاراتك",
        "scenario_en": "You want to become more employable, but cannot learn everything at once. Which two skills will you prioritize?",
        "scenario_ar": "تريد أن تزيد فرصك في الحصول على وظيفة، لكن لا يمكنك تعلم كل شيء في وقت واحد. ما المهارتان اللتان ستختارهما؟",
        "questions": [{
            "name": "skills",
            "type": "checkbox",
            "title_en": "Choose exactly two skills",
            "title_ar": "اختار مهارتين بالضبط",
            "options": [
                ("communication", "Communication", "التواصل"),
                ("programming", "Programming", "البرمجة"),
                ("problem_solving", "Problem Solving", "حل المشكلات"),
                ("leadership", "Leadership", "القيادة"),
                ("research", "Research", "البحث"),
                ("critical_thinking", "Critical Thinking", "التفكير النقدي"),
                ("teamwork", "Teamwork", "العمل الجماعي"),
                ("digital_skills", "Digital Skills", "المهارات الرقمية")
            ]
        }]
    },
    4: {
        "title_en": "Gain Experience",
        "title_ar": "اكتسب الخبرة",
        "scenario_en": "You have learned a lot at university, but need practical experience. What will you do next?",
        "scenario_ar": "تعلمت الكثير في الجامعة، لكنك تحتاج إلى خبرة عملية. ماذا ستفعل بعد ذلك؟",
        "questions": [
            {
                "name": "opportunity",
                "type": "radio",
                "title_en": "Choose an opportunity",
                "title_ar": "اختار فرصة",
                "options": [
                    ("internship", "Apply for an internship", "التقديم على تدريب"),
                    ("student_project", "Join a student project", "المشاركة في مشروع طلابي"),
                    ("portfolio", "Build a professional portfolio", "إنشاء Portfolio"),
                    ("volunteering", "Volunteer", "التطوع"),
                    ("competition", "Join a competition", "المشاركة في مسابقة"),
                    ("real_problem", "Work on a real-world problem", "حل مشكلة واقعية")
                ]
            },
            {
                "name": "followup",
                "type": "radio",
                "title_en": "What will you do after the experience?",
                "title_ar": "ماذا ستفعل بعد اكتساب الخبرة؟",
                "options": [
                    ("document", "Document your work and results", "توثيق عملك ونتائجك"),
                    ("feedback", "Ask for feedback", "طلب تقييم وملاحظات"),
                    ("reflect", "Reflect on what you learned", "مراجعة ما تعلمته"),
                    ("nothing", "Take no further action", "عدم اتخاذ أي خطوة إضافية")
                ]
            }
        ]
    },
    5: {
        "title_en": "Build Your Network",
        "title_ar": "ابنِ علاقاتك المهنية",
        "scenario_en": "At a professional event, you meet someone working in a field that interests you. What do you do?",
        "scenario_ar": "في فعالية مهنية، قابلت شخصاً يعمل في مجال يهمك. كيف ستتعامل معه؟",
        "questions": [
            {
                "name": "action",
                "type": "radio",
                "title_en": "What is your first action?",
                "title_ar": "ما أول خطوة ستقوم بها؟",
                "options": [
                    ("questions", "Ask meaningful questions", "طرح أسئلة مفيدة"),
                    ("introduce", "Introduce yourself", "التعريف بنفسك"),
                    ("contact", "Exchange contact information", "تبادل معلومات التواصل"),
                    ("linkedin", "Connect on LinkedIn", "التواصل عبر LinkedIn"),
                    ("job", "Immediately ask for a job", "طلب وظيفة مباشرة"),
                    ("nothing", "Do nothing", "عدم القيام بأي شيء")
                ]
            },
            {
                "name": "message",
                "type": "radio",
                "title_en": "How will you follow up?",
                "title_ar": "كيف ستتابع التواصل؟",
                "options": [
                    ("personalized", "Send a personalized message", "إرسال رسالة شخصية ومخصصة"),
                    ("generic", "Send a simple generic message", "إرسال رسالة عامة"),
                    ("none", "Do not follow up", "عدم متابعة التواصل")
                ]
            }
        ]
    },

    6: {
        "title_en": "Face a Challenge",
        "title_ar": "واجه التحدي",
        "scenario_en": "You are working on a team project with a deadline approaching. One member is not contributing, and the team disagrees about how to solve a technical problem. What will you do?",
        "scenario_ar": "تعمل مع فريق على مشروع، والموعد النهائي يقترب. أحد أعضاء الفريق لا يشارك في العمل، وهناك خلاف حول حل مشكلة تقنية. ماذا ستفعل؟",
        "questions": [{
            "name": "response",
            "type": "radio",
            "title_en": "Choose your response",
            "title_ar": "اختار طريقة تصرفك",
            "options": [
                ("organize", "Organize a meeting, divide tasks, and agree on a solution", "تنظيم اجتماع وتقسيم المهام والاتفاق على حل"),
                ("communicate", "Talk to the team member and understand the problem", "التحدث مع عضو الفريق وفهم سبب المشكلة"),
                ("solve", "Research the technical issue and suggest a solution", "البحث عن المشكلة التقنية واقتراح حل"),
                ("ignore", "Ignore the disagreement and focus only on your own task", "تجاهل الخلاف والتركيز على مهمتك فقط")
            ]
        }]
    },

    7: {
        "title_en": "The Big Opportunity",
        "title_ar": "الفرصة الكبرى",
        "scenario_en": "A company has announced an internship or job opportunity. Many students have applied. Why should they choose you?",
        "scenario_ar": "أعلنت شركة عن فرصة تدريب أو وظيفة، وتقدم إليها عدد كبير من الطلاب. لماذا يجب أن يختاروك أنت؟",
        "questions": [
            {
                "name": "academic",
                "type": "radio",
                "title_en": "Academic Knowledge",
                "title_ar": "المعرفة الأكاديمية",
                "options": [
                    ("strong", "Strong academic knowledge and relevant coursework", "معرفة أكاديمية قوية ومقررات مرتبطة بالمجال"),
                    ("basic", "Basic academic knowledge", "معرفة أكاديمية أساسية"),
                    ("weak", "Limited academic preparation", "استعداد أكاديمي محدود")
                ]
            },
            {
                "name": "practical",
                "type": "radio",
                "title_en": "Practical Experience",
                "title_ar": "الخبرة العملية",
                "options": [
                    ("projects", "Completed relevant projects and practical work", "أنجزت مشاريع وأعمالاً عملية مرتبطة بالمجال"),
                    ("some", "Participated in a few practical activities", "شاركت في بعض الأنشطة العملية"),
                    ("none", "Have little practical experience", "خبرتي العملية محدودة")
                ]
            },
            {
                "name": "skills",
                "type": "radio",
                "title_en": "Relevant Skills",
                "title_ar": "المهارات",
                "options": [
                    ("strong", "Demonstrate strong relevant skills", "أمتلك مهارات قوية ومرتبطة بالوظيفة"),
                    ("developing", "Currently developing relevant skills", "أعمل على تطوير مهاراتي")
                ]
            },
            {
                "name": "networking",
                "type": "radio",
                "title_en": "Teamwork and Communication",
                "title_ar": "العمل الجماعي والتواصل",
                "options": [
                    ("strong", "Communicate clearly and work well in teams", "أتواصل بوضوح وأعمل بكفاءة ضمن الفريق"),
                    ("developing", "Still improving my communication and teamwork", "ما زلت أطور مهارات التواصل والعمل الجماعي")
                ]
            }
        ]
    }

}


# ===========================================================================
# Player-facing helpers
# ===========================================================================
LANGS = ("ar", "en")
PLAYER_COLUMNS = """
    p.id, p.public_id, p.nickname, p.status, p.current_level, p.total_score,
    p.academic_score, p.practical_score, p.skills_score, p.networking_score,
    p.completed_at, p.final_status, p.last_activity, p.requested_at, p.joined_at,
    (SELECT COUNT(*) FROM answers a WHERE a.player_id = p.id) AS levels_done,
    (SELECT MAX(a.submitted_at) FROM answers a WHERE a.player_id = p.id) AS last_answer_at
"""


def norm_ts(value):
    """Return a timestamp as an ISO-8601 UTC string (works for SQLite and PostgreSQL)."""
    if value is None:
        return None
    if hasattr(value, "strftime"):
        return value.strftime("%Y-%m-%dT%H:%M:%SZ")
    text = str(value).replace(" ", "T")
    return text if text.endswith("Z") else text + "Z"


def seconds_since(value):
    text = norm_ts(value)
    if not text:
        return None
    try:
        then = datetime.strptime(text[:19], "%Y-%m-%dT%H:%M:%S").replace(tzinfo=timezone.utc)
    except ValueError:
        return None
    return (datetime.now(timezone.utc) - then).total_seconds()


def detect_language():
    lang = request.values.get("lang")
    if lang in LANGS:
        return lang
    if session.get("language") in LANGS:
        return session["language"]
    return request.accept_languages.best_match(["ar", "en"]) or "en"


def clean_nickname(raw):
    text = re.sub(r"[\x00-\x1f\x7f\u200e\u200f\u202a-\u202e]", "", raw or "")
    text = re.sub(r"\s+", " ", text).strip()
    return text if 1 <= len(text) <= 25 else None



def base_url():
    """
    Public address used for QR codes and links.
    On Vercel, use the domain currently serving the request.
    Locally, preserve the existing BASE_URL behavior.
    """
    if os.environ.get("VERCEL") == "1":
        return request.host_url.rstrip("/"), "request"

    if config.BASE_URL:
        return config.BASE_URL, "env"

    current = request.host_url.rstrip("/")
    if config.is_local_url(current):
        ip = config.lan_ip()
        if ip:
            port = request.environ.get("SERVER_PORT", "5000")
            return f"http://{ip}:{port}", "auto-lan"

    return current, "request"



def join_url_for(room):
    return f"{base_url()[0]}/j/{room['join_token']}"


def error_page(key, status=400, lang=None):
    lang = lang or detect_language()
    return render_template(
        "error.html", language=lang,
        message=content.ui(key, lang), status_code=status
    ), status


def current_player(db=None):
    """The player of this browser session (joined with the room status), or None."""
    pid = session.get("player_id")
    if not pid:
        return None
    sql = """
        SELECT p.*, r.status AS room_status, r.code AS room_code
        FROM players p JOIN rooms r ON r.id = p.room_id
        WHERE p.id = ?
    """
    if db is not None:
        return db.execute(sql, (pid,)).fetchone()
    with get_db_connection() as conn:
        return conn.execute(sql, (pid,)).fetchone()


def touch_player(player):
    """Record activity, at most once every 20 seconds per player."""
    age = seconds_since(player["last_activity"])
    if age is not None and age < 20:
        return
    with get_db_connection(write=True) as db:
        db.execute("UPDATE players SET last_activity = ? WHERE id = ?",
                   (now_iso(), player["id"]))


def recovery_url(player):
    return f"{base_url()[0]}/resume/{player['access_token']}"


def player_home(p):
    """Where this player should be right now."""
    if p["status"] != "approved":
        return "/pending"
    if p["completed_at"] or p["room_status"] == "completed":
        return "/results"
    if p["room_status"] == "active" and 1 <= (p["current_level"] or 0) <= 7:
        return f"/level/{p['current_level']}"
    return "/waiting"


def set_language_if_requested(p):
    lang = request.args.get("lang")
    if lang in LANGS and lang != p["language"]:
        with get_db_connection(write=True) as db:
            db.execute("UPDATE players SET language = ? WHERE id = ?", (lang, p["id"]))
        session["language"] = lang
        return lang
    return p["language"]


def parse_answer(level, raw):
    """Stored answers: level 1 is a plain string (original format), others JSON."""
    if level == 1 and not str(raw).startswith("{"):
        return {"path": raw}
    return json.loads(raw)


class _FormFromDict(dict):
    def getlist(self, key):
        value = self.get(key, [])
        return value if isinstance(value, list) else [value]


def rescore(level, answer):
    """Recompute the category points of a saved answer (used for feedback/audits)."""
    _, pts = scoring.score_level(level, _FormFromDict(answer))
    return pts


def store_report(db, player_id):
    """Create the Career Reality Check once (idempotent). Must run inside a transaction."""
    row = db.execute(
        "SELECT academic_score, practical_score, skills_score, networking_score "
        "FROM players WHERE id = ?", (player_id,)).fetchone()
    answers = {
        r["level"]: parse_answer(r["level"], r["answer"])
        for r in db.execute(
            "SELECT level, answer FROM answers WHERE player_id = ?", (player_id,)).fetchall()
    }
    report = content.build_report({
        "academic": row["academic_score"], "practical": row["practical_score"],
        "skills": row["skills_score"], "networking": row["networking_score"],
    }, answers)
    db.execute(
        "INSERT INTO reports (player_id, data, created_at) VALUES (?, ?, ?) "
        "ON CONFLICT(player_id) DO NOTHING",
        (player_id, json.dumps(report), now_iso()))


# ===========================================================================
# Player routes
# ===========================================================================
@app.route("/")
def home():
    return render_template(
        "index.html", language=detect_language(),
        has_session=bool(session.get("player_id")))


@app.route("/join")
def join_legacy():
    # Players no longer type a room code: they scan the room's QR code.
    return redirect(url_for("home"))


@app.route("/j/<token>", methods=["GET", "POST"])
def join_room(token):
    lang = detect_language()

    with get_db_connection() as db:
        room = db.execute("SELECT * FROM rooms WHERE join_token = ?", (token,)).fetchone()

    if not room:
        return error_page("err_bad_link", 404, lang)

    # Same browser already joined this room -> back to its own state (no duplicates).
    existing = current_player()
    if existing and existing["room_id"] == room["id"]:
        return redirect("/play")

    def render_join(error_key=None, nonce=None, status=200):
        return render_template(
            "join.html", language=lang, token=token,
            nonce=nonce or secrets.token_urlsafe(12),
            late=room["status"] in ("active", "paused"),
            closed=room["status"] == "completed",
            error=content.ui(error_key, lang) if error_key else None,
        ), status

    if request.method == "GET":
        return render_join()

    nickname = clean_nickname(request.form.get("nickname"))
    nonce = (request.form.get("nonce") or "")[:64] or None
    if not nickname:
        return render_join("err_nickname", nonce, 400)

    player_id = None
    try:
        with get_db_connection(write=True) as db:
            fresh = db.execute(
                "SELECT * FROM rooms WHERE id = ?" + db.lock_room_share,
                (room["id"],)).fetchone()

            if fresh["status"] == "completed":
                return render_join("err_closed", nonce, 403)

            # Double-click / refresh of the same form -> same player, no duplicate.
            if nonce:
                dup = db.execute(
                    "SELECT id FROM players WHERE room_id = ? AND join_nonce = ?",
                    (room["id"], nonce)).fetchone()
                if dup:
                    player_id = dup["id"]

            if player_id is None:
                status = "approved" if fresh["status"] == "waiting" else "pending"
                stamp = now_iso()
                player_id = db.execute(
                    """INSERT INTO players
                       (room_id, nickname, language, current_level, public_id,
                        access_token, status, join_nonce, requested_at, last_activity)
                       VALUES (?, ?, ?, 0, ?, ?, ?, ?, ?, ?) RETURNING id""",
                    (room["id"], nickname, lang, new_public_id(), new_access_token(),
                     status, nonce, stamp, stamp)).fetchone()["id"]
    except IntegrityErrors:
        with get_db_connection() as db:
            dup = db.execute(
                "SELECT id FROM players WHERE room_id = ? AND join_nonce = ?",
                (room["id"], nonce)).fetchone()
        if not dup:
            return render_join("err_session", nonce, 500)
        player_id = dup["id"]

    session.permanent = True
    session["player_id"] = player_id
    session["language"] = lang
    return redirect("/play")


@app.route("/resume/<token>")
def resume(token):
    with get_db_connection() as db:
        row = db.execute("SELECT id, language FROM players WHERE access_token = ?",
                         (token,)).fetchone()
    if not row:
        return error_page("err_resume", 404)
    session.permanent = True
    session["player_id"] = row["id"]
    session["language"] = row["language"]
    return redirect("/play")


@app.route("/play")
def play():
    p = current_player()
    if not p:
        return redirect("/")
    return redirect(player_home(p))


@app.route("/pending")
def pending():
    p = current_player()
    if not p:
        return redirect("/")
    if p["status"] == "approved":
        return redirect("/play")

    if p["status"] == "removed":
        state = "removed"
    elif p["status"] == "rejected":
        state = "rejected"
    elif p["room_status"] == "completed":
        state = "closed"
    else:
        state = "pending"

    return render_template(
        "pending.html", player=p, language=p["language"], state=state,
        recovery_url=recovery_url(p))


@app.route("/waiting")
def waiting():
    p = current_player()
    if not p:
        return redirect(url_for("home"))
    if p["status"] != "approved":
        return redirect("/pending")
    if player_home(p) not in ("/waiting",):
        return redirect(player_home(p))
    return render_template(
        "waiting.html", player=p, language=p["language"],
        recovery_url=recovery_url(p))


@app.route("/check-game-status")
def check_game_status():
    p = current_player()
    if not p:
        return {"status": "error"}, 401
    touch_player(p)
    return {
        "status": p["room_status"],
        "level": p["current_level"],
        "player_status": p["status"],
        "completed": bool(p["completed_at"]),
    }


@app.route("/level/<int:level_number>")
def show_level(level_number):
    p = current_player()
    if not p:
        return redirect("/")
    if p["status"] != "approved":
        return redirect("/pending")
    if p["completed_at"] or p["room_status"] == "completed":
        return redirect("/results")
    if p["room_status"] != "active":
        return redirect("/waiting")

    touch_player(p)
    current = p["current_level"]

    if level_number not in range(1, 8):
        return error_page("err_wrong_level", 404, p["language"])
    if level_number != current:
        if level_number < current:
            return redirect(f"/level/{current}")
        return error_page("err_wrong_level", 403, p["language"])

    with get_db_connection() as db:
        saved = db.execute(
            "SELECT answer FROM answers WHERE player_id = ? AND level = ?",
            (p["id"], level_number)).fetchone()

    if level_number == 1:
        return render_template(
            "level.html", player=p, language=p["language"],
            saved_path=saved["answer"] if saved else None)

    if level_number == 2:
        return render_template(
            "level2.html", player=p, language=p["language"],
            saved_hours=json.loads(saved["answer"]) if saved else None)

    saved_answer = parse_answer(level_number, saved["answer"]) if saved else None
    return render_template(
        "level_generic.html", player=p, language=p["language"],
        level_number=level_number, data=LEVEL_DATA[level_number],
        saved_answer=saved_answer)


# ---------------------------------------------------------------------------
# Answer submission (self-paced; server-side scoring; idempotent)
# ---------------------------------------------------------------------------
def process_submission(level):
    p = current_player()
    if not p:
        return redirect("/")
    lang = p["language"]

    try:
        answer, pts = scoring.score_level(level, request.form)
    except scoring.InvalidAnswer:
        return error_page("err_invalid_answer", 400, lang)

    outcome = "ok"
    with get_db_connection(write=True) as db:
        row = db.execute(
            """SELECT p.id, p.status, p.current_level, p.completed_at,
                      p.academic_score, p.practical_score, p.skills_score,
                      p.networking_score, r.status AS room_status
               FROM players p JOIN rooms r ON r.id = p.room_id
               WHERE p.id = ?""" + db.lock_player_room,
            (p["id"],)).fetchone()

        if not row or row["status"] != "approved":
            outcome = "forbidden"
        elif row["room_status"] != "active":
            outcome = "not_active"          # paused or ended: nothing is saved
        elif db.execute("SELECT 1 FROM answers WHERE player_id = ? AND level = ?",
                        (row["id"], level)).fetchone():
            outcome = "duplicate"           # already saved: never score twice
        elif row["current_level"] != level:
            outcome = "wrong_level"
        else:
            stored = answer["path"] if level == 1 else json.dumps(answer)
            inserted = db.execute(
                """INSERT INTO answers (player_id, level, answer, score)
                   VALUES (?, ?, ?, ?)
                   ON CONFLICT(player_id, level) DO NOTHING RETURNING id""",
                (row["id"], level, stored, sum(pts))).fetchone()

            if not inserted:
                outcome = "duplicate"
            else:
                new = {
                    c: min(row[f"{c}_score"] + pts[i], scoring.CATEGORY_MAX[c])
                    for i, c in enumerate(scoring.CATEGORIES)
                }
                total = min(sum(new.values()), scoring.TOTAL_MAX)
                stamp = now_iso()
                finished = level == 7
                db.execute(
                    """UPDATE players
                       SET academic_score = ?, practical_score = ?, skills_score = ?,
                           networking_score = ?, total_score = ?, current_level = ?,
                           completed_at = ?, last_activity = ?
                       WHERE id = ?""",
                    (new["academic"], new["practical"], new["skills"],
                     new["networking"], total, level + 1,
                     stamp if finished else None, stamp, row["id"]))
                if finished:
                    store_report(db, row["id"])

    if outcome in ("ok", "duplicate"):
        return redirect(url_for("feedback", level=level))
    if outcome == "not_active":
        return redirect("/play")
    if outcome == "forbidden":
        return redirect("/pending")
    return error_page("err_wrong_level", 403, lang)


@app.route("/submit-level-1", methods=["POST"])
def submit_level_1():
    return process_submission(1)


@app.route("/submit-level-2", methods=["POST"])
def submit_level_2():
    return process_submission(2)


@app.route("/submit-level/<int:level_number>", methods=["POST"])
def submit_generic_level(level_number):
    return process_submission(level_number)


@app.route("/submit-final-level/<int:level_number>", methods=["POST"])
def submit_final_level(level_number):
    return process_submission(level_number)


@app.route("/feedback/<int:level>")
def feedback(level):
    p = current_player()
    if not p:
        return redirect("/")
    if p["status"] != "approved":
        return redirect("/pending")
    lang = set_language_if_requested(p)

    with get_db_connection() as db:
        saved = db.execute(
            "SELECT answer FROM answers WHERE player_id = ? AND level = ?",
            (p["id"], level)).fetchone()

    if level not in range(1, 8) or not saved:
        return redirect("/play")    # unanswered levels never reveal anything

    answer = parse_answer(level, saved["answer"])
    pts = rescore(level, answer)
    points = [(content.pick(content.CATEGORY_NAME[c], lang), pts[i])
              for i, c in enumerate(scoring.CATEGORIES) if pts[i] > 0]

    return render_template(
        "feedback.html", player=p, language=lang, level=level,
        level_title=content.pick(content.LEVEL_NAME[level], lang),
        paragraphs=content.build_feedback(level, answer, lang),
        points=points, total_points=sum(pts),
        recovery_url=recovery_url(p))


# ---------------------------------------------------------------------------
# Results + Career Reality Check
# ---------------------------------------------------------------------------
def display_status(p, room_status):
    if p["status"] in ("pending", "rejected", "removed"):
        return p["status"]
    if p["completed_at"]:
        return "completed"
    if room_status == "completed":
        return "incomplete"
    if (p["current_level"] or 0) == 0:
        return "lobby"
    return "in_progress"


def room_players(db, room_id, only_status=None):
    sql = f"SELECT {PLAYER_COLUMNS} FROM players p WHERE p.room_id = ?"
    params = [room_id]
    if only_status:
        sql += " AND p.status = ?"
        params.append(only_status)
    rows = []
    for r in db.execute(sql, tuple(params)).fetchall():
        d = dict(r)
        for key in ("completed_at", "last_activity", "requested_at",
                    "joined_at", "last_answer_at"):
            d[key] = norm_ts(d.get(key))
        rows.append(d)
    return rows


@app.route("/results")
def results():
    p = current_player()
    if not p:
        return redirect("/")
    if p["status"] != "approved":
        return redirect("/pending")
    lang = set_language_if_requested(p)
    room_ended = p["room_status"] == "completed"
    completed = bool(p["completed_at"])

    if not completed and not room_ended:
        return redirect(player_home(p))

    report = None
    awards, rank, total_players = [], None, None

    with get_db_connection(write=True) as db:
        answered = {r["level"] for r in db.execute(
            "SELECT level FROM answers WHERE player_id = ?", (p["id"],)).fetchall()}

        if completed:
            row = db.execute("SELECT data FROM reports WHERE player_id = ?", (p["id"],)).fetchone()
            if not row:                      # e.g. player finished before this update
                store_report(db, p["id"])
                row = db.execute("SELECT data FROM reports WHERE player_id = ?", (p["id"],)).fetchone()
            report = content.render_report(json.loads(row["data"]), lang)

        if room_ended:
            board = scoring.leaderboard(room_players(db, p["room_id"], "approved"))
            total_players = len(board)
            rank = next((i + 1 for i, x in enumerate(board) if x["id"] == p["id"]), None)
            won = scoring.compute_awards(board)
            awards = [content.pick(content.AWARD_NAME[k], lang)
                      for k, w in won.items() if w and w["id"] == p["id"]]

    levels = [{"n": n, "title": content.pick(content.LEVEL_NAME[n], lang),
               "done": n in answered} for n in range(1, 8)]
    scores = [{
        "name": content.pick(content.CATEGORY_NAME[c], lang),
        "score": p[f"{c}_score"], "max": scoring.CATEGORY_MAX[c],
        "percent": round(100 * p[f"{c}_score"] / scoring.CATEGORY_MAX[c]),
    } for c in scoring.CATEGORIES]

    return render_template(
        "results.html", player=p, language=lang, completed=completed,
        room_ended=room_ended, report=report, levels=levels, scores=scores,
        levels_done=len(answered), awards=awards, rank=rank,
        total_players=total_players, recovery_url=recovery_url(p))


# ===========================================================================
# Organizer: dashboard, QR, room control, approvals
# ===========================================================================
def build_state(db, room):
    status = room["status"]
    players = room_players(db, room["id"])
    for p in players:
        p["display_status"] = display_status(p, status)
        p["short_id"] = p["public_id"][:13] + "…"
    approved = [p for p in players if p["status"] == "approved"]
    board = scoring.leaderboard(approved)
    rank_of = {p["id"]: i + 1 for i, p in enumerate(board)}

    counts = {s: 0 for s in content.STATUS_NAME}
    for p in players:
        counts[p["display_status"]] += 1

    at_level = {n: 0 for n in range(1, 8)}
    for p in approved:
        if not p["completed_at"] and p["current_level"] in at_level:
            at_level[p["current_level"]] += 1
    done_level = {n: 0 for n in range(1, 8)}
    for r in db.execute(
        """SELECT a.level, COUNT(*) AS n FROM answers a
           JOIN players p ON p.id = a.player_id
           WHERE p.room_id = ? AND p.status = 'approved' GROUP BY a.level""",
            (room["id"],)).fetchall():
        done_level[r["level"]] = r["n"]

    ordered = board + [p for p in players if p["status"] != "approved"]
    table = [{
        "id": p["id"], "public_id": p["public_id"], "short_id": p["short_id"],
        "nickname": p["nickname"], "status": p["display_status"],
        "current_level": p["current_level"], "levels_done": p["levels_done"],
        "total": p["total_score"], "academic": p["academic_score"],
        "practical": p["practical_score"], "skills": p["skills_score"],
        "networking": p["networking_score"], "last_activity": p["last_activity"],
        "requested_at": p["requested_at"], "rank": rank_of.get(p["id"]),
    } for p in ordered]

    awards = {k: ({"nickname": w["nickname"], "score": w[f]} if w else None)
              for (k, f), w in zip(scoring.AWARD_FIELDS,
                                   scoring.compute_awards(board).values())}

    return {
        "room": {"id": room["id"], "code": room["code"], "status": status},
        "stats": {
            "approved": len(approved),
            "pending": counts["pending"],
            "active": counts["in_progress"],
            "completed": counts["completed"],
            "incomplete": counts["incomplete"],
            "lobby": counts["lobby"],
            "rejected": counts["rejected"],
            "removed": counts["removed"],
        },
        "levels": [{"level": n, "at": at_level[n], "done": done_level[n]}
                   for n in range(1, 8)],
        "players": table,
        "awards": awards,
        "server_time": now_iso(),
    }


def selected_room(db):
    room_id = request.args.get("room_id", type=int)
    if room_id:
        room = db.execute("SELECT * FROM rooms WHERE id = ?", (room_id,)).fetchone()
        if room:
            return room
    return db.execute("SELECT * FROM rooms ORDER BY id DESC LIMIT 1").fetchone()


@app.route("/organizer", methods=["GET", "POST"])
def organizer_login():

    if request.method == "GET":
        # فتح صفحة الدخول يُنهي أي جلسة منظّم سابقة (دون مسح جلسة اللاعب)
        clear_organizer_session()

    error = None

    if request.method == "POST":
        password = request.form.get("password", "")

        # المقارنة على bytes (UTF-8): تدعم كلمات المرور العربية/غير ASCII
        # بدون TypeError الذي كان يسبب خطأ 500.
        password_match = secrets.compare_digest(
            password.encode("utf-8"),
            ORGANIZER_PASSWORD.encode("utf-8")
        )

        app.logger.info(
            "Organizer login attempt: success=%s instance=%s",
            password_match, INSTANCE_ID
        )

        if password_match:
            session.clear()
            session["organizer_auth"] = organizer_session_token()
            session["organizer_auth_at"] = int(time.time())
            return redirect(url_for("organizer_dashboard"))

        error = "Incorrect password. Please try again."

    return render_template(
        "organizer_login.html",
        error=error
    )


@app.route("/organizer/dashboard")
@organizer_required
def organizer_dashboard():
    with get_db_connection() as db:
        room = selected_room(db)
        rooms = [dict(r) for r in db.execute(
            "SELECT id, code, status FROM rooms ORDER BY id DESC LIMIT 30").fetchall()]
        state = build_state(db, room) if room else None

    url, source = base_url()
    return render_template(
        "organizer_dashboard.html",
        room=room, rooms=rooms, state=state,
        join_url=join_url_for(room) if room else None,
        base_source=source,
        base_is_local=config.is_local_url(url),
        status_names={k: {"en": v[0], "ar": v[1]} for k, v in content.STATUS_NAME.items()},
        award_names={k: {"en": v[0], "ar": v[1]} for k, v in content.AWARD_NAME.items()},
    )


@app.route("/organizer/api/state")
@organizer_required
def organizer_state():
    with get_db_connection() as db:
        room = selected_room(db)
        if not room:
            return {"room": None}
        state = build_state(db, room)
    state["join_url"] = join_url_for(room)
    return state


@app.route("/organizer/qr/<int:room_id>.svg")
@organizer_required
def organizer_qr(room_id):
    with get_db_connection() as db:
        room = db.execute("SELECT * FROM rooms WHERE id = ?", (room_id,)).fetchone()
    if not room:
        return "Room not found", 404
    return Response(make_qr_svg(join_url_for(room)), mimetype="image/svg+xml")


@app.route("/organizer/qr-display/<int:room_id>")
@organizer_required
def organizer_qr_display(room_id):
    with get_db_connection() as db:
        room = db.execute("SELECT * FROM rooms WHERE id = ?", (room_id,)).fetchone()
    if not room:
        return "Room not found", 404
    url = join_url_for(room)
    return render_template("qr_display.html", room=room, join_url=url,
                           qr_svg=make_qr_svg(url))


def wants_json():
    return request.headers.get("X-Requested-With") == "fetch"


def action_result(ok, message="", http_status=200, room_id=None):
    if wants_json():
        return {"ok": ok, "message": message}, http_status
    return redirect(url_for("organizer_dashboard", room_id=room_id))


@app.route("/organizer/create-room", methods=["POST"])
@organizer_required
def create_room():
    # Every room gets its own unguessable join token => its own URL and QR code.
    with get_db_connection(write=True) as db:
        while True:
            code = secrets.token_hex(3).upper()
            if not db.execute("SELECT id FROM rooms WHERE code = ?", (code,)).fetchone():
                break
        room_id = db.execute(
            "INSERT INTO rooms (code, status, join_token) VALUES (?, 'waiting', ?) RETURNING id",
            (code, new_join_token())).fetchone()["id"]

    if wants_json():
        return {"ok": True, "room_id": room_id}
    return redirect(url_for("organizer_dashboard", room_id=room_id))


@app.route("/organizer/start-game", methods=["POST"])
@organizer_required
def start_game():
    room_id = request.form.get("room_id", type=int)
    changed = False
    if room_id:
        with get_db_connection(write=True) as db:
            cur = db.execute(
                "UPDATE rooms SET status = 'active', started_at = ? "
                "WHERE id = ? AND status = 'waiting'", (now_iso(), room_id))
            changed = cur.rowcount > 0
            if changed:
                db.execute(
                    "UPDATE players SET current_level = 1 "
                    "WHERE room_id = ? AND status = 'approved' AND current_level = 0",
                    (room_id,))
    return action_result(changed, room_id=room_id)


@app.route("/organizer/pause-room", methods=["POST"])
@organizer_required
def pause_room():
    room_id = request.form.get("room_id", type=int)
    changed = False
    if room_id:
        with get_db_connection(write=True) as db:
            changed = db.execute(
                "UPDATE rooms SET status = 'paused' WHERE id = ? AND status = 'active'",
                (room_id,)).rowcount > 0
    return action_result(changed, room_id=room_id)


@app.route("/organizer/resume-room", methods=["POST"])
@organizer_required
def resume_room():
    room_id = request.form.get("room_id", type=int)
    changed = False
    if room_id:
        with get_db_connection(write=True) as db:
            changed = db.execute(
                "UPDATE rooms SET status = 'active' WHERE id = ? AND status = 'paused'",
                (room_id,)).rowcount > 0
    return action_result(changed, room_id=room_id)


@app.route("/organizer/close-room", methods=["POST"])
@organizer_required
def close_room():
    """End Game: freeze results. Nothing is deleted."""
    room_id = request.form.get("room_id", type=int)
    changed = False
    if room_id:
        with get_db_connection(write=True) as db:
            changed = db.execute(
                "UPDATE rooms SET status = 'completed', ended_at = ? "
                "WHERE id = ? AND status IN ('waiting', 'active', 'paused')",
                (now_iso(), room_id)).rowcount > 0
            if changed:
                db.execute(
                    """UPDATE players
                       SET final_status = CASE WHEN completed_at IS NOT NULL
                                               THEN 'completed' ELSE 'incomplete' END
                       WHERE room_id = ? AND status = 'approved'""", (room_id,))
                for r in db.execute(
                        "SELECT id FROM players WHERE room_id = ? AND completed_at IS NOT NULL",
                        (room_id,)).fetchall():
                    store_report(db, r["id"])
    return action_result(changed, room_id=room_id)


def moderate(player_id, action):
    """Approve / reject / remove one player. Returns (ok, message_key, http_status)."""
    with get_db_connection(write=True) as db:
        row = db.execute(
            """SELECT p.id, p.status, r.status AS room_status
               FROM players p JOIN rooms r ON r.id = p.room_id
               WHERE p.id = ?""" + db.lock_player_room, (player_id,)).fetchone()
        if not row:
            return False, "Player not found", 404
        if row["room_status"] == "completed":
            return False, "The game has ended; results are frozen.", 409

        stamp = now_iso()
        if action == "approve":
            if row["status"] != "pending":
                return False, "This request is no longer pending.", 409
            level = 1 if row["room_status"] in ("active", "paused") else 0
            db.execute(
                """UPDATE players SET status = 'approved', current_level = ?,
                       decided_at = ?, last_activity = ?
                   WHERE id = ? AND status = 'pending'""",
                (level, stamp, stamp, player_id))
        elif action == "reject":
            if row["status"] != "pending":
                return False, "This request is no longer pending.", 409
            db.execute(
                "UPDATE players SET status = 'rejected', decided_at = ? "
                "WHERE id = ? AND status = 'pending'", (stamp, player_id))
        elif action == "remove":
            if row["status"] not in ("approved", "pending"):
                return False, "Nothing to remove.", 409
            db.execute(
                "UPDATE players SET status = 'removed', decided_at = ? WHERE id = ?",
                (stamp, player_id))
        else:
            return False, "Unknown action", 400
    return True, "", 200


@app.route("/organizer/player/<int:player_id>/<action>", methods=["POST"])
@organizer_required
def organizer_player_action(player_id, action):
    ok, message, code = moderate(player_id, action)
    return {"ok": ok, "message": message}, code


@app.route("/organizer/room/<int:room_id>/approve-all", methods=["POST"])
@organizer_required
def organizer_approve_all(room_id):
    approved = 0
    with get_db_connection() as db:
        pending_ids = [r["id"] for r in db.execute(
            "SELECT id FROM players WHERE room_id = ? AND status = 'pending' ORDER BY id",
            (room_id,)).fetchall()]
    for pid in pending_ids:
        ok, _, _ = moderate(pid, "approve")
        approved += 1 if ok else 0
    return {"ok": True, "approved": approved}


@app.route("/organizer/logout")
def organizer_logout():
    session.clear()
    return redirect(url_for("organizer_login"))


# ===========================================================================
# Projector leaderboard (public: nicknames and scores only)
# ===========================================================================
@app.route("/projector/<int:room_id>")
def projector(room_id):
    with get_db_connection() as db:
        room = db.execute("SELECT * FROM rooms WHERE id = ?", (room_id,)).fetchone()
    if not room:
        return error_page("err_bad_link", 404)
    return render_template("projector.html", room=room)


@app.route("/projector/<int:room_id>/data")
def projector_data(room_id):
    with get_db_connection() as db:
        room = db.execute("SELECT * FROM rooms WHERE id = ?", (room_id,)).fetchone()
        if not room:
            return {"error": "not found"}, 404
        players = room_players(db, room_id, "approved")

    board = scoring.leaderboard(players)
    awards = scoring.compute_awards(board)
    return {
        "room": {"code": room["code"], "status": room["status"]},
        "count": len(board),
        "top": [{
            "rank": i + 1, "nickname": p["nickname"], "total": p["total_score"],
            "academic": p["academic_score"], "practical": p["practical_score"],
            "skills": p["skills_score"], "networking": p["networking_score"],
            "status": display_status(p, room["status"]),
            "level": p["current_level"], "levels_done": p["levels_done"],
        } for i, p in enumerate(board[:10])],
        "awards": {k: ({"nickname": w["nickname"], "score": w[f]} if w else None)
                   for (k, f), w in zip(scoring.AWARD_FIELDS, awards.values())},
    }


# ===========================================================================


if __name__ == "__main__":
    _url = config.BASE_URL or (f"http://{config.lan_ip()}:{os.environ.get('PORT', 5000)}"
                               if config.lan_ip() else None)
    app.logger.info("Players on phones should reach the app at: %s "
                    "(set BASE_URL in .env to fix this address)", _url)
    app.run(
        host="0.0.0.0",
        port=int(os.environ.get("PORT", 5000)),
        debug=False
    )
