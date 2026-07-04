# 🐉 DragonRise

An AI-powered virtual dragon companion whose growth, appearance, and "voice"
are driven entirely by the user's real daily habits — water, sleep, study,
exercise, mood, and more. Not a checklist app: a companion with memory.

## Architecture

```
dragonrise/
├── frontend/          Next.js 14 + Tailwind + Framer Motion
│   ├── app/            pages: landing, login, signup, dashboard
│   ├── components/     DragonAvatar, StatsPanel, DailyLogForm, JournalFeed
│   └── lib/            Supabase client + typed API helper
├── backend/           FastAPI
│   ├── routers/         /logs, /dragon, /achievements, /journal
│   ├── services/        scoring engine, evolution logic, AI companion (Gemini)
│   ├── models/          pydantic request/response schemas
│   └── db/               Supabase client + auth verification
└── database/
    └── schema.sql       full Postgres schema + RLS policies + achievement seed data
```

## How the core loop works

1. User submits one daily log (`POST /logs`) — water, steps, sleep, study,
   screen time, mood, etc.
2. `services/scoring.py` converts that log into attribute *deltas* (not flat
   points) — each habit touches multiple attributes with diminishing returns,
   and every attribute has a small passive daily drift so neglect is real.
3. `services/evolution.py` checks if accumulated XP *and* attribute health
   both clear the next stage's threshold — a dragon can't evolve on XP alone
   while badly neglected.
4. `services/ai_companion.py` builds a context block (streak, stage, recent
   habits, mood) and asks Gemini to respond **in the dragon's voice**,
   grounded in real facts — this is what avoids generic "good job" replies.
5. Streaks, stat history, and achievements update; the frontend shows the
   dragon's reaction immediately.

## What's real vs. what you must supply

This scaffold is fully wired end-to-end — real scoring math, real evolution
rules, real Supabase queries with row-level security, real Gemini prompt
construction. What I can't do from here:

- **Create your Supabase project** — go to [supabase.com](https://supabase.com),
  create a project, then run `database/schema.sql` in the SQL editor.
- **Get a Gemini API key** — [aistudio.google.com/apikey](https://aistudio.google.com/apikey),
  free tier is enough to test.
- **Fill in both `.env` files** — `backend/.env.example` → `backend/.env`,
  `frontend/.env.local.example` → `frontend/.env.local`.
- **Install dependencies and run it** (below).

## Running it locally

**Backend:**
```bash
cd backend
python -m venv venv && source venv/bin/activate
pip install -r requirements.txt
cp .env.example .env   # then fill in your real keys
uvicorn main:app --reload --port 8000
```

**Frontend:**
```bash
cd frontend
npm install
cp .env.local.example .env.local   # then fill in your real keys
npm run dev
```

Visit `http://localhost:3000`.

## Deploying

- **Frontend:** push to GitHub, import the repo in [Vercel](https://vercel.com),
  set the same env vars there, point `NEXT_PUBLIC_API_BASE_URL` at your deployed backend.
- **Backend:** Vercel doesn't run FastAPI well long-term — use
  [Railway](https://railway.app) or [Render](https://render.com) instead;
  both have simple "deploy from GitHub" flows for a Python app.

## What to build next (feature-by-feature, as originally planned)

1. Replace the placeholder emoji `DragonAvatar` with real illustrated/animated
   art per stage (this is the single highest-impact visual upgrade).
2. Wire `check_and_unlock_achievements()` (in `routers/achievements.py`) into
   the log submission flow in `routers/logs.py` — it's written but not yet called.
3. Add the weekly report generator (Sunday summary) as a scheduled Supabase Edge Function.
4. Add the quests system (daily/weekly suggested goals) — table exists, no endpoints yet.
5. Add push/email notifications for streak reminders.

I deliberately stopped short of building all five of these so you can review
the core loop first — same spirit as the "approve before next feature" plan.
