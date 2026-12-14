"""Single-command launcher for the EV Battery Fault Intelligence platform."""

from __future__ import annotations

import uvicorn

from backend.inference import ensure_models_ready


def main() -> None:
    ensure_models_ready()
    uvicorn.run("backend.main:app", host="127.0.0.1", port=8000, reload=False)


if __name__ == "__main__":
    main()
