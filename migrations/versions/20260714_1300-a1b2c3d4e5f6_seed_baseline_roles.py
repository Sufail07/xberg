"""seed baseline roles

Seeds the system RBAC roles the auth flow depends on. Registration assigns the
``member`` role to every new user; without these rows ``get_by_slug`` returns
None and the role is silently skipped. Idempotent via ON CONFLICT.

Revision ID: a1b2c3d4e5f6
Revises: b9175a87e21d
Create Date: 2026-07-14 13:00:00.000000+00:00

"""
from __future__ import annotations

from collections.abc import Sequence

from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects.postgresql import insert as pg_insert

# revision identifiers, used by Alembic.
revision: str = "a1b2c3d4e5f6"
down_revision: str | None = "b9175a87e21d"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None

_ROLES = [
    ("member", "Member", "Default role for every registered user.", True),
    ("admin", "Administrator", "Full administrative access.", True),
]


def upgrade() -> None:
    roles = sa.table(
        "roles",
        sa.column("slug", sa.String),
        sa.column("name", sa.String),
        sa.column("description", sa.String),
        sa.column("is_system", sa.Boolean),
    )
    for slug, name, description, is_system in _ROLES:
        stmt = (
            pg_insert(roles)
            .values(slug=slug, name=name, description=description, is_system=is_system)
            .on_conflict_do_nothing(index_elements=["slug"])
        )
        op.execute(stmt)


def downgrade() -> None:
    op.execute(sa.text("DELETE FROM roles WHERE slug IN ('member', 'admin')"))
