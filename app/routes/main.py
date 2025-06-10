from flask import Blueprint, render_template, Response, request

main_bp = Blueprint('main', __name__)

@main_bp.route('/')
def index():
    """Renders the main application page."""
    return render_template('index.html')

