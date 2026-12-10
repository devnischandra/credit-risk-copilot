from app.core.database import Base
from app.models.credit_application import ApplicationStatus, CreditApplication
from app.models.user import User, UserRole

# Explicitly declare public exports for `from app.models import *`
__all__ = [
    "Base",
    "User",
    "UserRole",
    "CreditApplication",
    "ApplicationStatus",
]