"""
All scoring rules for Build Your Career. Everything here runs on the server;
the browser never sends or influences a score.

Categories and maximums (exactly 100 in total):
    academic 25 | practical 30 | skills 25 | networking 20

Each level returns a tuple (academic, practical, skills, networking).

=============================================================================
SPEC-DEPENDENT ITEMS  (marked PROVISIONAL until checked against the PDF)
-----------------------------------------------------------------------------
The original Developer Specification PDF was not available when this file was
written. Two things could not be taken from it and are therefore isolated in
ONE place each, so they can be corrected by editing a single dictionary or
function without touching the rest of the application:

  1. SKILL_POINTS  - per-skill points for Level 3 (max 10 for the two skills).
  2. rank_key()    - tie-breaking rule for the leaderboard and the awards.

Set SKILL_POINTS_VERIFIED / TIE_BREAK_VERIFIED to True once they match the PDF.
=============================================================================
"""

CATEGORIES = ("academic", "practical", "skills", "networking")
CATEGORY_MAX = {"academic": 25, "practical": 30, "skills": 25, "networking": 20}
TOTAL_MAX = 100
LEVELS = range(1, 8)

# ---- 1. Level 3 per-skill points (PROVISIONAL) ------------------------------
SKILL_POINTS_VERIFIED = False
SKILLS_TO_CHOOSE = 2
SKILL_POINTS = {
    "problem_solving": 5,
    "communication": 5,
    "digital_skills": 4,
    "teamwork": 4,
    "critical_thinking": 4,
    "programming": 4,
    "leadership": 3,
    "research": 3,
}

# ---- 2. Tie-breaking (PROVISIONAL) ------------------------------------------
TIE_BREAK_VERIFIED = False


def rank_key(player, field="total_score"):
    """
    Sort key (ascending = better) for ranking players on `field`.
    PROVISIONAL order: higher `field`, then higher total, then the player who
    reached that result first (earlier last answer), then lowest id.
    """
    return (
        -player[field],
        -player["total_score"],
        player.get("last_answer_at") or "9999",
        player["id"],
    )


# ---- Other levels (unchanged from the existing implementation) ---------------
PATHS = ("academic", "practical", "balanced")

OPPORTUNITY_POINTS = {
    "internship": 6, "student_project": 5, "portfolio": 5,
    "volunteering": 4, "competition": 5, "real_problem": 6,
}
FOLLOWUP_POINTS = {"document": 4, "feedback": 3, "reflect": 2, "nothing": 0}

NET_ACTION_POINTS = {
    "questions": 5, "introduce": 4, "contact": 4,
    "linkedin": 4, "job": 1, "nothing": 0,
}
NET_MESSAGE_POINTS = {"personalized": 5, "generic": 3, "none": 0}

L6_POINTS = {
    "organize": (5, 5, 5, 5),
    "communicate": (4, 3, 3, 5),
    "solve": (3, 4, 5, 3),
    "ignore": (0, 0, 0, 0),
}

L7_ACADEMIC = {"strong": 15, "basic": 8, "weak": 2}
L7_PRACTICAL = {"projects": 10, "some": 6, "none": 1}
L7_SKILLS = {"strong": 5, "developing": 2}
L7_NETWORKING = {"strong": 5, "developing": 2}

# Hard ceiling per level and category, used as a safety net.
LEVEL_CAP = {
    1: (0, 0, 0, 0),
    2: (5, 5, 5, 0),
    3: (0, 0, sum(sorted(SKILL_POINTS.values(), reverse=True)[:SKILLS_TO_CHOOSE]), 0),
    4: (0, 10, 0, 0),
    5: (0, 0, 0, 10),
    6: (5, 5, 5, 5),
    7: (15, 10, 5, 5),
}


class InvalidAnswer(ValueError):
    """Raised when a submitted answer is not valid for the level."""


def _choice(form, name, allowed):
    value = form.get(name)
    if value not in allowed:
        raise InvalidAnswer(f"invalid {name}")
    return value


