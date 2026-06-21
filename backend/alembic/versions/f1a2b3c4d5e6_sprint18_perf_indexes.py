"""sprint18 performance: indexes for admin list filter/sort columns

Adds B-tree indexes on the columns the admin control-center list endpoints
filter and ORDER BY. Foreign-key columns (company_id, recruiter_id,
candidate_id, job_offer_id) are already indexed by their model definitions; this
migration covers the remaining hot columns:

  * users.role / users.created_at                 -> /admin/users filter + sort
  * job_offers.status / job_offers.created_at      -> /admin/jobs filter + sort
  * applications.status / applications.created_at   -> /admin/applications filter + sort
  * company_profiles.created_at                     -> /admin/companies sort
  * matching_scores.score / matching_scores.created_at -> /admin/matching filter + sort

Revision ID: f1a2b3c4d5e6
Revises: 57d9ab212763
Create Date: 2026-06-21 19:30:00.000000
"""
from typing import Sequence, Union

from alembic import op

# revision identifiers, used by Alembic.
revision: str = 'f1a2b3c4d5e6'
down_revision: Union[str, None] = '57d9ab212763'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


# (index name, table, column) — created with IF NOT EXISTS so the migration is
# safe to re-run and won't clash with any index added by hand.
INDEXES = [
    ("ix_users_role", "users", "role"),
    ("ix_users_created_at", "users", "created_at"),
    ("ix_job_offers_status", "job_offers", "status"),
    ("ix_job_offers_created_at", "job_offers", "created_at"),
    ("ix_applications_status", "applications", "status"),
    ("ix_applications_created_at", "applications", "created_at"),
    ("ix_company_profiles_created_at", "company_profiles", "created_at"),
    ("ix_matching_scores_score", "matching_scores", "score"),
    ("ix_matching_scores_created_at", "matching_scores", "created_at"),
]


def upgrade() -> None:
    for name, table, column in INDEXES:
        op.execute(f'CREATE INDEX IF NOT EXISTS {name} ON {table} ({column})')


def downgrade() -> None:
    for name, _table, _column in INDEXES:
        op.execute(f'DROP INDEX IF EXISTS {name}')
