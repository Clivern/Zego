"""Create the options table and seed its defaults.

Revision ID: 0001
Revises:
Create Date: 2026-12-15
"""

from collections.abc import Sequence
from datetime import datetime, timezone

import sqlalchemy as sa
from alembic import op

# revision identifiers, used by Alembic.
revision: str = "0001"
down_revision: str | None = None
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None

DEFAULT_OPTIONS = [
    ("app.name", "ZEGO"),
    ("app.version", "0.1.0"),
    ("feature.database", True),
    ("feature.workers", False),
    ("log.level", "INFO"),
]


def upgrade() -> None:
    """Create the options table with a unique key, then insert the default options."""
    options = op.create_table(
        "options",
        sa.Column("id", sa.String(length=36), primary_key=True),
        sa.Column("key", sa.String(length=60), nullable=False),
        sa.Column("value", sa.JSON(), nullable=True),
        sa.Column("created_at", sa.DateTime(), nullable=False),
        sa.Column("updated_at", sa.DateTime(), nullable=False),
    )
    op.create_index("ix_options_key", "options", ["key"], unique=True)

    now = datetime.now(timezone.utc).replace(tzinfo=None)
    op.bulk_insert(
        options,
        [
            {
                "id": f"00000000-0000-0000-0000-00000000000{index}",
                "key": key,
                "value": value,
                "created_at": now,
                "updated_at": now,
            }
            for index, (key, value) in enumerate(DEFAULT_OPTIONS, start=1)
        ],
    )


def downgrade() -> None:
    """Drop the options table."""
    op.drop_index("ix_options_key", table_name="options")
    op.drop_table("options")
