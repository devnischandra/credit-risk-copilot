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