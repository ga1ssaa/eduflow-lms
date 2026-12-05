# Optional demo lesson videos

The final v1.1 manifest attaches 13 supplementary English recordings across eight courses, with a video in the first lesson of each first module. The base seed provides 8 courses, 21 modules, and 63 lessons with stable UUIDs. The attachment CLI updates existing lessons in place when invoked explicitly.

| Course | Module | Lesson | Recording and author | Duration | Original source |
| --- | --- | --- | --- | --- | --- |
| Python Fundamentals | Values and Expressions | Names and Values | PY4E - Introduction (Chapter 2 Part 1) · Charles Severance | 9:41 | [Official YouTube upload](https://www.youtube.com/watch?v=yf95LLCbmLs) |
| Modern React Development | Component Foundations | Components and JSX | React JS Tutorial - #2 - Components & JSX · Austin Davis | 15:25 | [Official YouTube upload](https://www.youtube.com/watch?v=TyZQORWcquU) |
| Modern React Development | Component Foundations | Passing Props | Learn how to use Props in React in 19 minutes (for beginners) · Sonny Sangha | 19:11 | [Official YouTube upload](https://www.youtube.com/watch?v=kHJSNFU7H4U) |
| UI/UX Design Essentials | Understanding the Task | User Goals Before Screens | User Need Statements in Design Thinking · Sarah Gibbons (Nielsen Norman Group) | 3:07 | [Official YouTube upload](https://www.youtube.com/watch?v=kT0ZqwdPYRM) |
| UI/UX Design Essentials | Testing and Refinement | Small Usability Sessions | A crash course on remote, moderated usability testing · Sarah O'Donnell (recording by FOSDEM) | 25:09 | [Official YouTube upload](https://www.youtube.com/watch?v=5MvpxvN9vLU) |
| SQL & PostgreSQL | Reading Tables | Rows, Columns, and Types | PostgreSQL Tables, Data Types & Constraints \| Beginner Course #3 · The Coding Camp | 3:38 | [Official YouTube upload](https://www.youtube.com/watch?v=X-OlVlOG5i4) |
| SQL & PostgreSQL | Reading Tables | Selecting and Filtering | Day 2 \| SELECT & WHERE \| 30 Day SQL Challenge · Stephen David Williams | 49:43 | [Official YouTube upload](https://www.youtube.com/watch?v=-0uVBtXCZ_s) |
| FastAPI Backend Development | HTTP and Validation | Routes and HTTP Methods | Python FastAPI Tutorial: Build a REST API in 15 Minutes · pixegami | 15:16 | [Official YouTube upload](https://www.youtube.com/watch?v=iWS9ogMPOI0) |
| JavaScript Essentials | Language Building Blocks | Values and Bindings | JavaScript Variables and Datatypes in 6 Minutes · Learndev | 5:40 | [Official YouTube upload](https://www.youtube.com/watch?v=7qpE9rjfDXo) |
| JavaScript Essentials | Collections and the Browser | DOM Events | Event Listeners in JavaScript \| JavaScript Events Tutorial · Dave Gray | 39:32 | [Official YouTube upload](https://www.youtube.com/watch?v=UVRDq-wnfgk) |
| Git & GitHub Workflow | Local Version History | Inspecting Your Working Tree | Git in Action: Staging and Committing Files with a Real Example · AltCampus | 15:54 | [Official YouTube upload](https://www.youtube.com/watch?v=9HbQj3kgpHM) |
| Git & GitHub Workflow | Local Version History | Focused Commits | Staging & Committing Changes [Learn Git Video Course] · Tower | 4:37 | [Official YouTube upload](https://www.youtube.com/watch?v=7exFDGHgQcw) |
| Web Development Foundations | Structure and Presentation | Semantic HTML | Semantic HTML Tags \| HTML5 Semantic Elements Tutorial · Dave Gray | 24:37 | [Official YouTube upload](https://www.youtube.com/watch?v=kX3TfdUqpuU) |

## First-lesson additions and recording replacements

- **Inspecting Your Working Tree** follows a file from untracked to staged, then uses `git status` and `git diff` to inspect local changes. [AltCampus chapters](https://www.youtube.com/watch?v=9HbQj3kgpHM)
- **Components and JSX** defines and exports a function component, renders it from `App.jsx`, and demonstrates expressions in JSX from 4:26. [Austin Davis walkthrough](https://www.youtube.com/watch?v=TyZQORWcquU)
- **User Goals Before Screens** explains how to write a need statement that defines the user's problem before choosing a design. [Nielsen Norman Group lesson](https://www.nngroup.com/videos/need-statements/)
- **Rows, Columns, and Types** uses PostgreSQL to define two related tables with typed columns and keys that identify rows. [The Coding Camp lesson](https://www.youtube.com/watch?v=X-OlVlOG5i4)
- **Values and Bindings** contrasts `let` and `const`, demonstrates declaration and assignment, and introduces everyday primitive values. [Learndev chapters](https://www.youtube.com/watch?v=7qpE9rjfDXo)
- **Focused Commits** now uses Tower's command-line lesson. It stages one file, writes a descriptive message, and leaves an unrelated edit out of the commit. The former GitHub recording was licensed CC BY 3.0 Unported. [Tower lesson](https://www.youtube.com/watch?v=7exFDGHgQcw) · [Previous recording and license](https://commons.wikimedia.org/wiki/File:Git_Foundations_-_Commit.webm)
- **Small Usability Sessions** now uses FOSDEM’s official YouTube upload of the same Sarah O'Donnell talk on planning sessions, moderating participants, and analyzing observations. FOSDEM's original WebM archive declares CC BY 2.0 Belgium. [FOSDEM event](https://archive.fosdem.org/2018/schedule/event/osd_crash_course_on_remote_usability_testing/) · [Official YouTube upload](https://www.youtube.com/watch?v=5MvpxvN9vLU)

## Playback and permissions

YouTube entries use uploader-enabled official embeds under YouTube’s terms. The privacy-enhanced player loads when the lesson opens. Learners start playback using YouTube’s Play button and can use its fullscreen and **Watch on YouTube** controls. The disclosure below the player explains that loading it connects to YouTube. All 13 entries use the official player under YouTube’s embedding terms and stream directly from YouTube. The current manifest records embed permission and source attribution for each, without claiming a Creative Commons license for the YouTube upload. [YouTube Terms of Service](https://www.youtube.com/t/terms) · [Official embedding guidance](https://support.google.com/youtube/answer/171780)

The manifest stores a validated 11-character ID and a matching canonical watch page for each YouTube entry. The importer writes that watch URL to the existing lesson `video_url` field. The player builds the iframe URL for `www.youtube-nocookie.com` from the validated ID. The authoring API accepts canonical HTTPS YouTube watch URLs. Other supported HTTP(S) lesson links open externally, with inline native playback limited to direct HTTPS WebM, MP4, and OGV media from the two allowed native hosts.

The attachment CLI reads the bundled manifest and makes no media requests. Each selected lesson retains its original text with one attribution block containing the title, author, source, and applicable license or playback terms. Playback remains optional for completion. Supported native media remains available for other lessons. A link appears if native playback fails or the source requires an external player. Native caption tracks are not integrated. YouTube caption availability depends on the recording. Delivery depends on the source hosts.

## Local development

Migrations and the original demo seed must already be applied. Use the existing active instructor UUID that owns those demo courses. From `backend/`, with the intended local settings loaded privately:

```sh
.venv/bin/python -m app.attach_demo_videos \
  --instructor-id '<ACTIVE_INSTRUCTOR_UUID>' \
  --expected-host '127.0.0.1' \
  --expected-database '<LOCAL_DATABASE_NAME>'
```

The default is a **read-only dry-run** and `--dry-run` may be explicit. Verify the database name, server address, and port with a read-only query before applying. A fresh seed reports `would_attach=13, skipped=0`. The latest eight-video inventory reports `would_attach=7, skipped=6` for five new attachments and two replacements. Apply with `--apply`, then run it again and expect `attached=0, skipped=13`. The importer also recognizes exact matches from the original three-video and earlier eight-video inventories.

Development mode requires an explicitly matching `localhost`, `127.0.0.1` or `::1` PostgreSQL endpoint. Docker service names are refused; use an explicitly configured loopback endpoint from the host. Routing query overrides and libpq routing defaults are refused. The expected database, effective public schema and revision `0004_learning` are checked before attachment.

## Preservation and transactions

The complete affected course must match the deterministic original: ownership, identity, publication, modules, lesson ordering, titles and content. A selected lesson must match its original text, its current approved URL and attribution, or an exact previous URL and attribution recorded in the manifest. The upgrade replaces the URL and attribution together and keeps the lesson ID. Missing courses, changed owners, edits to other lessons, different URLs, partial attribution and renamed/unpublished courses stop preflight before any assignments. Unrelated courses remain untouched.

Apply locks affected courses in stable order. All lesson changes share one outer transaction; pre-commit failure rolls back the invocation. Dry-run uses `SET TRANSACTION READ ONLY` and rolls back without writing. If final commit acknowledgement is lost, inspect with a read-only dry-run before retrying.

**After attachment, the original seed/importer intentionally reports a fingerprint conflict**, because selected lessons now have video URLs and attribution. Verify/repeat using the attachment CLI. Do not bypass importer checks, change its fingerprint or overwrite attached content. Removal requires a separately reviewed operation; no reset/delete command is provided.

## Production maintenance procedure: approval required

This procedure documents the original three-video manifest at revision `c37a17a`. The corrected v1.1 inventory is documented for local development and testing.

The confirmed attachments do not authorize further production access. Separately verify in Neon that the DIRECT endpoint belongs to project `eduflow-production`, branch `production`, and the intended database. Obtain read-only access approval and load credentials privately without changing development `.env` or hosted settings. Use `ENVIRONMENT=production`, existing production security settings, and TLS `sslmode=require&channel_binding=require` or `sslmode=verify-full`. Unset libpq routing defaults.

After approval, inspect with the same command using the approved production instructor UUID, DIRECT host and database, plus `--dry-run`. Production reuses the importer's strict target/TLS guard, expected database/public-schema verification and `0004_learning` check. SQL/hostname checks cannot establish the Neon project/branch.

Only after a clean dry-run and **separate write approval**, use:

```sh
.venv/bin/python -m app.attach_demo_videos \
  --instructor-id '<APPROVED_PRODUCTION_INSTRUCTOR_UUID>' \
  --expected-host '<NEON_DIRECT_HOST>' \
  --expected-database '<NEON_DATABASE_NAME>' \
  --apply --confirm-production eduflow-production/production
```

The confirmation attests the project/branch, not the database name. Follow with a read-only check expecting all three skipped. Never put credentials in CLI arguments, change production environment labels to bypass safeguards or run migrations through this command. A local PostgreSQL rehearsal does not establish Neon/TLS connectivity.

## Checks

```sh
cd backend
.venv/bin/python -m pytest tests/test_demo_videos.py -m 'not integration'
.venv/bin/ruff check app/attach_demo_videos.py tests/test_demo_videos.py
.venv/bin/ruff format --check app/attach_demo_videos.py tests/test_demo_videos.py
```

Unit tests use test-only URLs and forbid database connections. Opt-in PostgreSQL tests reuse the maintenance suite's strict private-cluster fixture: explicit maintenance test settings are required, fresh `eduflow_test_maintenance_*` databases are created and retained. They cover fresh installs, the supported upgrades, repeat imports, read-only dry-runs, rollback, and preservation of manually managed videos, lesson IDs, enrollments, and progress. Without those explicit settings they skip. Never target development, staging or production with these test settings.
