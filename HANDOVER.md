# Build Your Career — Handover & Operations Guide

A browser-based multiplayer career simulation game built with Flask and SQLite/PostgreSQL for university events.

- Approximately 100 target participants (load testing is required before the event).
- Seven levels.
- Approximately 15 minutes of gameplay.
- Players join using a room-specific QR code or joining link and enter a nickname.
- Players progress independently at their own pace.

---

## 1. Run the Application Locally (Windows / PowerShell)

```powershell
cd Build-Your-Career

# Create a virtual environment if one does not exist
python -m venv venv

# Activate it
.\venv\Scripts\Activate.ps1

# Install dependencies
pip install -r requirements.txt

# Create the local environment file (only once)
Copy-Item .env.example .env

# Edit .env and enter your own configuration
# Then start the application
python app.py
```

Open:

`http://localhost:5000/organizer`

Log in using the configured Organizer password and select **Create New Room**.

### Testing with phones on the same Wi-Fi network

1. Run `ipconfig` in PowerShell.
2. Find the laptop's Wi-Fi IPv4 address.
3. Set `BASE_URL` in `.env`, for example:

   `BASE_URL=http://192.168.1.20:5000`

4. Restart the Flask application.
5. Allow Python through Windows Firewall on the private network if prompted.
6. Scan the room QR code using a phone connected to the same Wi-Fi network.

The QR code must use an address accessible from the phone. `localhost` only refers to the device opening the link.

---

## 2. Configuration

Configuration is provided through environment variables or a local `.env` file.

| Variable | Required | Purpose |
|---|---|---|
| `ORGANIZER_PASSWORD` | Yes | Organizer login password. Use a strong password. |
| `SECRET_KEY` | Yes | Signs Flask sessions. Keep it stable across restarts. |
| `BASE_URL` | Production: Yes | Public HTTPS address used to generate joining links and QR codes. |
| `PRODUCTION` | No | Set to `true` on the production server. |
| `DATABASE_URL` | No | PostgreSQL connection URL. If empty, the application uses SQLite. |
| `DATABASE_PATH` | No | Optional custom SQLite database path. |
| `PORT` | No | Application port; default is 5000. |

Generate a secure session secret with:

```powershell
python -c "import secrets; print(secrets.token_hex(32))"
```

Important:

- Never commit `.env` to GitHub.
- Never publish real passwords or secret keys.
- `.env.example` contains placeholders and is safe to publish.
- Keep the same `SECRET_KEY` across application restarts. Changing it invalidates existing signed sessions.
- Set `PRODUCTION=true` only on the actual HTTPS production server.
- Configure the production `BASE_URL` using the final public HTTPS domain.

---

## 3. Running an Event — Organizer Guide

1. Open `/organizer` and log in.
2. Select **Create New Room**.
3. The application generates a room code, a room-specific QR code, and a joining link.
4. Select **Show QR Full Screen** to display the QR code on the projector.
5. Open **Projector Leaderboard** on the projector display.
6. Participants scan the QR code, select Arabic or English, enter a nickname, and join.
7. Before the game starts, participants wait in the lobby.
8. Select **Start Game** when ready.

### Independent player progression

Players progress independently through the seven levels. A participant does not need to wait for other participants to finish a level.

This is the intended event configuration. The Organizer does not need to advance all players together.

### Late joiners

Participants who request to join after the game has started, including while it is paused, appear under **Pending Requests**.

The Organizer can:

- Accept a request. The accepted participant starts at Level 1 with zero points.
- Reject a request.
- Use **Approve All** if available to accept all pending requests.

Pending participants are excluded from the active leaderboard and game statistics.

New joining requests are not accepted after the game has ended.

### Pause, Resume, and End Game

- **Pause:** Stops answering and progression while preserving existing data. Pending requests can still be reviewed.
- **Resume:** Allows the game to continue.
- **End Game:** Ends the room and prevents further answers, progression, and joining.

When the game ends:

- Players who completed all seven levels are marked Completed.
- Other players are marked Incomplete.
- Incomplete players retain their submitted answers and earned scores.
- Existing records are preserved. Ending the game must not delete player data or results.

### Participant management

The Organizer can review participant activity and completion status.

The dashboard includes participant information such as total participants, active and pending participants, level progress, completion status, and last activity, according to the implemented dashboard features.

The dashboard refreshes periodically while visible.

---

## 4. Player Recovery

The application supports recovery after refresh or reconnection.

- A player who refreshes or reopens the browser can remain signed in using the existing browser session.
- The session cookie is configured for the application's recovery period.
- If a participant changes phones or clears browser data, they need their personal recovery link.
- The personal recovery link is available through the relevant player pages where the application displays **Save your personal link**.
- A nickname alone does not identify a player. Duplicate nicknames are allowed, and each player has a unique ID.
- If a player loses both their browser session and personal recovery link, the Organizer cannot identify their previous player record using the nickname alone. They must join again as a new player.

Participants should save their personal recovery links somewhere safe.

