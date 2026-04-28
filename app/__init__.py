from flask import Flask
from flask_sqlalchemy import SQLAlchemy
from flask_login import LoginManager
from config import config

db = SQLAlchemy()
login_manager = LoginManager()
login_manager.login_view = 'auth.login'

def create_app(config_name):
    app = Flask(__name__)
    app.config.from_object(config[config_name])
    config[config_name].init_app(app)
    
    db.init_app(app)
    login_manager.init_app(app)
    
    from .main import main as main_blueprint
    app.register_blueprint(main_blueprint)
    
    from .auth import auth as auth_blueprint
    app.register_blueprint(auth_blueprint, url_prefix='/auth')
    
    from .inventory import inventory as inventory_blueprint
    app.register_blueprint(inventory_blueprint, url_prefix='/inventory')
    
    from .purchasing import purchasing as purchasing_blueprint
    app.register_blueprint(purchasing_blueprint, url_prefix='/purchasing')
    
    from .alerts import alerts as alerts_blueprint
    app.register_blueprint(alerts_blueprint, url_prefix='/alerts')
    
    from .reports import reports as reports_blueprint
    app.register_blueprint(reports_blueprint, url_prefix='/reports')
    
    from .users import users as users_blueprint
    app.register_blueprint(users_blueprint, url_prefix='/users')
    
    return app
