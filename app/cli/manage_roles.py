import typer

from app.core.enums import RoleName
from app.services.user import UserService
from app.uow import UnitOfWork

app = typer.Typer()


def grant_admin(email: str | None = None, username: str | None = None) -> None:
    if not email and not username:
        raise typer.BadParameter("Provide email or username")
    with UnitOfWork() as uow:
        service = UserService(uow)
        user = None
        if email:
            user = service.get_user_by_email(email)
        if not user and username:
            user = service.get_user_by_username(username)
        if not user:
            typer.echo("User not found")
            raise typer.Exit(code=1)
        service.assign_role(user, RoleName.admin)
        typer.echo("Admin role granted")


def revoke_admin(email: str | None = None, username: str | None = None) -> None:
    if not email and not username:
        raise typer.BadParameter("Provide email or username")
    with UnitOfWork() as uow:
        service = UserService(uow)
        user = None
        if email:
            user = service.get_user_by_email(email)
        if not user and username:
            user = service.get_user_by_username(username)
        if not user:
            typer.echo("User not found")
            raise typer.Exit(code=1)
        service.remove_role(user, RoleName.admin)
        typer.echo("Admin role revoked")


@app.command()
def grant_admin_cmd(email: str | None = None, username: str | None = None) -> None:
    grant_admin(email, username)


@app.command()
def revoke_admin_cmd(email: str | None = None, username: str | None = None) -> None:
    revoke_admin(email, username)


def grant_admin_cli() -> None:
    grant_admin_app = typer.Typer()
    grant_admin_app.command(name="grant-admin")(grant_admin)
    grant_admin_app()


def revoke_admin_cli() -> None:
    revoke_admin_app = typer.Typer()
    revoke_admin_app.command(name="revoke-admin")(revoke_admin)
    revoke_admin_app()


def main() -> None:
    app()


if __name__ == "__main__":
    main()


