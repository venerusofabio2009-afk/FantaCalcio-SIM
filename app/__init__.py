from flask import Flask
from flask_sqlalchemy import SQLAlchemy
from flask_jwt_extended import JWTManager
import os

db = SQLAlchemy()

def create_app():
    app = Flask(__name__, template_folder='templates', static_folder='static')
    app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///fanta.db'
    app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
    app.config['JWT_SECRET_KEY'] = os.environ.get('JWT_SECRET', 'dev_jwt_secret')
    db.init_app(app)

    jwt = JWTManager()
    jwt.init_app(app)

    with app.app_context():
        from . import models, api  # noqa: F401
        db.create_all()
        app.register_blueprint(api.bp)

    return app
