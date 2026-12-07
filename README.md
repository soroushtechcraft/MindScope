# MindScope
### A cognitive research companion by SoroushTechCraft

[English](README.md) · [فارسی](README.fa.md) · [Русский](README.ru.md)

MindScope is a local-first workspace for recording attention sessions, running a simple word-recall exercise, and exploring descriptive trends. It is an educational/research-support prototype, **not** a medical, diagnostic, or validated psychometric instrument.

**Languages:** فارسی · English · Русский  
**Stack:** Python, FastAPI, SQLite, HTML, CSS, JavaScript

## Features
- Dashboard with focus and memory summaries.
- Attention Lab: record duration, self-rated focus (1–10), distractions, and context.
- Memory Lab: a short word-recall activity with accuracy recording.
- Insights: descriptive history and CSV export.
- Persian RTL and English/Russian LTR interfaces.
- Local SQLite persistence; no account or cloud sync in this MVP.

## Run locally
Requires Python 3.10+.

```bash
python -m venv .venv
# Windows:
.venv\Scripts\activate
# macOS/Linux:
source .venv/bin/activate

pip install -r requirements.txt
uvicorn backend.app.main:app --reload
```

Open http://127.0.0.1:8000. API docs: http://127.0.0.1:8000/docs

## Project layout
- `backend/app`: API and SQLite persistence
- `frontend`: responsive multilingual interface
- `research`: methodological notes
- `docs`: privacy, branding, and roadmap
- `tests`: API tests

## Research and responsible use
Focus score is self-reported. Word recall is a brief task whose performance is affected by language, familiarity, distraction, and testing conditions. Results are descriptive and must not be interpreted as diagnosis, intelligence, clinical memory, or causal evidence. Read [methodology](research/methodology.md) and [privacy](docs/privacy.md).

## Security status
This MVP is designed for local use. It has no authentication, authorization, CSRF protection, or multi-user isolation. **Do not expose it to the public internet or store sensitive participant data** until a security review and the controls in `docs/privacy.md` are implemented.

## Brand
MindScope is a SoroushTechCraft project. See [brand guidelines](docs/brand.md).

## License
This project is licensed under the [MIT License](LICENSE). You may use, modify, and distribute the software under its terms.
