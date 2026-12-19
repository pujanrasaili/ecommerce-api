import click

from models import db, User
from werkzeug.security import generate_password_hash
from sqlalchemy.exc import IntegrityError


def register_commands(app):

    @app.cli.command("create-admin")
    @click.option("--username", prompt=True)
    @click.option("--email", prompt=True)
    @click.password_option()
    def create_admin(username, email, password):
        """Create an administrator through trusted local access."""

        username = username.strip()
        email = email.strip().lower()

        if not 3 <= len(username) <= 80:
            raise click.ClickException("Invalid username length.")

        if not email or len(email) > 100 or "@" not in email:
            raise click.ClickException("Invalid email address.")

        if not password.strip() or not 8 <= len(password) <= 128:
            raise click.ClickException("Invalid password length.")

        if User.query.filter_by(username=username).first():
            raise click.ClickException("Username already exists.")

        if User.query.filter_by(email=email).first():
            raise click.ClickException("Email already exists.")

        user = User(
            username=username,
            email=email,
            password=generate_password_hash(password),
            role="admin"
        )

        try:
            db.session.add(user)
            db.session.commit()
        except IntegrityError:
            db.session.rollback()
            raise click.ClickException("Account details already exist.")

        click.echo("Administrator created successfully.")
