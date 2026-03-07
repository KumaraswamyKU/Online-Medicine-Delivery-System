"""
Shipment and ShipmentEvent Models for Order Tracking
"""
from models import db
from datetime import datetime, timedelta
from sqlalchemy import JSON


class Shipment(db.Model):
    """
    Shipment model to track order deliveries
    """
    __tablename__ = 'shipment'
    
    id = db.Column(db.Integer, primary_key=True)
    order_id = db.Column(db.Integer, db.ForeignKey('order.id'), nullable=False, unique=True)
    carrier = db.Column(db.String(100), nullable=False, default='MediCare Express')
    tracking_id = db.Column(db.String(100), nullable=False, unique=True)
    shipped_at = db.Column(db.DateTime, default=datetime.utcnow)
    expected_at = db.Column(db.DateTime, nullable=False)
    current_status = db.Column(db.String(50), nullable=False, default='label_created')
    last_update_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    shipment_metadata = db.Column(JSON, default=dict)
    
    # Relationships
    order = db.relationship('Order', backref='shipment', uselist=False)
    events = db.relationship('ShipmentEvent', back_populates='shipment', cascade='all, delete-orphan', order_by='ShipmentEvent.created_at')
    
    # Allowed status values
    ALLOWED_STATUSES = [
        'label_created',
        'picked_up',
        'in_transit',
        'out_for_delivery',
        'delivered',
        'cancelled',
        'exception'
    ]
    
    def __init__(self, **kwargs):
        super(Shipment, self).__init__(**kwargs)
        # Set expected_at to 3 days from now if not provided
        if not self.expected_at:
            self.expected_at = datetime.utcnow() + timedelta(days=3)
    
    def to_dict(self):
        """Convert shipment to dictionary for JSON responses"""
        return {
            'id': self.id,
            'order_id': self.order_id,
            'carrier': self.carrier,
            'tracking_id': self.tracking_id,
            'shipped_at': self.shipped_at.isoformat() if self.shipped_at else None,
            'expected_at': self.expected_at.isoformat() if self.expected_at else None,
            'current_status': self.current_status,
            'last_update_at': self.last_update_at.isoformat() if self.last_update_at else None,
            'metadata': self.shipment_metadata or {}
        }
    
    def __repr__(self):
        return f'<Shipment {self.tracking_id} - {self.current_status}>'


class ShipmentEvent(db.Model):
    """
    ShipmentEvent model to log all status changes and events
    """
    __tablename__ = 'shipment_event'
    
    id = db.Column(db.Integer, primary_key=True)
    shipment_id = db.Column(db.Integer, db.ForeignKey('shipment.id'), nullable=False)
    status = db.Column(db.String(50), nullable=False)
    message = db.Column(db.String(500))
    location = db.Column(db.String(200))
    created_at = db.Column(db.DateTime, default=datetime.utcnow, nullable=False)
    
    # Relationships
    shipment = db.relationship('Shipment', back_populates='events')
    
    def to_dict(self):
        """Convert event to dictionary for JSON responses"""
        return {
            'id': self.id,
            'shipment_id': self.shipment_id,
            'status': self.status,
            'message': self.message,
            'location': self.location,
            'created_at': self.created_at.isoformat() if self.created_at else None
        }
    
    def __repr__(self):
        return f'<ShipmentEvent {self.status} at {self.created_at}>'

