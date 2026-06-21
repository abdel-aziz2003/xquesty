"""recruiter avatar + job disable/archive + link regenerate

Recruiter Dashboard / Job Sharing / Applicants upgrade (Sprints 6, 7, 10, 11).

Adds:
  * recruiter_profiles.profile_picture_url  (nullable) — uploaded avatar path/URL
  * recruiter_profiles.gender               (nullable) — drives fallback avatar
  * job_offers.is_active                     (NOT NULL, server_default true) —
        soft disable toggle. Because job_offers may already hold rows, the column
        is added WITH a server_default so existing rows backfill to TRUE; the
        default stays so future inserts without the value still work.
  * job_offers.archived_at                   (nullable) — archive timestamp
  * job_offer_links.regenerated_at           (nullable) — last slug regeneration

Revision ID: b2d4f6a8c1e3
Revises: a1c2e3f4d5b6
Create Date: 2026-06-21 19:00:00.000000
"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = 'b2d4f6a8c1e3'
down_revision: Union[str, None] = 'a1c2e3f4d5b6'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.add_column(
        'recruiter_profiles',
        sa.Column('profile_picture_url', sa.String(length=500), nullable=True),
    )
    op.add_column(
        'recruiter_profiles',
        sa.Column('gender', sa.String(length=20), nullable=True),
    )
    op.add_column(
        'job_offers',
        sa.Column(
            'is_active', sa.Boolean(), nullable=False, server_default=sa.true()
        ),
    )
    op.add_column(
        'job_offers',
        sa.Column('archived_at', sa.DateTime(timezone=True), nullable=True),
    )
    op.add_column(
        'job_offer_links',
        sa.Column('regenerated_at', sa.DateTime(timezone=True), nullable=True),
    )


def downgrade() -> None:
    op.drop_column('job_offer_links', 'regenerated_at')
    op.drop_column('job_offers', 'archived_at')
    op.drop_column('job_offers', 'is_active')
    op.drop_column('recruiter_profiles', 'gender')
    op.drop_column('recruiter_profiles', 'profile_picture_url')
