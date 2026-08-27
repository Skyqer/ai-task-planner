# 🤖 AI Task Planner — Telegram Bot

> Personal AI task planner in Telegram with voice input, intelligent scheduling, automatic descriptions, and weather forecast.

Send the bot a text or voice message — it will extract tasks, generate descriptions, set priorities, build a daily schedule, and remind you of deadlines on time. All business logic (priorities, deadlines, dependencies) works deterministically — the LLM is used only for natural language understanding.

---

## ✨ Features

### 🧠 AI Core (Natural Language Understanding)
- **Natural language understanding** — write however you like: *"Submit math assignment tomorrow by 16:00"*, *"Need to buy milk"* — the bot will extract the task, deadline, priority, and category itself.
- **Auto-generated task descriptions** — if you don't provide a description, the AI will generate a concise 1–2 sentence description based on context. If you describe the task, that description is used as-is.
- **Three LLM providers to choose from**: Google AI Studio (Gemini — **recommended**, fastest), OpenRouter (cloud, dozens of models), or Ollama (local, full privacy).
- **Structured JSON output** — LLM returns a strictly typed response parsed via Pydantic schemas. Robust parsing handles `<thought>` blocks and markdown fences that some models emit.
- **Contextual memory** — the bot remembers previous messages and automatically compresses history to avoid overloading the context window. Three-tier architecture: recent messages → summarized context → active tasks.
- **Two operational modes** — `task_input` (adding/editing tasks) and `morning_brief` (daily plan with weather and priorities) — detected automatically from user input.