---

## 5. Scoring and Awards

The game's maximum score is 100 points.

| Category | Maximum points |
|---|---:|
| Academic Development | 25 |
| Practical Experience | 30 |
| Skills Development | 25 |
| Networking & Teamwork | 20 |
| **Total** | **100** |

Scoring must be calculated and validated on the server.

The application must:

- Validate submitted answers.
- Prevent duplicate submissions from earning points twice.
- Reject invalid choices.
- Enforce category and overall score limits.
- Save answers and scores after valid submissions.
- Never trust scores submitted by the player's browser.

### Level 3 — Skill scoring

The original Developer Specification lists eight available skills:

- Communication
- Programming
- Problem-solving
- Leadership
- Research
- Critical thinking
- Teamwork
- Digital skills

Level 3 has a maximum of 10 Skills Development points.

**Important specification limitation:** The original PDF does not provide the numerical score assigned to each individual skill. The actual per-skill values must therefore be documented as implementation-defined values, not as values specified by the PDF.

The scoring implementation must ensure that the Level 3 maximum remains 10 points and that all players receive the same options and selection limit.

### Award eligibility

For the event's award rules:

1. A player must have completed all seven levels.
2. A player must have earned more than zero points in the award's main category.
3. A player may win more than one award.
4. If a tie remains after applying the relevant tie-break rules, the award must be shared.

### Award tie-breaking rules

The following rules are specified in the original Developer Specification:

| Award | Primary ranking | Secondary ranking | Final tie-break |
|---|---|---|---|
| Career MVP | Highest overall score | Highest Skills score | Earliest final submission |
| Project Builder | Highest Practical Experience score | Highest Skills score | Shared award if still tied |
| Academic Achiever | Highest Academic Development score | Highest Skills score | Shared award if still tied |
| Networking Star | Highest Networking & Teamwork score | Highest Skills score | Shared award if still tied |

For Project Builder, Academic Achiever, and Networking Star, the PDF does not specify another tie-break after the Skills score. A remaining tie must therefore produce a shared award.

The Career MVP rule uses the earliest final submission as its final tie-break.

**Implementation verification required:** The award rules above describe the intended behavior. The current `scoring.py` implementation and the result/leaderboard routes must be checked and corrected to ensure that they actually implement completed-player eligibility, positive category scores, award-specific tie-breaks, and shared awards. Do not assume that updating this guide fixes the application code.

---

## 6. Career Reality Check

After a participant completes all seven levels, the application should provide a personalized Career Reality Check.

The report should be based on the participant's actual answers and scores and include:

- Four category scores.
- Strengths.
- Areas needing improvement.
- Exactly three practical next steps.

The report must be deterministic and should not make unsupported personality assumptions.

Only the relevant player should be able to view their own report. The report should remain available after refresh, reconnection, and application restart.

Incomplete players must not receive a completed Career Reality Check.

---

## 7. Database, Backups, and Restore

The application supports SQLite and PostgreSQL.

Database schema changes are intended to be applied safely without deleting existing rooms, players, answers, or scores.

### SQLite

The default database path is:

`database/game.db`

When a migration requires a backup, the application creates a timestamped database backup before applying the migration.

Example:

`database/game-backup-YYYYMMDD-HHMMSS.db`

To back up SQLite manually:

1. Stop the application.
2. Copy `database/game.db` to a safe backup location.
3. If present, also preserve the associated WAL file when performing a file-level backup.

For a consistent backup while the application is running, use SQLite's backup API rather than copying an actively changing database file.

To restore:

1. Stop the application.
2. Preserve the current database separately.
3. Restore the selected backup to the configured database path.
4. Start the application and verify the data.

### PostgreSQL

A PostgreSQL backup can be created with:

```bash
pg_dump "$DATABASE_URL" -Fc -f backup.dump
```

Restore with:

```bash
pg_restore --clean --no-owner -d "$DATABASE_URL" backup.dump
```

Use a verified backup before performing a restore. A restore can replace existing database contents.

### Important database precautions

- Never commit database files or backups to a public GitHub repository.
- Confirm that production backups are enabled or arrange regular manual backups.
- Verify the actual backup and restore procedure before the event.
- PostgreSQL support must be rehearsed against the actual production database before the live event.
- Do not reset or delete the database when updating application code.

---

## 8. Ownership Transfer

The final application should be independently manageable by the new owner.

The new owner should:

1. Use their own GitHub account and repository.
2. Own the hosting and database accounts.
3. Configure their own Organizer password and production secret.
4. Set the production environment variables in the hosting dashboard.
5. Keep production credentials private.
6. Verify the application and database using their own accounts.
7. Maintain backups and access to the production environment.

Recommended production environment variables:

```env
ORGANIZER_PASSWORD=<owner's strong password>
SECRET_KEY=<new secure random secret>
PRODUCTION=true
BASE_URL=https://your-real-domain.example
DATABASE_URL=<production PostgreSQL connection URL>
```

