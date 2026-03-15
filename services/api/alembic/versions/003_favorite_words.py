"""添加生词本表

Revision ID: 003_favorite_words
Revises: 002_oauth_fields
Create Date: 2026-03-05

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = '003_favorite_words'
down_revision: Union[str, None] = '002_oauth_fields'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    # 创建用户生词本表
    op.create_table(
        'user_favorite_words',
        sa.Column('id', sa.Integer(), autoincrement=True, nullable=False),
        sa.Column('user_id', sa.Integer(), nullable=False),
        sa.Column('word_id', sa.Integer(), nullable=False),
        sa.Column('note', sa.Text(), nullable=True),
        sa.Column('created_at', sa.DateTime(), nullable=False, server_default=sa.text('now()')),
        sa.ForeignKeyConstraint(['user_id'], ['users.id'], ondelete='CASCADE'),
        sa.ForeignKeyConstraint(['word_id'], ['words.id'], ondelete='CASCADE'),
        sa.PrimaryKeyConstraint('id'),
    )
    # 创建唯一约束，防止重复收藏
    op.create_index(
        'ix_user_favorite_words_user_word',
        'user_favorite_words',
        ['user_id', 'word_id'],
        unique=True
    )


def downgrade() -> None:
    op.drop_index('ix_user_favorite_words_user_word', table_name='user_favorite_words')
    op.drop_table('user_favorite_words')