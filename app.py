"""Cloud Run demo — a tiny Flask app that introspects its own runtime.

The landing page shows live facts about the container it is running in,
most of which Cloud Run injects (K_SERVICE, K_REVISION) or exposes via the
GCP metadata server (region, project, instance id). Run locally and those
fields gracefully fall back to "local".
"""

import datetime
import os
import platform
import sys
import urllib.request

from flask import Flask, jsonify, render_template

app = Flask(__name__)

_METADATA_ROOT = "http://metadata.google.internal/computeMetadata/v1/"


def _metadata(path: str) -> str | None:
    """Query the GCP metadata server. Returns None when not on GCP."""
    req = urllib.request.Request(
        _METADATA_ROOT + path, headers={"Metadata-Flavor": "Google"}
    )
    try:
        with urllib.request.urlopen(req, timeout=1) as resp:
            return resp.read().decode("utf-8").strip()
    except Exception:
        return None


def runtime_info() -> dict:
    """Collect the facts shown on the page and the JSON endpoint."""
    # instance/region looks like "projects/123456/regions/asia-northeast1"
    region_raw = _metadata("instance/region")
    region = region_raw.split("/")[-1] if region_raw else "local"

    instance_id = _metadata("instance/id")
    project_id = _metadata("project/project-id")

    return {
        "service": os.environ.get("K_SERVICE", "local"),
        "revision": os.environ.get("K_REVISION", "local"),
        "configuration": os.environ.get("K_CONFIGURATION", "local"),
        "region": region,
        "project_id": project_id or "local",
        "instance_id": (instance_id[:12] + "…") if instance_id else "local",
        "on_cloud_run": bool(os.environ.get("K_SERVICE")),
        "python_version": platform.python_version(),
        "port": os.environ.get("PORT", "8080"),
        "server_time_utc": datetime.datetime.now(datetime.timezone.utc).isoformat(
            timespec="seconds"
        ),
    }


@app.route("/")
def index():
    return render_template("index.html", info=runtime_info())


@app.route("/api/info")
def api_info():
    return jsonify(runtime_info())


@app.route("/health")
def health():
    # Note: avoid "/healthz" — Google's frontend reserves that path and
    # intercepts it before requests reach the container.
    return "ok", 200


if __name__ == "__main__":
    # Local dev only; in the container gunicorn serves the app (see Dockerfile).
    port = int(os.environ.get("PORT", "8080"))
    app.run(host="0.0.0.0", port=port, debug=True)
