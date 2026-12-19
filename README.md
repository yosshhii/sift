<h1 align="center">Sift</h1>
<p align="center"><em>Less noise. More knowledge.</em></p>

<p align="center">
  <a href="pyproject.toml"><img alt="Python 3.12+" src="https://img.shields.io/badge/Python-3.12%2B-3776AB"></a>
  <a href="src/sift/bot"><img alt="aiogram 3" src="https://img.shields.io/badge/aiogram-3-229ED9"></a>
  <a href="compose.yaml"><img alt="PostgreSQL 18" src="https://img.shields.io/badge/PostgreSQL-18-4169E1"></a>
  <a href="src/sift/database"><img alt="SQLAlchemy 2" src="https://img.shields.io/badge/SQLAlchemy-2-B43127"></a>
  <a href="Dockerfile"><img alt="Docker" src="https://img.shields.io/badge/Docker-Compose-2496ED"></a>
  <a href="https://github.com/yosshhii/sift/actions/workflows/ci.yml"><img alt="CI" src="https://github.com/yosshhii/sift/actions/workflows/ci.yml/badge.svg?branch=main"></a>
  <a href="LICENSE"><img alt="MIT License" src="https://img.shields.io/badge/License-MIT-298660"></a>
</p>

<p align="center"><strong>English</strong> · <a href="README.ru.md">Русский</a></p>

**Sift** turns a lecture, article, or report into a short summary in Telegram. Send a document in a private chat, revisit the key points with `/history`, or save them as a Markdown note in Obsidian.

