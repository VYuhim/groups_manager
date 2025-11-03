import sys

from alembic.config import main as alembic_main


def migrate() -> None:
    sys.argv = ["alembic", "upgrade", "head"]
    alembic_main()


def revision() -> None:
    args = ["alembic", "revision", "--autogenerate"]
    if len(sys.argv) > 1:
        args.extend(sys.argv[1:])
    sys.argv = args
    alembic_main()


def downgrade() -> None:
    sys.argv = ["alembic", "downgrade", "-1"]
    alembic_main()

