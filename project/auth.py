from flask import Blueprint, render_template, redirect, url_for, request, flash, current_app
from flask_security import login_required, current_user
from flask_security.utils import login_user, logout_user, hash_password, verify_password
from .models import User
from . import db, user_datastore
import logging

auth = Blueprint('auth', __name__, url_prefix='/security')

@auth.route('/login')
def login():
    if current_user.is_authenticated:
        return redirect(url_for('main.profile'))
    return render_template('security/login.html')

@auth.route('/login', methods=['POST'])
def login_post():
    email = request.form.get('email')
    password = request.form.get('password')
    user = user_datastore.find_user(email=email)
    
    if not user or not verify_password(password, user.password):
        current_app.logger.warning(f"Intento de acceso fallido: Correo {email}")
        flash('El correo o la contraseña son incorrectos.')
        return redirect(url_for('auth.login'))
    
    current_app.logger.info(f"Acceso de usuario: ID {user.id} - Correo {user.email}")
    login_user(user, remember=True)
    
    return redirect(url_for('main.profile'))


@auth.route('/register')
def register():
    return render_template('security/register.html')

@auth.route('/register', methods=['POST'])
def register_post():
    email = request.form.get('email')
    name = request.form.get('name')
    password = request.form.get('password')
    
    try:
        user = user_datastore.find_user(email=email)
        if user:
            flash('Ese correo electrónico ya existe en nuestros registros.')
            return redirect(url_for('auth.register'))
        
        user_datastore.create_user(
            name=name, 
            email=email, 
            password=hash_password(password)
        )
        db.session.commit()
        
        current_app.logger.info(f"Registro de nuevo usuario: {email}")
        
        flash('Registro completado con éxito. Por favor, inicia sesión.')
        return redirect(url_for('auth.login'))
        
    except Exception as e:
        current_app.logger.error(f"Error en proceso de registro: {str(e)}")
        return "Ocurrió un error interno", 500

@auth.route('/logout')
@login_required
def logout():
    current_app.logger.info(f"Cierre de sesión: Usuario {current_user.email}")
    logout_user()
    flash('Has cerrado sesión correctamente.')
    return redirect(url_for('main.index'))