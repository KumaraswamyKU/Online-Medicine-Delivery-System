from models import db
from werkzeug.security import generate_password_hash, check_password_hash
from datetime import datetime

class User(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    email = db.Column(db.String(120), unique=True, nullable=False)
    password_hash = db.Column(db.String(128), nullable=False)
    first_name = db.Column(db.String(50), nullable=True)  # Made nullable for migration
    last_name = db.Column(db.String(50), nullable=True)  # Made nullable for migration
    phone = db.Column(db.String(20), nullable=True)  # Made nullable for migration
    address = db.Column(db.String(255), nullable=True)  # Made nullable for migration
    name = db.Column(db.String(100), nullable=True)  # Keep old field for backward compatibility
    is_admin = db.Column(db.Boolean, default=False)
    last_login = db.Column(db.DateTime)
    last_seen_at = db.Column(db.DateTime)  # Track user activity
    is_active = db.Column(db.Boolean, default=True)

    def set_password(self, password):
        self.password_hash = generate_password_hash(password)

    def check_password(self, password):
        return check_password_hash(self.password_hash, password)

    def update_last_seen(self):
        self.last_seen_at = datetime.utcnow()
        db.session.commit()
    
    @property
    def full_name(self):
        """Return full name as first_name + last_name, or fallback to name field"""
        if self.first_name and self.last_name:
            return f"{self.first_name} {self.last_name}".strip()
        elif self.first_name:
            return self.first_name
        elif hasattr(self, 'name') and self.name:
            return self.name
        else:
            return 'N/A'
