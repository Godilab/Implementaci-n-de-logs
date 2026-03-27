import os
import logging
from flask import Flask
from flask_security import Security, SQLAlchemyUserDatastore
from werkzeug.security import generate_password_hash
from flask_sqlalchemy import SQLAlchemy

db = SQLAlchemy()

from .models import User, Role 

user_datastore = SQLAlchemyUserDatastore(db, User, Role)

def create_app():
    app = Flask(__name__)
    logging.basicConfig(
        filename='app_events.log', 
        level=logging.INFO,
        format='[%(asctime)s] %(levelname)s: %(message)s'
    )
    app.logger.info('Inicio de la aplicación Flask')

    app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
    app.config['SECRET_KEY'] = 'reemplazar_con_una_clave_estatica_y_segura'
    app.config['SQLALCHEMY_DATABASE_URI'] = 'mysql+mysqlconnector://root:root@localhost/flasksecurity'
    app.config['SECURITY_PASSWORD_HASH'] = 'pbkdf2_sha512'
    app.config['SECURITY_PASSWORD_SALT'] = 'thisissecretsalt'

    security_ext = Security(app, user_datastore)
    db.init_app(app)

    with app.app_context():
        @app.before_request
        def inicializar_datos():
            app.before_request_funcs[None].remove(inicializar_datos)
            db.create_all()
            user_datastore.find_or_create_role(name='admin', description='Administrador')
            user_datastore.find_or_create_role(name='end-user', description='Usuario regular')
            if not user_datastore.find_user(email='juan@example.com'):
                user_datastore.create_user(name='Juan Pérez', email='juan@example.com', password=generate_password_hash('password'))
            db.session.commit()

    from .auth import auth as auth_blueprint
    app.register_blueprint(auth_blueprint)
    from .main import main as main_blueprint
    app.register_blueprint(main_blueprint)

    return app