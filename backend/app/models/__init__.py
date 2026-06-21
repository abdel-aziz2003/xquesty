"""
app/models package
===================
Importing models here ensures they are registered on Base.metadata, so Alembic
(via `import app.models` in alembic/env.py) can see every table for
--autogenerate.
"""

from app.models.user import User, UserRole
from app.models.candidate import CandidateProfile
from app.models.recruiter import RecruiterProfile
from app.models.company import CompanyProfile
from app.models.job import JobOffer
from app.models.application import Application
from app.models.cv import CV
from app.models.matching import MatchingScore
from app.models.job_link import JobOfferLink
from app.models.interview import Interview
from app.models.notification import Notification
from app.models.admin_profile import AdminProfile
from app.models.api_key import ApiKey

__all__ = [
    "User", "UserRole", "CandidateProfile", "RecruiterProfile",
    "CompanyProfile", "JobOffer", "Application", "CV", "MatchingScore",
    "JobOfferLink", "Interview", "Notification", "AdminProfile", "ApiKey",
]
