"""
Script to create a test shipment for tracking demonstration
"""
from app import app, db
from models.order import Order
from models.shipment import Shipment, ShipmentEvent
from models.user import User
from datetime import datetime, timedelta
import string
import random

def generate_tracking_id():
    """Generate a unique tracking ID"""
    chars = string.ascii_uppercase + string.digits
    random_suffix = ''.join(random.choices(chars, k=8))
    return f"DEMO-{random_suffix}"

with app.app_context():
    print("=" * 60)
    print("Creating Test Shipment for Tracking Demo")
    print("=" * 60)
    
    # Get or create a test order
    # First, try to find an existing order
    test_order = Order.query.first()
    
    if not test_order:
        print("\n⚠️  No orders found in database.")
        print("Creating a test order first...")
        
        # Get or create a test user
        test_user = User.query.filter_by(is_admin=False).first()
        if not test_user:
            print("Creating test user...")
            test_user = User(
                email='test@example.com',
                first_name='Test',
                last_name='User',
                phone='1234567890',
                address='123 Test Street',
                is_admin=False
            )
            test_user.set_password('test123')
            db.session.add(test_user)
            db.session.commit()
            print(f"✓ Created test user: {test_user.email}")
        
        # Create a test order
        test_order = Order(
            user_id=test_user.id,
            status='Dispatched',
            payment_status='Successful',
            total_amount=500.00,
            created_at=datetime.utcnow()
        )
        db.session.add(test_order)
        db.session.commit()
        print(f"✓ Created test order: Order #{test_order.id}")
    else:
        print(f"✓ Using existing order: Order #{test_order.id}")
    
    # Check if shipment already exists for this order
    existing_shipment = Shipment.query.filter_by(order_id=test_order.id).first()
    
    if existing_shipment:
        print(f"\n✓ Shipment already exists!")
        print(f"  Tracking ID: {existing_shipment.tracking_id}")
        print(f"  Status: {existing_shipment.current_status}")
        print(f"\n📋 You can track this shipment using:")
        print(f"  URL: http://localhost:5001/track")
        print(f"  Tracking ID: {existing_shipment.tracking_id}")
    else:
        # Generate unique tracking ID
        tracking_id = generate_tracking_id()
        while Shipment.query.filter_by(tracking_id=tracking_id).first():
            tracking_id = generate_tracking_id()
        
        # Create shipment
        shipment = Shipment(
            order_id=test_order.id,
            carrier='MediCare Express',
            tracking_id=tracking_id,
            shipped_at=datetime.utcnow(),
            expected_at=datetime.utcnow() + timedelta(days=3),
            current_status='label_created',
            last_update_at=datetime.utcnow(),
            shipment_metadata={'created_by': 'test_script'}
        )
        db.session.add(shipment)
        db.session.flush()
        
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
        
        print(f"\n✅ Test shipment created successfully!")
        print(f"\n📋 Shipment Details:")
        print(f"  Order ID: {test_order.id}")
        print(f"  Tracking ID: {tracking_id}")
        print(f"  Status: {shipment.current_status}")
        print(f"  Carrier: {shipment.carrier}")
        print(f"  Expected Delivery: {shipment.expected_at.strftime('%Y-%m-%d %H:%M')}")
        
        print(f"\n🌐 How to Track:")
        print(f"  1. Go to: http://localhost:5001/track")
        print(f"  2. Enter Tracking ID: {tracking_id}")
        print(f"  3. Click 'Track' button")
        
        print(f"\n💡 Note:")
        print(f"  The shipment status will automatically update every 60 seconds")
        print(f"  Status progression: label_created → picked_up → in_transit → out_for_delivery → delivered")
    
    print("\n" + "=" * 60)




