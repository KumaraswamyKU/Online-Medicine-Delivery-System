"""
Shipment & Order Tracking Routes
Handles shipment creation, status updates, and order tracking
"""
from flask import Blueprint, request, jsonify, current_app
from models import db
from models.order import Order
from models.shipment import Shipment, ShipmentEvent
from datetime import datetime, timedelta
import string
import random

shipment_bp = Blueprint('shipment', __name__)


def generate_tracking_id():
    """Generate a unique tracking ID in format: DEMO-XXXXXXXX"""
    chars = string.ascii_uppercase + string.digits
    random_suffix = ''.join(random.choices(chars, k=8))
    return f"DEMO-{random_suffix}"


@shipment_bp.route('/orders/<int:order_id>/shipment', methods=['POST'])
def create_shipment(order_id):
    """
    Create a new shipment for an order
    POST /orders/<order_id>/shipment
    
    Request body (optional):
    {
        "carrier": "MediCare Express",
        "expected_days": 3
    }
    """
    try:
        # Check if order exists
        order = Order.query.get_or_404(order_id)
        
        # Check if shipment already exists
        existing_shipment = Shipment.query.filter_by(order_id=order_id).first()
        if existing_shipment:
            return jsonify({
                'error': 'Shipment already exists for this order',
                'shipment': existing_shipment.to_dict()
            }), 400
        
        # Get request data
        data = request.get_json() or {}
        carrier = data.get('carrier', 'MediCare Express')
        expected_days = data.get('expected_days', 3)
        
        # Generate unique tracking ID
        tracking_id = generate_tracking_id()
        while Shipment.query.filter_by(tracking_id=tracking_id).first():
            tracking_id = generate_tracking_id()
        
        # Create shipment
        shipment = Shipment(
            order_id=order_id,
            carrier=carrier,
            tracking_id=tracking_id,
            shipped_at=datetime.utcnow(),
            expected_at=datetime.utcnow() + timedelta(days=expected_days),
            current_status='label_created',
            last_update_at=datetime.utcnow(),
            shipment_metadata={'created_by': 'system'}
        )
        
        db.session.add(shipment)
        db.session.flush()  # Get shipment.id
        
        # Create initial event
        event = ShipmentEvent(
            shipment_id=shipment.id,
            status='label_created',
            message='Shipment label created and ready for pickup',
            location='Warehouse',
            created_at=datetime.utcnow()
        )
        db.session.add(event)
        db.session.commit()
        
        return jsonify({
            'success': True,
            'message': 'Shipment created successfully',
            'shipment': shipment.to_dict()
        }), 201
        
    except Exception as e:
        db.session.rollback()
        current_app.logger.error(f"Error creating shipment: {str(e)}", exc_info=True)
        return jsonify({
            'error': 'Failed to create shipment',
            'message': str(e)
        }), 500


@shipment_bp.route('/shipment/<int:shipment_id>/status', methods=['POST'])
def update_shipment_status(shipment_id):
    """
    Update shipment status
    POST /shipment/<shipment_id>/status
    
    Request body:
    {
        "status": "picked_up",
        "message": "Package picked up by carrier",
        "location": "Distribution Center"
    }
    """
    try:
        shipment = Shipment.query.get_or_404(shipment_id)
        data = request.get_json() or {}
        
        new_status = data.get('status')
        message = data.get('message', '')
        location = data.get('location', '')
        
        if not new_status:
            return jsonify({
                'error': 'Status is required'
            }), 400
        
        # Validate status
        if new_status not in Shipment.ALLOWED_STATUSES:
            return jsonify({
                'error': f'Invalid status. Allowed values: {Shipment.ALLOWED_STATUSES}'
            }), 400
        
        # Update shipment
        old_status = shipment.current_status
        shipment.current_status = new_status
        shipment.last_update_at = datetime.utcnow()
        
        # Create event
        event = ShipmentEvent(
            shipment_id=shipment.id,
            status=new_status,
            message=message or f'Status changed from {old_status} to {new_status}',
            location=location,
            created_at=datetime.utcnow()
        )
        db.session.add(event)
        db.session.commit()
        
        return jsonify({
            'success': True,
            'message': 'Shipment status updated',
            'shipment': shipment.to_dict()
        }), 200
        
    except Exception as e:
        db.session.rollback()
        current_app.logger.error(f"Error updating shipment status: {str(e)}", exc_info=True)
        return jsonify({
            'error': 'Failed to update shipment status',
            'message': str(e)
        }), 500


@shipment_bp.route('/orders/<int:order_id>', methods=['GET'])
def get_order_with_shipment(order_id):
    """
    Get order details with shipment information and events
    GET /orders/<order_id>
    """
    try:
        order = Order.query.get_or_404(order_id)
        
        # Get shipment if exists
        shipment = Shipment.query.filter_by(order_id=order_id).first()
        
        # Build response
        response = {
            'order': {
                'id': order.id,
                'user_id': order.user_id,
                'status': order.status,
                'payment_status': order.payment_status,
                'total_amount': float(order.total_amount),
                'created_at': order.created_at.isoformat() if order.created_at else None
            },
            'shipment': shipment.to_dict() if shipment else None,
            'shipment_events': []
        }
        
        # Get shipment events if shipment exists
        if shipment:
            events = ShipmentEvent.query.filter_by(shipment_id=shipment.id)\
                .order_by(ShipmentEvent.created_at.asc()).all()
            response['shipment_events'] = [event.to_dict() for event in events]
        
        return jsonify(response), 200
        
    except Exception as e:
        current_app.logger.error(f"Error fetching order: {str(e)}", exc_info=True)
        return jsonify({
            'error': 'Failed to fetch order details',
            'message': str(e)
        }), 500


@shipment_bp.route('/shipment/tracking/<tracking_id>', methods=['GET'])
def track_by_id(tracking_id):
    """
    Track shipment by tracking ID
    GET /shipment/tracking/<tracking_id>
    """
    try:
        shipment = Shipment.query.filter_by(tracking_id=tracking_id).first()
        
        if not shipment:
            return jsonify({
                'error': 'Tracking ID not found',
                'message': f'No shipment found with tracking ID: {tracking_id}'
            }), 404
        
        # Get order
        order = Order.query.get(shipment.order_id)
        
        # Get events
        events = ShipmentEvent.query.filter_by(shipment_id=shipment.id)\
            .order_by(ShipmentEvent.created_at.asc()).all()
        
        return jsonify({
            'shipment': shipment.to_dict(),
            'order': {
                'id': order.id,
                'status': order.status,
                'total_amount': float(order.total_amount)
            } if order else None,
            'events': [event.to_dict() for event in events]
        }), 200
        
    except Exception as e:
        current_app.logger.error(f"Error tracking shipment: {str(e)}", exc_info=True)
        return jsonify({
            'error': 'Failed to track shipment',
            'message': str(e)
        }), 500

