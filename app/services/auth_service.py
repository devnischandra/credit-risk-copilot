from fastapi import HTTPException, status
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.security import hash_password
from app.models.user import User
from app.schemas.auth import UserRegisterRequest

async def register_user(db: AsyncSession, payload: UserRegisterRequest) -> User:
    normalized_email = payload.email.strip().lower()

    # 1. Fast indexed lookup for duplicate email
    existing_stmt = select(User).where(User.email == normalized_email)
    result = await db.execute(existing_stmt)
    if result.scalar_one_or_none() is not None:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="A user with this email already exists.",
        )

    # 2. Construct User ORM instance with Argon2id hash (never store plaintext)
    new_user = User(
        email=normalized_email,
        full_name=payload.full_name.strip(),
        hashed_password=hash_password(payload.password),
    )

    db.add(new_user)
    try:
        await db.commit()
    except IntegrityError:
        # Handles concurrent race condition if two requests insert the same email simultaneously
        await db.rollback()
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="A user with this email already exists.",
        )

    await db.refresh(new_user)
    return new_user