### 🎙 Voice Input (Whisper STT)
- **Voice recognition** via [faster-whisper](https://github.com/SYSTRAN/faster-whisper) — an optimized CTranslate2 implementation of the OpenAI Whisper model.
- Automatic language detection (Russian, Ukrainian, English).
- If recognition confidence is low, the bot asks for confirmation with inline buttons before processing.
- **Lazy model loading** — the Whisper model is loaded only on the first voice message, not at startup.
- **Auto-unload** — model is evicted from RAM after configurable idle timeout (`WHISPER_UNLOAD_SECONDS`, default 120s) to free memory. Set to `0` to keep model loaded permanently.
- **Memory tracking** — detailed logging of RAM usage during model loading, inference, and unloading. Peak memory tracker runs on a background thread.
- **Toggleable** — disable voice entirely via `WHISPER_ENABLED=false` to skip loading the Whisper dependency.

### 📋 Task Management
- **CRUD** — create, view, complete, cancel, delete tasks.
- **Task descriptions** — every task has a description (max 250 words). The AI auto-generates one if you don't provide it.
- **Edit descriptions** — use `/describe <number> <text>` to add or update a task's description at any time.
- **Inline buttons** — ✅ Complete / 🗑 Delete right under the task list.
- **Task categories**: `study`, `home`, `health`, `errand`, `sport`, `work`, `other`.
- **Priorities 1–5** with color indication (⚪🟢🟡🟠🔴).
- **Deadlines** (hard / soft) and **fixed time** for strict events.
- **Soft delete** — tasks are not erased from the DB but marked as deleted.

### 🔄 Recurring Tasks
- Patterns: `daily`, `workdays`, `weekly:mon,wed,fri`, `monthly:15`.
- Automatic creation of instances on schedule (APScheduler).
- Management via `/recurring` with inline buttons.

### 📅 Intelligent Scheduling (Timeline Engine)
- **Hard constraints** — sleep, school/work, focus, etc. The bot knows when you are unavailable and doesn't schedule tasks during blocked time.
- **Voice management of constraints** — say *"I no longer go to school"* or *"I sleep from 12 to 9"*, and the bot will update the schedule. The LLM returns `deleted_constraints` / `added_constraints` in JSON, and the planner applies them deterministically.
- **Free windows** — automatic calculation of available time visualized with the `/timeline` command.
- **Energy profile** — accounting for biological rhythms (early bird / night owl). Important tasks are placed during peak activity hours. Customizable per-user profile with hourly energy levels (1–5).
- **Greedy placement algorithm** — tasks are placed in free windows considering priority, duration, and energy.

### ⚡ Smart Priority Engine
- **Deterministic rules** (without LLM):
  - Fixed time today → minimum priority 4
  - Deadline in the next 2 hours → priority 5
  - Deadline today → 4–5
  - Keywords like "urgent", "must" → priority boost
- **Conflict detection** — if two tasks overlap in time, the bot will warn you.
- **Auto-detection of overdue tasks** — tasks with expired deadlines are marked as overdue.

### 🔗 Task Dependencies
- Creating chains: *"Task B depends on Task A"*.
- **Cycle protection** — DFS graph traversal prevents impossible loops.
- **Completion blocking** — a task cannot be marked as completed until its dependencies are finished.

### 🌦 Weather Integration
- **OpenWeatherMap API** — up-to-date forecast with caching (30 min TTL).
- **Morning brief** — temperature, precipitation, wind upon requesting the daily plan.
- **Weather-sensitive tasks** — if a task is marked as `weather_sensitive` (running, walking) and the forecast predicts rain, the bot will warn and suggest rescheduling.

### 📊 Statistics and Analytics
- Command `/stats` — complete summary:
  - ✅ Completed / ❌ Cancelled / ⏳ Overdue
  - 🔥 Streak (consecutive days with completed tasks)
  - ⏱ Average time per task
  - 🗂 Breakdown by categories
- Filtering: `today`, `week`, `month`, `all_time`.
- Command `/stats sys` — system diagnostics: uptime, RAM usage, user count, task count, Whisper status.

### ⏰ Reminders and Automation
- Automatic reminder creation 2 hours before a deadline / fixed time.
- Inline button **"✅ Got it"** for acknowledgment.
- **Smart reminder suppression** — reminders are automatically skipped and acknowledged if the task was already completed, cancelled, or deleted.
- **Deduplication** — reminders are marked as sent in the DB *before* delivery, preventing duplicate Telegram messages even if multiple scheduler ticks overlap.
- **Retry with cooldown** — non-acknowledged reminders are resent every 30 minutes.
- Background jobs (APScheduler):
  - Checking upcoming deadlines (every 15 min)
  - Sending pending reminders (every minute)
  - Creating recurring task instances (every hour)
  - Accountability nudge check-ins (every 30 min)
  - Task rescheduling suggestions (every 2 hours)
  - Old messages cleanup (daily at 03:00)

### 🔀 Auto-Rescheduling
- `ReschedulerService` analyzes the schedule and suggests rescheduling overdue tasks to the nearest free window (today or tomorrow).
- The suggestion is sent to Telegram with buttons **"✅ Agree"** / **"❌ Leave as is"**.
- Greedy algorithm maps overdue tasks to available free windows considering estimated duration.

### 🔐 Authentication & Guest Access
- **Telegram WebApp authentication** — HMAC-SHA256 signature verification of Telegram `initData` with configurable expiration.
- **Guest mode** — anonymous users get a guest account (negative ID + `guest_token`) and can use the app without a Telegram account.
- **Account merging** — when a guest later authenticates via Telegram, all their tasks are seamlessly transferred to the Telegram account.
- **JWT Bearer tokens** — all REST API endpoints (except auth and public feeds) require `Authorization: Bearer <token>`.

### 📆 Calendar Sync (iCal)
- **iCalendar (RFC 5545)** feed generation — subscribe from Google Calendar, Apple Calendar, or any compatible client.
- Each user gets a unique calendar URL via `calendar_token` (auto-generated, URL-safe).
- Events include `VALARM` (2-hour pre-notification) for upcoming tasks.

### 🔔 Accountability Nudges
- Periodic focus check-in messages sent via Telegram (10:00–20:00) based on user `nudge_frequency` setting.
- Inline response options: ✅ Done, ⏳ In Progress (+15 min), 😬 Procrastinating.
- On procrastination: LLM-generated motivational/ironic messages + task decomposition suggestion.
- Configurable per user: toggle on/off, set frequency (hours between nudges).

### 🌐 Internationalization (i18n)
- Bot language switching via `/lang` command (Russian 🇷🇺 / English 🇬🇧).
- Language preference stored per user in the database.
- Translation helper with fallback to Russian for missing keys.
- Urgency keyword detection in both languages.

### 🖥 Web Application (Telegram MiniApp)
- **Single Page Application** served at `/` via FastAPI static mount.
- Three views: **Dashboard** (timeline + task list), **Kanban Board** (drag-and-drop), **Settings**.
- Voice recording with AI processing simulation (5-second pipeline animation).
- Focus Guard (accountability modal) with motivational quotes pool.
- Dark theme with professional design (zinc/indigo palette, Inter + JetBrains Mono fonts).
- Responsive: mobile (390×844 iPhone frame) and desktop (full-width) layouts.
- **Frontend prototype** available in `web_preview/` — standalone version with `localStorage` persistence, no backend dependency.

### 🚨 Error Notifications
- **Telegram Error Handler** — all `ERROR` and `CRITICAL` log events are forwarded to an admin chat in Telegram.
- **Deduplication** — identical errors are suppressed for 5 minutes to prevent notification storms.
- **Rate limiting** — maximum 10 messages per minute to the admin chat.
- **Formatted reports** — each error message includes module, function, error text, truncated traceback, and timestamp.
- Configured via `TELEGRAM_ADMIN_CHAT_ID` in `.env`.

### 📝 Structured Logging
- Clean, compact log format with timestamps and level labels.
- **LoggingMiddleware** logs every incoming message/voice/button press with username, content preview, and end-to-end processing time in milliseconds.
- Noisy third-party logs (APScheduler, aiogram.event, httpx, watchfiles) are silenced so only meaningful events appear.

---

## 🏗 Architecture

```
┌─────────────────────────────────────────────────────────┐
│                    Transport Layer                       │
│  ┌─────────────────┐        ┌────────────────────────┐  │
│  │   Telegram Bot   │        │     REST API (FastAPI)  │  │
│  │  (aiogram 3.x)   │        │  /api/v1/auth          │  │
│  │  polling/webhook  │        │  /api/v1/tasks         │  │
│  └────────┬─────────┘        │  /api/v1/timeline      │  │
│           │                   │  /api/v1/voice         │  │
│           │                   │  /api/v1/calendar      │  │
│           │                   └──────────┬─────────────┘  │
│           │  LoggingMiddleware            │                │
│           │  DatabaseMiddleware           │                │
│           │  DependencyMiddleware         │                │
│           └──────────┬───────────────────┘                │
│                      ▼                                    │
│  ┌───────────────────────────────────────────────────┐   │
│  │              Core Planner (Orchestrator)           │   │
│  │  LLM → Parse → PriorityEngine → Save → Respond    │   │
│  └──────────────────────┬────────────────────────────┘   │
│                          │                                │
│  ┌───────────┬───────────┼───────────┬──────────────┐    │
│  ▼           ▼           ▼           ▼              ▼    │
│ Memory   Timeline   Constraints  Weather   Statistics    │
│ Manager   Engine     Service     Service    Service       │
│                                                           │
│  ┌──────────┬──────────┬──────────┬──────────────────┐   │
│  ▼          ▼          ▼          ▼                   ▼   │
│ Energy   Dependency  Rescheduler  Routine   Scheduler    │
│ Service   Service     Service    Learner    Service       │
│                                                           │
│  ┌──────────────────────────────────────────────────┐    │
│  ▼          ▼            ▼            ▼              ▼    │
│ Auth     Calendar     Nudge       Voice (Whisper)   i18n  │
│ Service   Service     Service     (lazy + unload)         │
│                                                           │
│  ┌──────────────────────────────────────────────────┐    │
│  ▼                                                   ▼    │
│ Error Notifier              Static SPA Frontend           │
│ (TelegramErrorHandler)      (Dashboard/Kanban/Settings)   │
└──────────────────────┬──────────────────────────────────┘
                       ▼
              ┌─────────────────┐
              │   PostgreSQL    │
              │  (SQLAlchemy    │
              │   + asyncpg)    │
              └─────────────────┘
```

**Key Principles:**
- **LLM is strictly for NLU.** All business logic (priorities, deadlines, conflicts, dependencies) is deterministic.
- **Layer Separation.** Transport knows nothing about Storage. Core Services know nothing about Telegram.
- **Dependency Injection.** Uses `aiogram.BaseMiddleware` (`LoggingMiddleware`, `DependencyMiddleware`, `DatabaseMiddleware`) for safely injecting services and DB sessions into handlers without global variables.
- **Dual start mode.** `uv run python main.py` starts FastAPI + Telegram polling + APScheduler in one process (with `--reload`). `bot_polling.py` is a lightweight alternative for standalone bot-only mode.
- **Webhook support.** Set `BOT_MODE=webhook` and `WEBHOOK_URL` to use Telegram webhooks instead of long-polling.

---

## 📂 Project Structure

```
.
├── main.py                          # Entry point (uvicorn + reload)
├── bot_polling.py                   # Standalone polling script (alternative)
├── create_db.py                     # Utility: drop + recreate all DB tables
├── app/
│   ├── main.py                      # FastAPI app + lifespan (DI, middleware, scheduler)
│   ├── config.py                    # pydantic-settings config (.env)
│   ├── db/
│   │   ├── engine.py                # SQLAlchemy async engine (PostgreSQL / SQLite)
│   │   └── repository.py           # All DB CRUD operations (429 lines)
│   ├── llm/
│   │   ├── base.py                  # Abstract BaseLLMProvider + robust JSON parser
│   │   ├── google.py                # Google AI Studio (Gemini, OpenAI-compatible)
│   │   ├── openrouter.py            # OpenRouter (OpenAI-compatible API)
│   │   ├── ollama.py                # Ollama (local LLM)
│   │   ├── factory.py               # Provider factory
│   │   └── prompts.py               # System prompts for LLM (NLU + procrastination)
│   ├── models/
│   │   ├── base.py                  # DeclarativeBase, UUIDMixin, TimestampMixin
│   │   ├── task.py                  # TaskORM, RecurrenceORM, TaskType, TaskStatus
│   │   ├── user.py                  # UserORM (guest, calendar, nudge, language)
│   │   ├── message.py              # MessageORM, MemorySummaryORM
│   │   ├── constraint.py           # UserConstraintORM, ConstraintType
│   │   ├── dependency.py           # TaskDependencyORM (DAG edges)
│   │   ├── reminder.py             # ReminderORM, ReminderStatus
│   │   └── routine.py              # TaskCompletionLogORM
│   ├── schemas/                     # Pydantic models (I/O validation)
│   │   ├── planner.py              # PlannerResponseSchema (main LLM output)
│   │   ├── task.py                 # TaskSchema, DeadlineSchema, FixedTimeSchema
│   │   ├── constraint.py           # UserConstraintSchema, TimeBlock
│   │   ├── timeline.py             # DayTimelineSchema
│   │   ├── rescheduler.py          # RescheduleSuggestion
│   │   ├── statistics.py           # StatsSchema
│   │   ├── weather.py              # WeatherData
│   │   ├── voice.py                # TranscriptionResult
│   │   └── reminder.py             # ReminderSchema
│   ├── services/
│   │   ├── auth.py                  # Telegram HMAC auth + JWT + guest merge
│   │   ├── calendar.py              # iCalendar RFC 5545 feed generation
│   │   ├── planner.py              # CorePlanner — main orchestrator
│   │   ├── priority.py             # PriorityEngine (deterministic rules)
│   │   ├── timeline.py             # TimelineEngine (daily schedule builder)
│   │   ├── constraints.py          # Constraint management + free windows
│   │   ├── dependencies.py         # Task dependencies + DFS cycle detection
│   │   ├── energy.py               # Biorhythms / energy profile
│   │   ├── weather.py              # OpenWeatherMap with 30-min cache
│   │   ├── voice.py                # Whisper STT (lazy load + auto-unload)
│   │   ├── memory.py               # Context memory (3-tier + summarization)
│   │   ├── nudge.py                 # Accountability focus check-ins
│   │   ├── scheduler.py            # APScheduler (background jobs)
│   │   ├── reminder.py             # Reminder scheduling per task
│   │   ├── statistics.py           # Analytics and metrics
│   │   ├── rescheduler.py          # Auto-rescheduling overdue tasks
│   │   └── routine.py              # Routine learning (preferred times)
│   ├── utils/
│   │   ├── i18n.py                  # Translation dictionary + locale helper (ru/en)
│   │   ├── time_parser.py          # Safe time string parsing (regex)
│   │   └── timezone.py             # Timezone helpers (ZoneInfo + now_local)
│   └── transport/
│       ├── api/
│       │   ├── deps.py              # FastAPI deps (JWT auth, service injection)
│       │   └── routes.py            # REST API endpoints (/api/v1/*)
│       └── telegram/
│           ├── bot.py               # Bot + Dispatcher creation
│           ├── middlewares.py       # Logging, Database, Dependency middlewares
│           ├── states.py            # FSM states (VoiceInputState)
│           ├── handlers.py          # All command and message handlers (714 lines)
│           ├── formatter.py         # Telegram formatting + keyboard builders (322 lines)
│           ├── callbacks.py         # CallbackData schemas for inline buttons
│           └── error_notifier.py   # ERROR/CRITICAL → admin Telegram chat
├── static/                          # SPA frontend served by FastAPI
│   ├── index.html                   # Web app markup (mobile + desktop)
│   ├── style.css                    # Dark theme styles (CSS custom properties)
│   └── app.js                       # Full SPA logic (dashboard, kanban, voice, i18n)
├── web_preview/                     # Standalone frontend prototype (localStorage only)
│   ├── index.html
│   ├── style.css
│   └── app.js
├── tests/                           # 47 unit tests (pytest + pytest-asyncio)
│   ├── conftest.py                  # Shared fixtures
│   ├── test_api_v1.py               # API integration tests (calendar, guest auth)
│   ├── test_auth_telegram.py        # Telegram HMAC signature validation
│   ├── test_calendar_feed.py        # iCal feed generation
│   ├── test_constraints.py          # Free windows calculation
│   ├── test_dependencies.py         # DAG cycle detection, completion blocking
│   ├── test_energy.py               # Energy profile + priority-hour mapping
│   ├── test_guest_merge.py          # Guest → Telegram account merge
│   ├── test_i18n.py                 # Translation key lookups
│   ├── test_llm_providers.py        # LLM response parsing + factory
│   ├── test_memory.py               # Conversation context formatting
│   ├── test_priority.py             # Priority engine rules (v1)
│   ├── test_priority_v2.py          # Priority engine rules (v2: overdue, boosts)
│   ├── test_recurring.py            # Recurrence pattern calculations
│   ├── test_rescheduler.py          # Overdue detection + free window suggestions
│   ├── test_routine.py              # Routine learning thresholds
│   ├── test_schemas.py              # Pydantic schema validation
│   ├── test_statistics.py           # Statistics + streak calculation
│   └── test_weather_planning.py     # Weather-aware timeline warnings
├── alembic/                         # Database migrations
│   ├── env.py                       # Async migration runtime
│   ├── script.py.mako               # Migration template
│   └── versions/
│       └── b834090aa839_*.py        # Migration: guest, calendar, nudge fields
├── Dockerfile                       # Production image (python:3.14-slim + uv)
├── docker-compose.yml               # App + PostgreSQL + Whisper cache volume
├── Procfile                         # Cloud deployment (Uvicorn on $PORT)
├── pyproject.toml                   # Dependencies + scripts (uv)
├── uv.lock                         # Pinned dependency lockfile
├── .env.example                     # Example configuration template
├── .gitignore                       # Git exclusions
├── .python-version                  # Python 3.14
└── LICENSE                          # MIT License (Skyqer, 2026)
```

**Total: ~100 source files, ~13,300 lines of code.**

---

## 🗄 Database Schema

9 tables managed by SQLAlchemy ORM + Alembic migrations:

| Table | Model | Description |
|-------|-------|-------------|
| `users` | `UserORM` | User preferences, guest state, calendar token, language, nudge settings |
| `tasks` | `TaskORM` | Tasks with categories, priorities (1–5), deadlines, fixed times, soft delete |
| `recurrences` | `RecurrenceORM` | Recurring task patterns (daily, weekly, monthly) |
| `user_constraints` | `UserConstraintORM` | Time blocks (sleep, school, unavailable) |
| `task_dependencies` | `TaskDependencyORM` | DAG edges between tasks with uniqueness constraint |
| `reminders` | `ReminderORM` | Task notifications with status tracking |
| `messages` | `MessageORM` | Chat history for LLM context |
| `memory_summaries` | `MemorySummaryORM` | Compressed conversation summaries |
| `task_completion_logs` | `TaskCompletionLogORM` | Routine learning data (completion times) |

---

## 🚀 Quick Start

### Requirements

- Python **3.14+**
- PostgreSQL **16+** (or SQLite for development)
- [uv](https://docs.astral.sh/uv/) — package manager

### 1. Clone and Setup

```bash
git clone https://github.com/Skyqer/ai-task-planner.git
cd ai-task-planner

# Install dependencies
uv sync

# Create .env
cp .env.example .env
```

### 2. Configure `.env`

```env
# === Required ===
TELEGRAM_BOT_TOKEN=123456789:ABCdef...      # @BotFather
DATABASE_URL=postgresql+asyncpg://planner:planner_secret@127.0.0.1:55432/planner

# === LLM (choose one) ===
LLM_PROVIDER=google                          # "google", "openrouter" or "ollama"

# Google (Recommended — works the fastest)
GOOGLE_API_KEY=AIzaSy...                     # https://aistudio.google.com/
GOOGLE_MODEL=gemini-3.1-flash-lite-preview

# OpenRouter
OPENROUTER_API_KEY=sk-or-v1-...              # https://openrouter.ai/keys
OPENROUTER_MODEL=deepseek/deepseek-r1:free   # or any other model

# Ollama (local)
OLLAMA_BASE_URL=http://localhost:11434
OLLAMA_MODEL=llama3.1

# === Telegram ===
TELEGRAM_ADMIN_CHAT_ID=123456789             # Your chat ID for ERROR/CRITICAL notifications
BOT_MODE=polling                              # "polling" or "webhook"
# WEBHOOK_URL=https://your-domain.com         # Required if BOT_MODE=webhook
# WEBHOOK_SECRET=your_secret                  # Optional webhook security token

# === Weather (optional) ===
OPENWEATHER_API_KEY=your_key                 # https://openweathermap.org/api
WEATHER_CITY=Kyiv
WEATHER_COUNTRY=UA

# === General ===
TIMEZONE=Europe/Kyiv

# === Voice ===
WHISPER_ENABLED=true                          # false to disable voice completely
WHISPER_MODEL_SIZE=base                       # tiny, base, small, medium, large-v3
WHISPER_UNLOAD_SECONDS=120                    # 0 = keep model in memory forever

# === Memory ===
MEMORY_MAX_MESSAGES=20                        # Recent messages to keep per user
MEMORY_SUMMARY_THRESHOLD=15                   # Trigger summarization after N messages

# === LLM Timeouts ===
LLM_TIMEOUT_SECONDS=60
LLM_MAX_RETRIES=3
```

### 3. Start Database

```bash
# Option A: Docker (recommended)
docker compose up -d postgres

# Option B: Use SQLite for development
# Leave DATABASE_URL empty in .env — auto-falls back to sqlite+aiosqlite:///./planner.db
```

### 4. Run Migrations

```bash
uv run alembic upgrade head
```

### 5. Start Application

Everything in one command — FastAPI + Telegram bot polling + background scheduler:
```bash
uv run python main.py
```

Or standalone bot-only mode (without FastAPI / REST API):
```bash
uv run python bot_polling.py
```

### 6. Start via Docker (production)

```bash
docker compose up -d --build
```

The Docker setup includes:
- **PostgreSQL 16** with persistent volume and health check
- **App container** with `uv` for dependency management
- **Whisper cache volume** — model files persist across container restarts

---

## 🤖 Bot Commands

| Command | Description |
|---------|------------|
| `/start` | Registration + welcome |
| `/tasks` | Active tasks list with inline buttons and descriptions |
| `/done <number>` | Mark task as completed |
| `/cancel <number>` | Cancel task |
| `/delete <number>` | Delete task |
| `/describe <number> <text>` | Add or update a task description (max 250 words) |
| `/morning` | Morning brief (weather + day plan) |
| `/timeline` | Day schedule (constraints + free windows) |
| `/recurring` | Manage recurring tasks |
| `/stats` | Statistics (today / week / month / all_time) |
| `/stats sys` | System statistics (uptime, RAM, users, tasks, Whisper) |
| `/lang` | Toggle language (Russian 🇷🇺 ↔ English 🇬🇧) |
| `/help` | Show full list of commands |

**Quick Action Buttons (Main Menu):**
- 📋 **My tasks** → `/tasks`
- 🌅 **My day** → `/morning`
- 📅 **Schedule** → `/timeline`
- 🔄 **Recurring** → `/recurring`
- 📊 **Statistics** → `/stats`
- ❓ **Help** → `/help`

---

## 🔌 REST API

The application exposes a REST API at `/api/v1/` for web and mobile clients. Auth endpoints are public; all others require `Authorization: Bearer <JWT>`.

### Authentication

| Method | Endpoint | Auth | Description |
|--------|----------|------|-------------|
| `POST` | `/api/v1/auth/telegram-webapp` | — | Validate Telegram WebApp `initData`, return JWT (supports guest merge via `guest_token`) |
| `POST` | `/api/v1/auth/guest` | — | Create guest account, return JWT + `guest_token` |
| `GET` | `/api/v1/auth/me` | Bearer | Get current user profile + calendar subscription URL |

### Tasks

| Method | Endpoint | Auth | Description |
|--------|----------|------|-------------|
| `GET` | `/api/v1/tasks` | Bearer | List active tasks for current user |
| `POST` | `/api/v1/tasks` | Bearer | Create new task |
| `PATCH` | `/api/v1/tasks/{task_id}` | Bearer | Update task fields (title, priority, status) |
| `DELETE` | `/api/v1/tasks/{task_id}` | Bearer | Soft-delete a task |
| `POST` | `/api/v1/tasks/{task_id}/decompose` | Bearer | AI-powered task decomposition into subtasks |

### Other

| Method | Endpoint | Auth | Description |
|--------|----------|------|-------------|
| `GET` | `/api/v1/timeline` | Bearer | Get 24-hour day schedule |
| `POST` | `/api/v1/voice` | Bearer | Upload audio, transcribe via Whisper, process |
| `GET` | `/api/v1/calendar/{token}/feed.ics` | — | iCalendar subscription feed (public, per-user token) |
| `GET` | `/health` | — | Application health check |
| `POST` | `/telegram/webhook` | — | Telegram webhook ingestion (when `BOT_MODE=webhook`) |
| `GET` | `/*` | — | Static SPA frontend |

---

## 🧪 Testing

```bash
# All 47 tests
uv run pytest

# With detailed output
uv run pytest -v

# Specific module
uv run pytest tests/test_priority.py -v

# Linting
uv run ruff check --fix .
```

**Test coverage**: API endpoints, auth (Telegram HMAC + guest merge), calendar feed, constraints, dependencies, energy, i18n, LLM parsing, memory, priority (v1 + v2), recurring, rescheduler, routine, schemas, statistics, weather planning.

---

## 🛠 Tech Stack

| Component | Technology |
|-----------|-----------|
| **Framework** | FastAPI + Uvicorn |
| **Telegram** | aiogram 3.x (polling + webhook) |
| **LLM** | OpenAI SDK (Google AI Studio / OpenRouter / Ollama) |
| **Speech-to-Text** | [faster-whisper](https://github.com/SYSTRAN/faster-whisper) (OpenAI Whisper, CTranslate2) |
| **Database** | PostgreSQL 16 + SQLAlchemy 2.0 (async) / SQLite (dev) |
| **Migrations** | Alembic |
| **Auth** | PyJWT (Bearer tokens) + HMAC-SHA256 (Telegram WebApp) |
| **Scheduler** | APScheduler (AsyncIOScheduler) |
| **Weather** | OpenWeatherMap API |
| **HTTP client** | httpx |
| **Validation** | Pydantic v2 |
| **Configuration** | pydantic-settings + .env |
| **Frontend** | Tailwind CSS + Lucide Icons + Vanilla JS |
| **Package Manager** | uv |
| **Linter** | Ruff |
| **Tests** | pytest + pytest-asyncio (47 tests) |
| **Containerization** | Docker + Docker Compose |
| **Monitoring** | psutil (RAM / process stats) |

---

## 📝 License

MIT — Skyqer, 2026
