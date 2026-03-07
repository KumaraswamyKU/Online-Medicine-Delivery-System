from models import db
from datetime import datetime

class Prescription(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    filename = db.Column(db.String(200), nullable=False)
    status = db.Column(db.String(50), default='Pending')  # Pending, Valid, Invalid
    admin_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=True)  # Admin who verified
    verified_at = db.Column(db.DateTime, nullable=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    notes = db.Column(db.Text)  # Admin notes on verification
    
    # Relationships
    user = db.relationship('User', foreign_keys=[user_id], backref='prescriptions')
    verifier = db.relationship('User', foreign_keys=[admin_id])

