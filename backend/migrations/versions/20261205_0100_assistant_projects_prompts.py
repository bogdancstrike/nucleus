"""assistant projects and saved prompts

Revision: c41e7a2b9d05
Parent:   a7c4e2f91b30
Created:  2026-12-05 01:00:00+00:00

Two tables, `assistant_projects` (a set of conversations with instructions of
its own) and `assistant_prompts` (a person's reusable prompts), and a nullable
`project_id` on `assistant_conversations` that is set to NULL when its project
is deleted. Every existing conversation stays unfiled.
"""

from __future__ import annotations

from alembic import op
import sqlalchemy as sa

revision: str = "c41e7a2b9d05"
down_revision: str | None = "a7c4e2f91b30"
branch_labels: str | None = None
depends_on: str | None = None

def upgrade() -> None:
    op.create_table('assistant_projects',
    sa.Column('id', sa.UUID(), server_default=sa.text('gen_random_uuid()'), nullable=False),
    sa.Column('user_id', sa.UUID(), nullable=False),
    sa.Column('name', sa.String(length=80), nullable=False),
    sa.Column('instructions', sa.Text(), nullable=False),
    sa.Column('created_at', sa.DateTime(timezone=True), server_default=sa.text('now()'), nullable=False),
    sa.Column('updated_at', sa.DateTime(timezone=True), server_default=sa.text('now()'), nullable=False),
    sa.ForeignKeyConstraint(['user_id'], ['users.id'], name=op.f('fk_assistant_projects_user_id_users'),
                            ondelete='CASCADE'),
    sa.PrimaryKeyConstraint('id', name=op.f('pk_assistant_projects')),
    )
    op.create_index('ix_assistant_projects_user', 'assistant_projects', ['user_id', 'updated_at'], unique=False)
    op.create_index(op.f('ix_assistant_projects_created_at'), 'assistant_projects', ['created_at'], unique=False)
    op.create_table('assistant_prompts',
    sa.Column('id', sa.UUID(), server_default=sa.text('gen_random_uuid()'), nullable=False),
    sa.Column('user_id', sa.UUID(), nullable=False),
    sa.Column('title', sa.String(length=80), nullable=False),
    sa.Column('text', sa.Text(), nullable=False),
    sa.Column('created_at', sa.DateTime(timezone=True), server_default=sa.text('now()'), nullable=False),
    sa.Column('used_at', sa.DateTime(timezone=True), nullable=True),
    sa.ForeignKeyConstraint(['user_id'], ['users.id'], name=op.f('fk_assistant_prompts_user_id_users'),
                            ondelete='CASCADE'),
    sa.PrimaryKeyConstraint('id', name=op.f('pk_assistant_prompts')),
    )
    op.create_index('ix_assistant_prompts_user', 'assistant_prompts', ['user_id', 'used_at'], unique=False)
    op.add_column('assistant_conversations', sa.Column('project_id', sa.UUID(), nullable=True))
    op.create_foreign_key(op.f('fk_assistant_conversations_project_id_assistant_projects'),
                          'assistant_conversations', 'assistant_projects', ['project_id'], ['id'],
                          ondelete='SET NULL')
    op.create_index(op.f('ix_assistant_conversations_project_id'), 'assistant_conversations', ['project_id'],
                    unique=False)


def downgrade() -> None:
    op.drop_index("ix_assistant_conversations_project_id", table_name="assistant_conversations")
    op.drop_constraint("fk_assistant_conversations_project_id_assistant_projects", "assistant_conversations",
                       type_="foreignkey")
    op.drop_column("assistant_conversations", "project_id")
    op.drop_table("assistant_prompts")
    op.drop_table("assistant_projects")