def score_level(level, form):
    """
    Validate the submitted form for `level` and compute its score.

    Returns (answer_dict, (academic, practical, skills, networking)).
    Raises InvalidAnswer for anything that is not a legitimate answer.
    """
    if level == 1:
        path = _choice(form, "path", PATHS)
        answer, pts = {"path": path}, (0, 0, 0, 0)

    elif level == 2:
        try:
            hours = {k: int(form.get(k, "")) for k in CATEGORIES}
        except (TypeError, ValueError):
            raise InvalidAnswer("hours must be whole numbers")
        if any(h < 0 or h > 5 for h in hours.values()):
            raise InvalidAnswer("each activity must be 0-5 hours")
        if sum(hours.values()) != 15:
            raise InvalidAnswer("total must be 15 hours")
        answer = hours
        # Networking hours carry no points in this level (as originally built).
        pts = (hours["academic"], hours["practical"], hours["skills"], 0)

    elif level == 3:
        selected = form.getlist("skills")
        if len(selected) != SKILLS_TO_CHOOSE or len(set(selected)) != SKILLS_TO_CHOOSE:
            raise InvalidAnswer("choose exactly two different skills")
        if any(s not in SKILL_POINTS for s in selected):
            raise InvalidAnswer("unknown skill")
        selected = sorted(selected)
        answer = {"skills": selected}
        pts = (0, 0, sum(SKILL_POINTS[s] for s in selected), 0)

    elif level == 4:
        opp = _choice(form, "opportunity", OPPORTUNITY_POINTS)
        fol = _choice(form, "followup", FOLLOWUP_POINTS)
        answer = {"opportunity": opp, "followup": fol}
        pts = (0, OPPORTUNITY_POINTS[opp] + FOLLOWUP_POINTS[fol], 0, 0)

    elif level == 5:
        act = _choice(form, "action", NET_ACTION_POINTS)
        msg = _choice(form, "message", NET_MESSAGE_POINTS)
        answer = {"action": act, "message": msg}
        pts = (0, 0, 0, NET_ACTION_POINTS[act] + NET_MESSAGE_POINTS[msg])

    elif level == 6:
        resp = _choice(form, "response", L6_POINTS)
        answer, pts = {"response": resp}, L6_POINTS[resp]

    elif level == 7:
        a = _choice(form, "academic", L7_ACADEMIC)
        p = _choice(form, "practical", L7_PRACTICAL)
        s = _choice(form, "skills", L7_SKILLS)
        n = _choice(form, "networking", L7_NETWORKING)
        answer = {"academic": a, "practical": p, "skills": s, "networking": n}
        pts = (L7_ACADEMIC[a], L7_PRACTICAL[p], L7_SKILLS[s], L7_NETWORKING[n])

    else:
        raise InvalidAnswer("unknown level")

    # Safety net: never exceed the per-level ceiling.
    if any(v < 0 or v > cap for v, cap in zip(pts, LEVEL_CAP[level])):
        raise InvalidAnswer("score outside allowed range")
    return answer, pts


def maximum_possible():
    """Per-category maximum reachable by summing the level ceilings."""
    return tuple(sum(LEVEL_CAP[l][i] for l in LEVELS) for i in range(4))


# ------------------------------------------------------------------- awards
AWARD_FIELDS = (
    ("career_mvp", "total_score"),
    ("project_builder", "practical_score"),
    ("academic_achiever", "academic_score"),
    ("networking_star", "networking_score"),
)


def compute_awards(players):
    """
    players: list of dict-like rows (approved players only) with keys
    id, nickname, total_score, *_score, last_answer_at.

    Returns {award_key: winner_row or None}. A player may win several awards.
    A player needs at least 1 point in the relevant field to win it.
    """
    result = {}
    for key, field in AWARD_FIELDS:
        eligible = [p for p in players if p[field] > 0]
        result[key] = min(eligible, key=lambda p: rank_key(p, field)) if eligible else None
    return result


def leaderboard(players):
    """Players sorted best-first using rank_key on the total score."""
    return sorted(players, key=lambda p: rank_key(p, "total_score"))
