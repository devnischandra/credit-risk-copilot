# credit-risk-copilot

## Database Schema (ER Diagram)

```mermaid
erDiagram
    USERS ||--o{ CREDIT_APPLICATIONS : "submits / owns"

    USERS {
        uuid id PK
        string email UK "Indexed, unique"
        string hashed_password
        string full_name
        enum role "analyst | admin"
        boolean is_active
        timestamptz created_at
        timestamptz updated_at
    }

    CREDIT_APPLICATIONS {
        uuid id PK
        uuid user_id FK "Indexed -> users.id"
        string applicant_name
        int age
        float monthly_income
        float debt_ratio
        float credit_utilization
        int open_credit_lines
        int late_payments_90d
        enum status "Indexed: pending | scored | approved | rejected"
        float risk_score "Nullable (ML probability)"
        string risk_tier "Nullable (low | medium | high)"
        text llm_memo "Nullable (Structured credit memo)"
        timestamptz created_at
        timestamptz updated_at
    }
```

*(Notation reminder: `||--o{` means **One-to-Zero-or-Many**—one `User` can submit zero or many `CreditApplication` records, while each `CreditApplication` belongs to exactly one `User`.)*

## Local Setup & Run Guide

### Prerequisites
- **Python 3.12+**
- **[uv](https://docs.astral.sh/uv/)** (fast Python package & environment manager)
- **PostgreSQL 18** running locally (or via Docker)

### 1. Clone & Install Dependencies

```bash
git clone https://github.com/devnischandra/credit-risk-copilot.git
cd credit-risk-copilot
uv sync
```

### 2. Configure Environment Variables

Copy the example environment file and update `DATABASE_URL` with your local PostgreSQL 18 credentials:

```bash
cp .env.example .env
```

Ensure `.env` contains a valid async PostgreSQL URL:

```env
APP_NAME="Credit Risk Copilot"
ENVIRONMENT="development"
DATABASE_URL="postgresql+asyncpg://postgres:postgres@localhost:5432/credit_risk"
```

Replace the username, password, host, port, and database name with your actual PostgreSQL credentials.

### 3. Run Database Migrations (Alembic)

Apply all schema migrations to create the users and credit_applications tables:

```bash
uv run alembic upgrade head
```

### 4. Verify Database Round-Trip (Optional Smoke Test)

```bash
uv run python -m scripts.verify_db_roundtrip
```

### 5. Start the FastAPI Server

```bash
uv run uvicorn app.main:app --reload
```

The application will be available at:

- **API Docs (Swagger UI):** http://127.0.0.1:8000/docs
- **App Health Check:** http://127.0.0.1:8000/health
- **Database Health Check:** http://127.0.0.1:8000/health/db

---

## Author & Contact

**Nishant Chandra** — Applied AI & Backend Engineer (B.S. Data Science & Applications, IIT Madras)

- **GitHub:** [@devnischandra](https://github.com/devnischandra)
- **LinkedIn:** [linkedin.com/in/devnischandra](https://www.linkedin.com/in/devnischandra)
- **Email:** devnischandra@gmail.com
