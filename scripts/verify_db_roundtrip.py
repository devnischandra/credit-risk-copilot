import asyncio
from decimal import Decimal
import uuid

from sqlalchemy import select
from sqlalchemy.orm import selectinload

from app.core.database import AsyncSessionLocal
from app.models.credit_application import CreditApplication
from app.models.user import User

async def run_roundtrip_check() -> None:
    test_email = f"roundtrip_{uuid.uuid4().hex[:8]}@example.com"
    created_user_id: uuid.UUID | None = None

    print(f"1. Starting DB round-trip test with email: {test_email}")

    # --- STEP 1: INSERT USER + CREDIT APPLICATION ---
    async with AsyncSessionLocal() as session:
        async with session.begin():
            user = User(
                email=test_email,
                hashed_password="placeholder_argon2_hash_for_roundtrip_test",
                full_name="Roundtrip Test Analyst",
                role="analyst",
                is_active=True,
            )
            session.add(user)
            # flush() sends the INSERT to Postgres so user.id (UUID) is populated
            await session.flush()
            created_user_id = user.id

            application = CreditApplication(
                user_id=user.id,
                applicant_name="Jane Doe",
                age=34,
                monthly_income=8500.00,
                debt_ratio=0.28,
                credit_utilization=0.35,
                open_credit_lines=4,
                late_payments_90d=0,
            )
            session.add(application)

    print(f"2. Committed User (id={created_user_id}) and linked CreditApplication.")

    # --- STEP 2: QUERY BACK IN A FRESH SESSION ---
    async with AsyncSessionLocal() as session:
        stmt = (
            select(User)
            .where(User.email == test_email)
            .options(selectinload(User.applications))
        )
        result = await session.execute(stmt)
        fetched_user = result.scalar_one()

        assert fetched_user.id == created_user_id, "UUID mismatch!"
        assert fetched_user.created_at is not None, "Server timestamp missing!"
        assert len(fetched_user.applications) == 1, "Expected 1 linked application!"

        fetched_app = fetched_user.applications[0]
        assert fetched_app.applicant_name == "Jane Doe"
        assert fetched_app.monthly_income == 8500.0
        assert fetched_app.debt_ratio == 0.28
        assert str(fetched_app.status.value if hasattr(fetched_app.status, "value") else fetched_app.status).lower() == "pending"

        print(
            f"3. Verified read-back: user={fetched_user.email}, "
            f"created_at={fetched_user.created_at.isoformat()}, "
            f"app_id={fetched_app.id}, monthly_income={fetched_app.monthly_income}"
        )

    # --- STEP 3: CLEAN UP TEST DATA (CHILD FIRST DUE TO ON DELETE RESTRICT) ---
    async with AsyncSessionLocal() as session:
        async with session.begin():
            stmt = (
                select(User)
                .where(User.id == created_user_id)
                .options(selectinload(User.applications))
            )
            user_to_delete = (await session.execute(stmt)).scalar_one()
            for app in user_to_delete.applications:
                await session.delete(app)
            await session.flush()
            await session.delete(user_to_delete)

    print("4. Cleaned up test records cleanly. Round-trip check PASSED!")

if __name__ == "__main__":
    asyncio.run(run_roundtrip_check())