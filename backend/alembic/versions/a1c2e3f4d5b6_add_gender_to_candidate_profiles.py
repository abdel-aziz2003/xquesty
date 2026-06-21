"""add gender to candidate_profiles

Adds an optional `gender` column to candidate_profiles. It drives the fallback
avatar (male / female / generic) shown when a candidate has not uploaded a
profile picture (Sprint 12 — Candidate Dashboard & Settings upgrade).

The column is nullable, so adding it to a populated table is safe and needs no
server_default (existing rows simply get NULL).

Revision ID: a1c2e3f4d5b6
Revises: 6e3bd8c7df68
Create Date: 2026-06-21 18:05:00.000000
"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = 'a1c2e3f4d5b6'
down_revision: Union[str, None] = '6e3bd8c7df68'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.add_column(
        'candidate_profiles',
        sa.Column('gender', sa.String(length=20), nullable=True),
    )


def downgrade() -> None:
    op.drop_column('candidate_profiles', 'gender')
