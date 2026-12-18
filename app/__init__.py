from flask import Flask

from .routes.main import main_bp
from .routes.health import health_bp
from .routes.tickets import tickets_bp
from .services.tickets import TicketStore


def create_app():
    app = Flask(__name__)
    app.register_blueprint(main_bp)
    app.extensions["tickets"] = TicketStore()
    app.register_blueprint(health_bp)
    app.register_blueprint(tickets_bp)
    return app