Example Linux start command:

```bash
gunicorn app:app --workers 2 --threads 4 --timeout 60
```

The database initialization and migration procedure must be verified for the selected hosting platform before the first production launch.

The new owner should receive:

- Source code and GitHub repository access.
- `HANDOVER.md`.
- Setup and deployment instructions.
- Environment variable instructions.
- Database backup and restore instructions.
- Organizer operation instructions.
- Troubleshooting guidance.

The application must not depend on the original developer's laptop, local database, or personal hosting accounts.

---

## 9. Hosting and Deployment

The application is a server-rendered Flask application. It requires a backend service capable of running Flask and connecting to a persistent database.

A static frontend host alone is not sufficient to run the existing application unchanged.

### Possible hosting architecture

A possible architecture is:

- Flask application hosted on an always-on web service.
- PostgreSQL hosted on a managed database service.
- HTTPS public domain configured through the hosting provider.
- Production secrets configured through the hosting dashboard.

Potential providers include Render, Railway, Fly.io, Vercel Functions, and Supabase PostgreSQL.

The best option must be selected after checking current pricing, free-tier restrictions, database limits, connection limits, backup policies, and deployment requirements.

**Do not rely on historical pricing or free-tier information.** Provider plans and limits change. Verify them before selecting a plan.

### Important production considerations

- Avoid hosting the live event on a service that sleeps or loses its local disk.
- Do not rely on SQLite on an ephemeral hosting filesystem.
- Use a suitable PostgreSQL connection method and connection pool configuration where required.
- Keep the Flask service available during the event.
- Take a database backup before and after the event.
- Supabase Realtime is not required unless the application is changed to depend on it. The current application uses periodic polling for updates.

### Load testing

The target is approximately 100 simultaneous participants.

This is a target, not a confirmed capacity.

Before the live event:

1. Deploy to the selected production-like environment.
2. Run the load test against the deployed application.
3. Check response times, errors, database connections, and score correctness.
4. Repeat with real phones on mobile data.
5. Fix bottlenecks and retest.

Example load-test command:

```bash
python tests/load_test.py https://your-site.example <organizer-password> 100
```

Do not claim that the application supports 100 simultaneous players until the deployed environment has passed an appropriate load test.

---

## 10. Tests

The project includes automated tests under the `tests/` directory.

Run the game tests using:

```bash
python tests/test_game.py
```

The load test requires a running application:

```bash
python tests/load_test.py http://127.0.0.1:5000 <organizer-password> 100
```

The load test should be used against a test environment or a controlled production-like deployment, not casually against a live event.

### Testing requirements before launch

Verify:

- Player joining and room isolation.
- QR code and joining-link behavior.
- Pending request approval and rejection.
- Independent progression through all seven levels.
- Answer validation and duplicate submission protection.
- Correct category and overall scoring.
- Award eligibility and tie-breaking.
- Shared awards when a tie remains.
- Career Reality Check generation and privacy.
- Player recovery after refresh and reconnection.
- Organizer login persistence after restart.
- Pause, Resume, and End Game behavior.
- Completed and incomplete player results.
- Database persistence after application restart.
- PostgreSQL behavior on the actual selected database.
- Load handling for approximately 100 participants.

A successful local test does not replace production load testing.

---

## 11. Troubleshooting

| Symptom | Possible fix |
|---|---|
| `Configuration error: ORGANIZER_PASSWORD` | Create `.env` from `.env.example` and configure the required values. |
| Organizer is logged out after restart | Verify that `SECRET_KEY` remains unchanged. |
| QR opens on laptop but not phones | Check `BASE_URL`, use the laptop's Wi-Fi IP, and check the firewall. |
| Players see "Waiting for approval" | Review Pending Requests in the Organizer Dashboard. |
| Database is locked (SQLite) | Close other applications accessing the database and avoid concurrent file-level operations. |
| Wrong or old QR code | Verify that the Organizer Dashboard is showing the intended room. |
| Player cannot recover their previous identity | Ask whether they saved their personal recovery link. A nickname alone cannot identify the old player record. |
| PostgreSQL connection fails | Check the connection URL, credentials, network access, and provider connection limits. |

---

## 12. Known Limitations and Verification Status

The following points must be considered before the live event:

- A player who loses both their browser session and personal recovery link cannot reclaim their previous identity using only their nickname.
- Organizer and projector interfaces may have language limitations depending on the implemented templates.
- PostgreSQL support must be tested against a real PostgreSQL server.
- Per-skill Level 3 numerical values are not specified in the original Developer Specification and must be documented according to the implemented scoring design.
- Award code must be verified against the exact rules in Section 5.
- The target of approximately 100 participants has not been established until load testing is completed on the selected deployment environment.
- Hosting plans, pricing, free-tier limits, and backup policies must be rechecked before deployment.

**Final rule:** Preserve the existing database and player records during updates. Back up before migrations or deployment changes, test changes before the event, and never claim a feature or capacity has been verified unless it has actually been tested.
