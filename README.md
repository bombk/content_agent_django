# Nepali Content Pipeline — Django App

A Django web app wrapping the 3-stage LangGraph pipeline:

```
raw_input --> [editor] --> [scriptwriter] --> [translator] --> final_output
```

- **Editor** — cleans up grammar, typos, and tone.
- **Scriptwriter** — turns the clean text into a punchy YouTube-style script.
- **Translator** — localizes the script into natural, code-switched Nepali.

Every run (input + all intermediate stages + final output) is saved to the
database and viewable later, including from the Django admin.

## 1. Setup

Requires Python 3.10+ (tested with 3.13).

```bash
# from the project root
python -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate

pip install -r requirements.txt
```

## 2. Configure your API key

```bash
cp .env.example .env
```

Edit `.env` and set `GROQ_API_KEY` to your key from
https://console.groq.com/keys.

## 3. Set up the database

```bash
python manage.py migrate
python manage.py createsuperuser   # optional, for /admin/
```

## 4. Run it

```bash
python manage.py runserver
```

Open http://127.0.0.1:8000/ — paste raw text, click **Run Pipeline**, and
you'll be redirected to a page showing the raw input plus all three stages
of output. Past runs are listed at `/history/`.

## Project layout

```
config/                  Django project settings, urls, wsgi/asgi
pipeline_app/
    pipeline.py           The LangGraph pipeline itself (framework-agnostic)
    models.py             PipelineRun model — persists every run
    views.py               index / detail / history views
    forms.py               Submission form
    admin.py                Read-only admin view of past runs
    templates/pipeline_app/ HTML templates
requirements.txt
.env.example
```

## Notes

- The pipeline runs **synchronously** inside the request/response cycle —
  simplest to reason about, but a run will block the request for as long as
  the three LLM calls take. For production use with concurrent users,
  consider moving `run_pipeline()` into a Celery task or Django background
  worker and polling for completion instead.
- `pipeline_app/pipeline.py` has no Django imports, so it can be tested or
  reused (e.g. from a management command or a script) independently of the
  web app.
