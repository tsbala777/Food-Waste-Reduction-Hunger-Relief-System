from functools import wraps
from flask import Blueprint, render_template, request, redirect, url_for, flash, abort
from flask_login import login_user, login_required, logout_user, current_user
from models import db, User

auth_bp = Blueprint('auth', __name__)


def role_required(role):
    """Decorator to require a specific user role.

    Usage: @role_required('admin') or @role_required(['admin', 'ngo'])
    """
    def decorator(f):
        @wraps(f)
        def wrapper(*args, **kwargs):
            if not current_user.is_authenticated:
                return redirect(url_for('auth.login'))

            allowed = role if isinstance(role, (list, tuple)) else [role]
            if current_user.role not in allowed:
                # Forbidden
                abort(403)

            return f(*args, **kwargs)

        return wrapper

    return decorator


@auth_bp.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        username = request.form.get('username')
        password = request.form.get('password')

        user = User.query.filter((User.username == username) | (User.email == username)).first()
        if user and user.check_password(password):
            login_user(user)
            try:
                user.update_last_login()
            except Exception:
                # Non-fatal if DB commit fails here
                pass

            next_page = request.args.get('next') or url_for('auth.dashboard')
            return redirect(next_page)

        flash('Invalid username/email or password', 'danger')

    return render_template('auth/login.html')


@auth_bp.route('/logout')
@login_required
def logout():
    logout_user()
    return redirect(url_for('home'))


@auth_bp.route('/signup', methods=['GET', 'POST'])
def signup():
    if request.method == 'POST':
        username = request.form.get('username')
        email = request.form.get('email')
        full_name = request.form.get('full_name') or username
        password = request.form.get('password')
        role = request.form.get('role') or 'donor'

        # Basic validation
        if not username or not email or not password:
            flash('Username, email and password are required.', 'danger')
            return render_template('auth/signup.html')

        if User.query.filter((User.username == username) | (User.email == email)).first():
            flash('User with that username or email already exists.', 'warning')
            return render_template('auth/signup.html')

        user = User(username=username, email=email, full_name=full_name, role=role)
        user.set_password(password)
        db.session.add(user)
        db.session.commit()

        flash('Account created successfully. Please log in.', 'success')
        return redirect(url_for('auth.login'))

    return render_template('auth/signup.html')


@auth_bp.route('/dashboard')
@login_required
def dashboard():
    # Redirect users to their role-specific dashboard defined in main app
    role = current_user.role
    if role == 'admin':
        return redirect(url_for('admin_dashboard'))
    elif role == 'donor':
        return redirect(url_for('user_dashboard'))
    elif role == 'ngo':
        return redirect(url_for('ngo_dashboard'))

    # Fallback: show profile
    return render_template('auth/profile.html', user=current_user)


@auth_bp.route('/profile')
@login_required
def profile():
    return render_template('auth/profile.html', user=current_user)
