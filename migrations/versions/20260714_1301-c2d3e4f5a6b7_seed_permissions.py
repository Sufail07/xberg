"""seed baseline permissions and role grants

The baseline roles migration creates ``member``/``admin`` rows but never creates
any ``permissions`` or links them via ``role_permissions``. As a result every
registered user -- assigned the ``member`` role -- has an empty scope set, so any
write endpoint guarded by ``require_permissions`` (e.g. ``trading_accounts:write``
for "Add account") returns 403 "Insufficient permissions".

This seeds the resource:action permissions the API actually guards and grants
them to ``member`` (so users can operate the app) and ``admin`` (everything,
including the ``*:*`` wildcard for future capabilities). Idempotent.
"""

from __future__ import annotations

from collections.abc import Sequence

from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects.postgresql import insert as pg_insert

# revision identifiers, used by Alembic.
revision: str = "c2d3e4f5a6b7"
down_revision: str | None = "a1b2c3d4e5f6"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None

# (slug, description) for every capability the API currently guards.
_PERMISSIONS = [
    ("trading_accounts:read", "View own trading accounts and portfolio."),
    ("trading_accounts:write", "Create, update, delete own trading accounts."),
    ("broker_sync:write", "Trigger broker sync and manage sync state."),
    ("csv_import:write", "Import trades via CSV."),
    ("journal:write", "Create and edit journal entries."),
    ("trades:write", "Create, update, delete trades."),
    ("*:*", "Wildcard granting every current and future permission."),
]

# Slugs every regular member may use.
_MEMBER_PERMISSIONS = [
    "trading_accounts:read",
    "trading_accounts:write",
    "broker_sync:write",
    "csv_import:write",
    "journal:write",
    "trades:write",
]

# Admins get everything (incl. the wildcard).
_ADMIN_PERMISSIONS = [slug for slug, _ in _PERMISSIONS]


def upgrade() -> None:
    permissions = sa.table(
        "permissions",
        sa.column("slug", sa.String),
        sa.column("description", sa.String),
    )
    for slug, description in _PERMISSIONS:
        stmt = (
            pg_insert(permissions)
            .values(slug=slug, description=description)
            .on_conflict_do_nothing(index_elements=["slug"])
        )
        op.execute(stmt)

    _grant("member", _MEMBER_PERMISSIONS)
    _grant("admin", _ADMIN_PERMISSIONS)


def _grant(role_slug: str, permission_slugs: list[str]) -> None:
    """Link a role to permissions by slug (idempotent)."""
    role = sa.table("roles", sa.column("id", sa.UUID), sa.column("slug", sa.String))
    permission = sa.table(
        "permissions", sa.column("id", sa.UUID), sa.column("slug", sa.String)
    )
    rp = sa.table(
        "role_permissions",
        sa.column("role_id", sa.UUID),
        sa.column("permission_id", sa.UUID),
    )
    for slug in permission_slugs:
        stmt = (
            pg_insert(rp)
            .from_select(
                ["role_id", "permission_id"],
                sa.select(role.c.id, permission.c.id)
                .where(role.c.slug == role_slug)
                .where(permission.c.slug == slug),
            )
            .on_conflict_do_nothing(index_elements=["role_id", "permission_id"])
        )
        op.execute(stmt)


def downgrade() -> None:
    role = sa.table("roles", sa.column("id", sa.UUID), sa.column("slug", sa.String))
    permission = sa.table(
        "permissions", sa.column("id", sa.UUID), sa.column("slug", sa.String)
    )
    rp = sa.table(
        "role_permissions",
        sa.column("role_id", sa.UUID),
        sa.column("permission_id", sa.UUID),
    )
    member_id = sa.select(role.c.id).where(role.c.slug == "member")
    admin_id = sa.select(role.c.id).where(role.c.slug == "admin")
    member_perms = sa.select(permission.c.id).where(
        permission.c.slug.in_(_MEMBER_PERMISSIONS)
    )
    admin_perms = sa.select(permission.c.id).where(
        permission.c.slug.in_(_ADMIN_PERMISSIONS)
    )
    op.execute(
        rp.delete().where(
            rp.c.role_id.in_(member_id) & rp.c.permission_id.in_(member_perms)
        )
    )
    op.execute(
        rp.delete().where(
            rp.c.role_id.in_(admin_id) & rp.c.permission_id.in_(admin_perms)
        )
    )
    op.execute(
        permission.delete().where(permission.c.slug.in_([s for s, _ in _PERMISSIONS]))
    )
