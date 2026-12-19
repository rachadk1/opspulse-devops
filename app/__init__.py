from time import perf_counter

from flask import Flask, g, request

from config import settings

from .routes.main import main_bp
from .routes.health import health_bp
from .routes.tickets import tickets_bp
from .services.tickets import TicketStore


def create_app(engine=None):
    app = Flask(__name__)
    app.config.update(settings())
    app.logger.setLevel(app.config["LOG_LEVEL"])

    @app.before_request
    def start_timer():
        g.started = perf_counter()

    @app.after_request
    def log_request(response):
        elapsed = (perf_counter() - g.started) * 1000
        log = app.logger.info
        if response.status_code >= 500:
            log = app.logger.error
        elif response.status_code >= 400:
            log = app.logger.warning
        log("method=%s route=%s status=%d duration_ms=%.2f",
            request.method, request.url_rule or "unmatched", response.status_code, elapsed)
        return response

    app.register_blueprint(main_bp)
    app.extensions["tickets"] = TicketStore(engine)

    from sqlalchemy.exc import SQLAlchemyError

    @app.errorhandler(SQLAlchemyError)
    def database_error(error):
        return {"error": "Database unavailable"}, 503

    @app.get("/ready")
    def ready():
        app.extensions["tickets"].probe()
        return {"status": "ready"}
    app.register_blueprint(health_bp)
    app.register_blueprint(tickets_bp)
    return app
