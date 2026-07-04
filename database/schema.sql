-- ============================================================
-- DragonRise Database Schema (Supabase / PostgreSQL)
-- Run this in the Supabase SQL editor after creating your project.
-- Relies on Supabase Auth's built-in `auth.users` table for accounts.
-- ============================================================

-- ---------- DRAGONS ----------
create table dragons (
  id uuid primary key default gen_random_uuid(),
  user_id uuid references auth.users(id) on delete cascade unique not null,
  name text not null default 'Hatchling',
  stage text not null default 'egg', -- egg, baby, teen, adult, ancient, legendary, celestial
  xp integer not null default 0,

  -- attributes, each 0-100
  health integer not null default 50,
  energy integer not null default 50,
  strength integer not null default 30,
  stamina integer not null default 30,
  intelligence integer not null default 30,
  discipline integer not null default 30,
  magic integer not null default 20,
  happiness integer not null default 60,
  friendship integer not null default 40,
  confidence integer not null default 30,

  created_at timestamptz not null default now(),
  updated_at timestamptz not null default now()
);

-- ---------- DAILY LOGS ----------
create table daily_logs (
  id uuid primary key default gen_random_uuid(),
  user_id uuid references auth.users(id) on delete cascade not null,
  log_date date not null default current_date,

  water_glasses integer default 0,
  steps integer default 0,
  sleep_hours numeric(4,1) default 0,
  sleep_time time,
  wake_time time,
  screen_time_hours numeric(4,1) default 0,
  medication_taken boolean default false,

  study_hours numeric(4,1) default 0,
  distracted_hours numeric(4,1) default 0,
  coding_hours numeric(4,1) default 0,
  reading_minutes integer default 0,

  healthy_meals integer default 0,
  junk_food_servings integer default 0,

  mood text, -- e.g. 'great' | 'good' | 'okay' | 'low' | 'rough'
  notes text,

  created_at timestamptz not null default now(),
  unique(user_id, log_date)
);

-- ---------- DRAGON STAT HISTORY (for weekly reports/graphs) ----------
create table dragon_stats_history (
  id uuid primary key default gen_random_uuid(),
  user_id uuid references auth.users(id) on delete cascade not null,
  log_date date not null,
  health integer, energy integer, strength integer, stamina integer,
  intelligence integer, discipline integer, magic integer,
  happiness integer, friendship integer, confidence integer,
  xp_gained integer default 0,
  created_at timestamptz not null default now(),
  unique(user_id, log_date)
);

-- ---------- STREAKS ----------
create table streaks (
  user_id uuid references auth.users(id) on delete cascade primary key,
  water_streak integer default 0,
  sleep_streak integer default 0,
  study_streak integer default 0,
  healthy_food_streak integer default 0,
  exercise_streak integer default 0,
  overall_streak integer default 0,
  longest_overall_streak integer default 0,
  last_log_date date,
  updated_at timestamptz not null default now()
);

-- ---------- ACHIEVEMENTS (catalog) ----------
create table achievements (
  id uuid primary key default gen_random_uuid(),
  code text unique not null, -- e.g. 'water_7_day'
  title text not null,
  description text,
  unlock_reward text, -- e.g. 'skin:frost', 'title:the_disciplined'
  icon text
);

-- ---------- USER ACHIEVEMENTS (unlocked) ----------
create table user_achievements (
  id uuid primary key default gen_random_uuid(),
  user_id uuid references auth.users(id) on delete cascade not null,
  achievement_id uuid references achievements(id) on delete cascade not null,
  unlocked_at timestamptz not null default now(),
  unique(user_id, achievement_id)
);

-- ---------- JOURNAL (AI-generated daily entries) ----------
create table journal_entries (
  id uuid primary key default gen_random_uuid(),
  user_id uuid references auth.users(id) on delete cascade not null,
  log_date date not null,
  content text not null,
  mood_tag text,
  created_at timestamptz not null default now(),
  unique(user_id, log_date)
);

-- ---------- QUESTS (daily/weekly suggested goals) ----------
create table quests (
  id uuid primary key default gen_random_uuid(),
  user_id uuid references auth.users(id) on delete cascade not null,
  title text not null,
  description text,
  quest_type text default 'daily', -- daily | weekly
  target_metric text, -- e.g. 'water_glasses'
  target_value numeric,
  progress numeric default 0,
  completed boolean default false,
  created_at timestamptz not null default now(),
  expires_at timestamptz
);

-- ---------- INVENTORY (cosmetic unlocks) ----------
create table inventory (
  id uuid primary key default gen_random_uuid(),
  user_id uuid references auth.users(id) on delete cascade not null,
  item_code text not null, -- e.g. 'skin:frost', 'title:the_disciplined'
  item_type text not null, -- 'skin' | 'title' | 'decoration' | 'ability'
  equipped boolean default false,
  acquired_at timestamptz not null default now()
);

-- ---------- FRIENDSHIP HISTORY (for the "remembers you" AI memory) ----------
create table friendship_history (
  id uuid primary key default gen_random_uuid(),
  user_id uuid references auth.users(id) on delete cascade not null,
  event_type text not null, -- 'milestone' | 'comeback' | 'neglect' | 'achievement'
  summary text not null, -- short fact the AI can recall later, e.g. "hit a 20-day water streak"
  created_at timestamptz not null default now()
);

-- ============================================================
-- ROW LEVEL SECURITY
-- Every table is scoped strictly to auth.uid() = user_id
-- ============================================================
alter table dragons enable row level security;
alter table daily_logs enable row level security;
alter table dragon_stats_history enable row level security;
alter table streaks enable row level security;
alter table user_achievements enable row level security;
alter table journal_entries enable row level security;
alter table quests enable row level security;
alter table inventory enable row level security;
alter table friendship_history enable row level security;

create policy "own dragon" on dragons for all using (auth.uid() = user_id);
create policy "own logs" on daily_logs for all using (auth.uid() = user_id);
create policy "own stats history" on dragon_stats_history for all using (auth.uid() = user_id);
create policy "own streaks" on streaks for all using (auth.uid() = user_id);
create policy "own achievements" on user_achievements for all using (auth.uid() = user_id);
create policy "own journal" on journal_entries for all using (auth.uid() = user_id);
create policy "own quests" on quests for all using (auth.uid() = user_id);
create policy "own inventory" on inventory for all using (auth.uid() = user_id);
create policy "own friendship history" on friendship_history for all using (auth.uid() = user_id);

-- achievements catalog is public read-only
alter table achievements enable row level security;
create policy "public read achievements" on achievements for select using (true);

-- ============================================================
-- SEED: starter achievement catalog
-- ============================================================
insert into achievements (code, title, description, unlock_reward, icon) values
('water_7_day', 'Hydration Habit', 'Hit your water goal for 7 days straight', 'title:well_watered', '💧'),
('study_100_hours', 'Scholar', 'Study for a cumulative 100 hours', 'skin:arcane', '📚'),
('sleep_10_before_11', 'Early Rest', 'Sleep before 11 PM for 10 days', 'ability:dream_flight', '🌙'),
('steps_100000', 'Wanderer', 'Walk 100,000 total steps', 'title:the_wanderer', '👣'),
('reading_10_books', 'Bookworm', 'Log 10 books worth of reading time', 'skin:tome_scales', '📖'),
('logs_365', 'Unbroken Bond', 'Complete 365 daily logs', 'skin:celestial', '🐉');
