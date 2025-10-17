from __future__ import annotations

from alembic import op
import sqlalchemy as sa

revision = "0001_init"
down_revision = None
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.create_table(
        "game",
        sa.Column("id", sa.Uuid(), primary_key=True),
        sa.Column("board_size", sa.Integer(), nullable=False),
        sa.Column("created_at", sa.DateTime(), nullable=False),
        sa.Column("status", sa.String(), nullable=False),
        sa.Column("winner", sa.String(), nullable=True),
        sa.Column("expires_at", sa.DateTime(), nullable=True),
    )
    op.create_index("ix_game_status", "game", ["status"])
    op.create_index("ix_game_created_at", "game", ["created_at"])

    op.create_table(
        "move",
        sa.Column("game_id", sa.Uuid(), sa.ForeignKey("game.id"), primary_key=True),
        sa.Column("ply", sa.Integer(), primary_key=True),
        sa.Column("move", sa.JSON(), nullable=False),
        sa.Column("created_at", sa.DateTime(), nullable=False),
    )
    op.create_index("ix_move_game_ply", "move", ["game_id", "ply"], unique=True)

    op.create_table(
        "snapshot",
        sa.Column("game_id", sa.Uuid(), sa.ForeignKey("game.id"), primary_key=True),
        sa.Column("ply", sa.Integer(), primary_key=True),
        sa.Column("state", sa.JSON(), nullable=False),
        sa.Column("created_at", sa.DateTime(), nullable=False),
    )


def downgrade() -> None:
    op.drop_table("snapshot")
    op.drop_index("ix_move_game_ply", table_name="move")
    op.drop_table("move")
    op.drop_index("ix_game_created_at", table_name="game")
    op.drop_index("ix_game_status", table_name="game")
    op.drop_table("game")
