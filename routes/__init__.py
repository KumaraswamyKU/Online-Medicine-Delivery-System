# routes/__init__.py

from .user_routes import user_bp
from .admin_routes import admin_bp

# Optionally, you can define a function to register all blueprints in the app

def register_routes(app):
    app.register_blueprint(user_bp, url_prefix='/user')
    app.register_blueprint(admin_bp, url_prefix='/admin')
