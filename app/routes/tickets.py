from flask import Blueprint, current_app, request, url_for
from werkzeug.exceptions import BadRequest, UnsupportedMediaType

from ..services.tickets import CHOICES, validate

tickets_bp = Blueprint("tickets", __name__, url_prefix="/api/tickets")


def store():
    return current_app.extensions["tickets"]


@tickets_bp.errorhandler(ValueError)
def invalid_fields(error):
    return {"error": str(error)}, 400


@tickets_bp.errorhandler(BadRequest)
def malformed_json(error):
    return {"error": "Malformed JSON"}, 400


@tickets_bp.errorhandler(UnsupportedMediaType)
def wrong_type(error):
    return {"error": "Expected application/json"}, 415


@tickets_bp.errorhandler(KeyError)
def missing_ticket(error):
    return {"error": "Ticket not found"}, 404


@tickets_bp.get("")
def list_tickets():
    if any(key not in CHOICES for key in request.args):
        return {"error": "Filter by status or priority"}, 400
    filters = validate(request.args.to_dict()) if request.args else {}
    return store().search(filters)


@tickets_bp.post("")
def create_ticket():
    ticket = store().create(request.get_json())
    location = url_for(".get_ticket", number=ticket["id"])
    return ticket, 201, {"Location": location}


@tickets_bp.get("/<int:number>")
def get_ticket(number):
    return store().get(number)


@tickets_bp.patch("/<int:number>")
def update_ticket(number):
    return store().update(number, request.get_json())


@tickets_bp.delete("/<int:number>")
def delete_ticket(number):
    store().delete(number)
    return "", 204
