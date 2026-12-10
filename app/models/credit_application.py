import uuid
from datetime import datetime, timezone
from enum import Enum
from typing import TYPE_CHECKING

from sqlalchemy import DateTime, Enum as SAEnum, Float, ForeignKey, Integer, String, Text
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.database import Base

if TYPE_CHECKING:
    from app.models.user import User

class ApplicationStatus(str, Enum):
    PENDING = "pending"
    SCORED = "scored"
    APPROVED = "approved"
    REJECTED = "rejected"

def utc_now() -> datetime:
    return datetime.now(timezone.utc)


class CreditApplication(Base):
    __tablename__ = "credit_applications"

    id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        primary_key=True,
        default=uuid.uuid4,
    )
    user_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("users.id", ondelete="CASCADE"),
        index=True,
        nullable=False,
    )
    applicant_name: Mapped[str] = mapped_column(
        String(120),
        nullable=False,
    )

    # Core financial inputs (aligned with Give Me Some Credit features)
    age: Mapped[int] = mapped_column(Integer, nullable=False)
    monthly_income: Mapped[float] = mapped_column(Float, nullable=False)
    debt_ratio: Mapped[float] = mapped_column(Float, nullable=False)
    credit_utilization: Mapped[float] = mapped_column(Float, nullable=False)
    open_credit_lines: Mapped[int] = mapped_column(Integer, nullable=False)
    late_payments_90d: Mapped[int] = mapped_column(Integer, default=0, nullable=False)

    # Workflow & ML/LLM output fields (populated when scored in Month 2)
    status: Mapped[ApplicationStatus] = mapped_column(
        SAEnum(ApplicationStatus, name="application_status_enum"),
        default=ApplicationStatus.PENDING,
        index=True,
        nullable=False,
    )
    risk_score: Mapped[float | None] = mapped_column(Float, nullable=True)
    risk_tier: Mapped[str | None] = mapped_column(String(32), nullable=True)
    llm_memo: Mapped[str | None] = mapped_column(Text, nullable=True)

    # Audit timestamps
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default=utc_now,
        nullable=False,
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default=utc_now,
        onupdate=utc_now,
        nullable=False,
    )

    # Many-to-One back reference
    owner: Mapped["User"] = relationship(back_populates="applications")

    def __repr__(self) -> str:
        return (
            f"<CreditApplication id={self.id} applicant={self.applicant_name} "
            f"status={self.status.value}>"
        )