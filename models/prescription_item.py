from models import db


class PrescriptionItem(db.Model):
	id = db.Column(db.Integer, primary_key=True)
	prescription_id = db.Column(db.Integer, db.ForeignKey('prescription.id'), nullable=False)
	requested_name = db.Column(db.String(120), nullable=False)
	medicine_id = db.Column(db.Integer, db.ForeignKey('medicine.id'), nullable=True)
	available = db.Column(db.Boolean, default=False)
	in_stock = db.Column(db.Boolean, default=False)
	# Relationship for convenient access in templates
	medicine = db.relationship('Medicine')





