from rate_limits import limiter
from error_handlers import register_error_handlers
from flask import Flask
from config import Config
from models import db
from commands import register_commands
from flask_jwt_extended import JWTManager
from flasgger import Swagger

from auth import auth_bp
from routes.products import products_bp
from routes.cart import cart_bp
from routes.orders import orders_bp


def create_app(config_overrides=None):
    app = Flask(__name__)
    app.config.from_object(Config)

    if config_overrides:
        app.config.update(config_overrides)

    db.init_app(app)
    limiter.init_app(app)
    JWTManager(app)
    Swagger(app)

    app.register_blueprint(auth_bp)
    app.register_blueprint(products_bp)
    app.register_blueprint(cart_bp)
    app.register_blueprint(orders_bp)

    register_commands(app)
    register_error_handlers(app)

    return app


app = create_app()


if __name__ == "__main__":
    with app.app_context():
        db.create_all()

    app.run(debug=False)
