"""
Simulates N players over real HTTP against a RUNNING server (not the test client).
Usage: python tests/load_test.py http://127.0.0.1:5055 ORGANIZER_PASSWORD [players=100]
Each player: scan link -> join -> poll waiting -> play 7 levels at their own pace
(with random think time and periodic status polls) -> open results.
"""
import sys, time, random, threading, re, statistics, requests
base, pw = sys.argv[1], sys.argv[2]
N = int(sys.argv[3]) if len(sys.argv) > 3 else 100
org = requests.Session(); org.post(base + "/organizer", data={"password": pw})
room_id = org.post(base + "/organizer/create-room", headers={"X-Requested-With": "fetch"}).json()["room_id"]
join = org.get(f"{base}/organizer/api/state?room_id={room_id}").json()["join_url"].rsplit("/j/", 1)[1]
ANS = {1: {"path": "balanced"}, 2: {"academic": 5, "practical": 5, "skills": 5, "networking": 0},
       3: {"skills": ["communication", "problem_solving"]}, 4: {"opportunity": "internship", "followup": "document"},
       5: {"action": "questions", "message": "personalized"}, 6: {"response": "organize"},
       7: {"academic": "strong", "practical": "projects", "skills": "strong", "networking": "strong"}}
EP = {1: "/submit-level-1", 2: "/submit-level-2", 6: "/submit-final-level/6", 7: "/submit-final-level/7"}
lat, errors, done = [], [], []
lock = threading.Lock(); started = threading.Event()

def timed(sess, method, url, **kw):
    t = time.perf_counter()
    try:
        r = getattr(sess, method)(url, timeout=30, **kw)
    except Exception as e:
        with lock: errors.append(f"{method} {url}: {e}")
        return None
    with lock: lat.append(time.perf_counter() - t)
    if r.status_code >= 500:
        with lock: errors.append(f"{r.status_code} {url}")
    return r

def player(i):
    s = requests.Session(); rnd = random.Random(i)
    timed(s, "get", f"{base}/j/{join}?lang={'ar' if i % 2 else 'en'}")
    timed(s, "post", f"{base}/j/{join}", data={"nickname": f"P{i%7}", "nonce": f"n{i}", "lang": "en"})
    while not started.is_set():
        timed(s, "get", base + "/check-game-status"); time.sleep(rnd.uniform(1, 2))
    for lv in range(1, 8):
        time.sleep(rnd.uniform(0.2, 1.5))
        timed(s, "get", f"{base}/level/{lv}")
        timed(s, "post", base + EP.get(lv, f"/submit-level/{lv}"), data=ANS[lv])
        timed(s, "get", f"{base}/feedback/{lv}")
        timed(s, "get", base + "/check-game-status")
    r = timed(s, "get", base + "/results")
    with lock: done.append(bool(r is not None and r.status_code == 200 and b"100 / 100" in r.content))

threads = [threading.Thread(target=player, args=(i,)) for i in range(N)]
t0 = time.time()
for t in threads: t.start()
time.sleep(4)
# organizer dashboard polling while players join
for _ in range(3): timed(org, "get", f"{base}/organizer/api/state?room_id={room_id}")
org.post(base + "/organizer/start-game", data={"room_id": room_id}); started.set()
stop = threading.Event()
def dash():
    while not stop.is_set():
        timed(org, "get", f"{base}/organizer/api/state?room_id={room_id}"); timed(requests, "get", f"{base}/projector/{room_id}/data"); time.sleep(2)
threading.Thread(target=dash, daemon=True).start()
for t in threads: t.join()
stop.set(); dur = time.time() - t0
st = org.get(f"{base}/organizer/api/state?room_id={room_id}").json()
lat.sort(); p = lambda q: lat[int(len(lat) * q) - 1] * 1000
print(f"players={N} duration={dur:.1f}s requests={len(lat)} errors={len(errors)}")
print(f"latency ms: median={statistics.median(lat)*1000:.0f} p95={p(.95):.0f} p99={p(.99):.0f} max={lat[-1]*1000:.0f}")
print(f"players reaching 7/7 with 100 points + results page OK: {sum(done)}/{N}")
print("dashboard:", st["stats"], "| scores all 100:", all(x["total"] == 100 for x in st["players"]), "| levels_done all 7:", all(x["levels_done"] == 7 for x in st["players"]))
for e in errors[:5]: print("ERR", e)
