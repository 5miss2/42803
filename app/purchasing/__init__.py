from flask import Blueprint

purchasing = Blueprint('purchasing', __name__)

from . import views
