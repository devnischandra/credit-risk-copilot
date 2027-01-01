# Credit Risk Copilot

Backend + ML + Applied AI service for credit risk scoring, SHAP explanations, and bounded memo generation.

## Local Setup (Day 1)

Requires Python 3.12+ and [uv](https://docs.astral.sh/uv/).

    uv sync
    cp .env.example .env
    # Generate a local SECRET_KEY and set it in .env:
    uv run python -c "import secrets; print(secrets.token_hex(32))"
    uv run uvicorn app.main:app --reload

Verify:

    curl http://127.0.0.1:8000/health