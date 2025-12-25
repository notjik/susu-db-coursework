from flask import Blueprint
bp = Blueprint("employee", __name__, template_folder="templates")
from app.employee import routes  # noqa