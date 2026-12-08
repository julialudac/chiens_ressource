"""seed initial traits

Revision ID: f75a65359ab3
Revises: 11cb07ff095a
Create Date: 2026-12-08 22:24:33.389929

"""

from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa
import sqlmodel


# revision identifiers, used by Alembic.
revision: str = "f75a65359ab3"
down_revision: Union[str, Sequence[str], None] = "11cb07ff095a"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


trait_table = sa.table(
    "trait",
    sa.column("name", sa.String),
    sa.column("color", sa.String),
    sa.column("kind", sa.String),
)

CHARACTERS = [
    ("calme", "#64B5F6"),
    ("indépendant", "#9575CD"),
    ("joueur avec l'homme", "#4DB6AC"),
    ("joueur avec les chiens +", "#AED581"),
    ("joueur avec les chiens +++", "#7CB342"),
    ("excité", "#FFD54F"),
    ("actif", "#FFB300"),
    ("soumis", "#B0BEC5"),
    ("dominant", "#EF6C00"),
    ("proche de l'homme", "#F06292"),
    ("bien codé", "#1B5E20"),
    ("a du répondant", "#8D6E63"),
    ("gourmand", "#BA68C8"),
    ("sociable", "#43A047"),
]

PROBLEMS = [
    ("harceleur", "#D84315"),
    ("réactif", "#E53935"),
    ("agressif chiens", "#C62828"),
    ("agressif humains", "#B71C1C"),
    ("agressif mâles entiers", "#AD1457"),
    ("agressif femelles", "#6A1B9A"),
    ("réactif chiens", "#FF7043"),
    ("craintif", "#1A237E"),
    ("hyperattaché", "#1A237E"),
]


def upgrade() -> None:
    """Upgrade schema."""
    op.bulk_insert(
        trait_table,
        [
            {"name": name, "color": color, "kind": "character"}
            for name, color in CHARACTERS
        ]
        + [
            {"name": name, "color": color, "kind": "problem"}
            for name, color in PROBLEMS
        ],
    )


def downgrade() -> None:
    """Downgrade schema."""
    names = [name for name, _ in CHARACTERS + PROBLEMS]
    op.execute(trait_table.delete().where(trait_table.c.name.in_(names)))
