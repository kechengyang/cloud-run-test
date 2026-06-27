# Cloud Run Demo

A tiny **Python / Flask** web app that introspects the container it runs in and
displays live runtime facts (Cloud Run service, revision, region, project,
instance id). Deployed serverlessly on **Google Cloud Run**.

## Live URL

🌐 **https://cloud-run-demo-107009355310.asia-northeast1.run.app**

## Endpoints

| Path        | Description                                  |
| ----------- | -------------------------------------------- |
| `/`         | Styled landing page with runtime info        |
| `/api/info` | Same info as JSON                            |
| `/health`   | Health check (`200 ok`)                      |

## Run locally

```bash
pip install -r requirements.txt
python app.py          # http://localhost:8080
```

Or exactly as the container runs it:

```bash
gunicorn --bind :8080 app:app
```

## Deploy to Cloud Run (source deploy)

```bash
gcloud run deploy cloud-run-demo \
  --source . \
  --project ephemeral-1d9a4 \
  --region asia-northeast1 \
  --allow-unauthenticated
```

`--source .` lets Cloud Build build the container from the `Dockerfile`, push it
to Artifact Registry, and deploy it — no local Docker required. The command
prints the public HTTPS URL when it finishes.

## What's here

```
app.py               Flask app + /metadata introspection
templates/index.html Landing page
requirements.txt     Flask + gunicorn
Dockerfile           python:3.12-slim → gunicorn
docs/                Explainer PDF + architecture diagram
```

See [`docs/`](docs/) for the explainer PDF and architecture diagram.
