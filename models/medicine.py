from models import db

class Medicine(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    description = db.Column(db.Text)
    stock = db.Column(db.Integer, default=0)
    price = db.Column(db.Float, nullable=False)
    prescription_required = db.Column(db.Boolean, default=False)  # Whether prescription is needed
