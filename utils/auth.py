from functools import wraps
from flask import session, redirect, url_for, flash

def login_required(f):
    @wraps(f)
    def wrap(*args, **kwargs):
        # Block access if not logged in as a regular user (admins should not hit user pages)
        if 'user_id' not in session:
            flash("Please login first.", "warning")
            return redirect(url_for('user.login'))
        if session.get('is_admin'):
            flash("You're logged in as admin. User pages are not accessible.", "warning")
            return redirect(url_for('admin.dashboard'))
        return f(*args, **kwargs)
    return wrap

def admin_required(f):
    @wraps(f)
    def wrap(*args, **kwargs):
        if not session.get('is_admin'):
            flash("Admin access required.", "danger")
            return redirect(url_for('admin.login'))
        return f(*args, **kwargs)
    return wrap