[Quick start](#quick-start) · [Architecture](#architecture) · [Tech stack](#tech-stack) · [Configuration](#configuration) · [Obsidian](#obsidian) · [Development](#local-development)

## Features

- Upload a text-based PDF, a UTF-8 text file (`.txt`), or a Markdown document (`.md`).
- Get one summary for the whole document, including long texts processed in sections.
- Browse your own history, reopen a summary without another model request, or delete a document after confirmation.
- Download any of your summaries as Markdown. The configured vault owner can also save notes directly to Obsidian.

The bot interface is in Russian. Sift asks the model to summarize in the document’s original language.

## Quick start

You need Git, Docker with Compose v2, a [Telegram bot token](https://t.me/BotFather), and a [Groq API key](https://console.groq.com/keys). Docker runs both the bot and PostgreSQL.

**1. Clone the repository.**

```sh
git clone https://github.com/yosshhii/sift.git
cd sift
```

**2. Copy [`.env.example`](.env.example) to `.env`.** On PowerShell, run `Copy-Item .env.example .env`. On macOS or Linux, run `cp .env.example .env`.

Fill in `BOT_TOKEN`, `GROQ_API_TOKEN`, and a new `POSTGRES_PASSWORD` in `.env`. Keep the remaining defaults for the first run. Obsidian is optional.

**3. Start Sift** from the repository root.

```sh
docker compose up --build -d
docker compose ps
docker compose logs -f bot
```

Compose waits for PostgreSQL to become healthy, runs `alembic upgrade head`, then starts Telegram long polling. Once the logs show `Run polling`, press `Ctrl+C` to leave the log viewer. The containers keep running.

**4. Check the first upload.** Open your bot in Telegram, send `/start`, then attach a short text file. Once the summary appears, open `/history` and download the same summary as Markdown. Use `/help` for supported formats and limits.

> **Data handling**
>
> Sift sends extracted text to Groq and stores your Telegram ID, the filename, extracted text, summary, and timestamps in PostgreSQL. Avoid uploading confidential documents. Deleting a document removes its database record. Telegram messages, downloaded files, and exported notes may still exist.

To stop the project, run `docker compose down`. The `postgres_data` volume survives this command. Adding `-v` removes that volume and its database.

## Architecture

```mermaid
flowchart TD
    U["Private Telegram chat"] --> B["aiogram handlers"]
    B -->|"Upload"| E["Text extraction"]
    E --> S["Summarization via Groq"]
    S --> R["Summary in Telegram"]
    S --> DB[("PostgreSQL")]
    B -->|"/history"| DB
    DB --> D["Saved document"]
    D --> R
    D --> M["Markdown export"]
    M --> F["Download in Telegram"]
    M -->|"Owner only"| V["Local Obsidian vault"]
```

### How it works

The [extractors](src/sift/core/ingest.py) decode TXT and Markdown or read a PDF page by page. The bot accepts up to **100,000 extracted characters** per document.

1. **Short documents.** If the text contains at most 30,000 characters, Sift sends it to Groq in one request.
2. **Long documents.** The [splitter](src/sift/core/chunking.py) groups paragraphs and sentences into chunks of up to 10,000 characters. It splits oversized units at spaces where possible.
3. **Map and reduce.** Sift summarizes each chunk in order, then summarizes the combined results. If the combined text is still too long, it groups and reduces the summaries again. The [summarizer](src/sift/core/summarization.py) stops if a round makes no progress or reaches the iteration limit.

The [prompt and limits](src/sift/core/config_summarization.py) live together. The prompt asks for two to five brief points. The code also includes a separate extractive baseline that selects sentences closest to the average TF-IDF vector using cosine similarity. The bot uses Groq for summaries.

## Tech stack

| Area | Technologies | Role |
|---|---|---|
| Runtime | Python 3.12+, asyncio, aiogram 3 | Telegram updates, callbacks, and asynchronous I/O |
| Documents | pypdf, Markdown, Obsidian | PDF text extraction and note export |
| Language model | Groq Python SDK, GPT-OSS-20B | Asynchronous summary generation with the default model |
| Text analysis | scikit-learn, NumPy | TF-IDF vectors and sentence ranking |
| Database | PostgreSQL 18, SQLAlchemy 2, Psycopg 3 | Persistent storage, ORM queries, and the PostgreSQL driver |
| Migrations | Alembic | Versioned database schema changes |
| Environment | environs, uv | Configuration, dependencies, and lockfile |
| Deployment | Docker, Docker Compose | Bot image, database health checks, and storage mounts |
| Quality | pytest, Ruff, GitHub Actions | Tests, linting, formatting, and CI |

## Configuration

Use [`.env.example`](.env.example) as the template. Keep `.env` out of Git.

| Variable | Default | Purpose |
|---|---|---|
| `BOT_TOKEN` | Required | Token from BotFather |
| `GROQ_API_TOKEN` | Required | Groq API key |
| `GROQ_MODEL` | `openai/gpt-oss-20b` | Model ID. The client sends `reasoning_effort="low"` |
| `POSTGRES_USER` | `sift` | PostgreSQL role |
| `POSTGRES_PASSWORD` | Required | Password used when initializing the database |
| `POSTGRES_DB` | `sift` | Database name |
| `POSTGRES_HOST` | `127.0.0.1` | Host for local development. Compose uses `postgres` |
| `POSTGRES_PORT` | `5433` | Port on the host. Compose uses `5432` internally |
| `OBSIDIAN_ENABLED` | `false` | Enable direct export to a vault |
| `OBSIDIAN_VAULT_PATH` | Empty | Host directory for notes, required for direct export |
| `OBSIDIAN_OWNER_ID` | Empty | Numeric Telegram user ID allowed to write notes |

## Obsidian

Create a dedicated folder inside an existing vault on the machine running Sift. For example, on Windows you could set the following values in `.env`. Replace the path and sample ID with your own.

```dotenv
OBSIDIAN_ENABLED=true
OBSIDIAN_VAULT_PATH="D:/Notes/Sift"
OBSIDIAN_OWNER_ID=123456789
```

Run `docker compose up -d bot` to apply the settings. Compose mounts the host folder at `/app/obsidian`. Only the configured owner sees the save button. Everyone can still download their own Markdown files.

A document named `Lecture.pdf` with ID `25` becomes `Lecture - 25.md`. Each note includes the source filename, creation date, Sift ID, tags, and summary. Sift refuses to overwrite an existing note, so edits made in Obsidian survive a repeat export.

If you run Sift on a remote server, direct export writes to that server’s filesystem. To use a vault on another machine, download the Markdown file or arrange folder synchronization separately.

## Local development

Install [uv](https://docs.astral.sh/uv/) and configure `.env` as above. If you already started the full stack, run `docker compose stop bot` first. Only one polling process should use a bot token at a time.

```sh
uv sync --locked
docker compose up -d --wait postgres
uv run --locked alembic upgrade head
uv run --locked python -m sift.bot
```

This runs PostgreSQL in Docker and the bot on your machine. Stop the local bot with `Ctrl+C`.

### Project structure

```text
src/sift/
  bot/          Telegram handlers, keyboards, callbacks, and interface text
  config/       Environment settings
  core/         Text extraction, chunking, summarization, and export
  database/     SQLAlchemy models, sessions, and repository queries
migrations/     Alembic migration history
tests/          Local tests and the optional live Groq check
```

### Testing

```sh
uv run --locked ruff check .
uv run --locked ruff format --check .
uv run --locked pytest -v
```

The [CI workflow](.github/workflows/ci.yml) runs on pushes and pull requests. The [live Groq test](tests/integration/test_groq.py) reads `GROQ_API_TOKEN` and `GROQ_MODEL` from the process environment. It skips when the token is absent. To avoid network calls even with an exported token, append `--ignore=tests/integration` to the pytest command.

## Limitations

- Scanned PDFs require OCR before upload. Password-protected PDFs require an unlocked copy.
- The input limit counts characters. Groq applies separate token and rate limits, so a large document can still fail. Split it into smaller files or retry later.
- Summaries can omit details or contain errors. Check important claims against the source. When a summary exceeds Telegram’s message limit, download the saved Markdown for the full text.

## Roadmap

- Use token counts to size requests for long documents.
- Add source references and search across saved documents.
- Support web articles and video transcripts.

## Contributors

Sift began as a university Python project.

| Contributor | Contributions |
|---|---|
| yosshhii | Telegram interface, document ingestion, Groq client, database, Docker, and CI |
| Hdd167 | Summarization, text chunking, TF-IDF baseline, Markdown and Obsidian export |

## License

Sift is distributed under the [MIT License](LICENSE).
