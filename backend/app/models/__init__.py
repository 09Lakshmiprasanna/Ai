"""Import every model so ``Base.metadata`` is complete before ``create_all``."""

from app.models.application import Application, ApplicationStatusHistory, Document  # noqa: F401
from app.models.communication import AuditLog, Notification  # noqa: F401
from app.models.program import Program  # noqa: F401
from app.models.student import Prediction, Student  # noqa: F401
from app.models.user import User  # noqa: F401

__all__ = [
    "Application",
    "ApplicationStatusHistory",
    "AuditLog",
    "Document",
    "Notification",
    "Prediction",
    "Program",
    "Student",
    "User",
]
