from flask import Flask, redirect, url_for, session, render_template
from config import Config
from models import db
from models.medicine import Medicine
from routes.user_routes import user_bp
from routes.admin_routes import admin_bp
from routes.shipment_routes import shipment_bp
from services.shipment_scheduler import start_scheduler
import os
import logging

app = Flask(__name__)
app.config.from_object(Config)

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)

# Create upload folder if not exists
os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)

db.init_app(app)

# Register blueprints
app.register_blueprint(user_bp, url_prefix='/user')
app.register_blueprint(admin_bp, url_prefix='/admin')
app.register_blueprint(shipment_bp, url_prefix='/shipment')

with app.app_context():
    db.create_all()
    
    # Ensure database schema is up to date
    try:
        from sqlalchemy import inspect, text
        inspector = inspect(db.engine)
        columns = [col['name'] for col in inspector.get_columns('user')]
        
        # Add missing columns if they don't exist
        if 'first_name' not in columns:
            with db.engine.connect() as conn:
                conn.execute(text("ALTER TABLE user ADD COLUMN first_name VARCHAR(50)"))
                conn.commit()
        
        if 'last_name' not in columns:
            with db.engine.connect() as conn:
                conn.execute(text("ALTER TABLE user ADD COLUMN last_name VARCHAR(50)"))
                conn.commit()
        
        if 'phone' not in columns:
            with db.engine.connect() as conn:
                conn.execute(text("ALTER TABLE user ADD COLUMN phone VARCHAR(20)"))
                conn.commit()
        
        if 'address' not in columns:
            with db.engine.connect() as conn:
                conn.execute(text("ALTER TABLE user ADD COLUMN address VARCHAR(255)"))
                conn.commit()
        
        if 'name' not in columns:
            with db.engine.connect() as conn:
                conn.execute(text("ALTER TABLE user ADD COLUMN name VARCHAR(100)"))
                conn.commit()
    except Exception as e:
        app.logger.warning(f"Schema check warning: {e}")
    
    # Seed default medicines if missing or out of stock
    default_medicines = [
        {"name": "Paracetamol", "price": 25.0, "stock": 200, "prescription_required": False},
        {"name": "Ibuprofen", "price": 35.0, "stock": 150, "prescription_required": False},
        {"name": "Amoxicillin", "price": 90.0, "stock": 120, "prescription_required": True},
        {"name": "Azithromycin", "price": 110.0, "stock": 100, "prescription_required": True},
        {"name": "Metformin", "price": 80.0, "stock": 180, "prescription_required": True},
        {"name": "Atorvastatin", "price": 120.0, "stock": 140, "prescription_required": True},
        {"name": "Omeprazole", "price": 60.0, "stock": 160, "prescription_required": False},
        {"name": "Pantoprazole", "price": 70.0, "stock": 160, "prescription_required": False},
        {"name": "Cetirizine", "price": 30.0, "stock": 200, "prescription_required": False},
        {"name": "Amlodipine", "price": 95.0, "stock": 130, "prescription_required": True},
        {"name": "Losartan", "price": 100.0, "stock": 130, "prescription_required": True},
        {"name": "Dolo 650", "price": 28.0, "stock": 220, "prescription_required": False},
        {"name": "Montelukast", "price": 115.0, "stock": 110, "prescription_required": True},
        {"name": "Salbutamol", "price": 85.0, "stock": 90, "prescription_required": True},
        {"name": "Clopidogrel", "price": 150.0, "stock": 80, "prescription_required": True},
        {"name": "Insulin", "price": 300.0, "stock": 70, "prescription_required": True},
        {"name": "Prednisolone", "price": 75.0, "stock": 100, "prescription_required": True},
        {"name": "Loperamide", "price": 40.0, "stock": 150, "prescription_required": False},
        {"name": "Cetrimide", "price": 50.0, "stock": 120, "prescription_required": False},
        {"name": "Ranitidine", "price": 65.0, "stock": 100, "prescription_required": False},
    ]

    changed = False
    for med in default_medicines:
        existing = Medicine.query.filter(Medicine.name.ilike(med["name"])).first()
        if not existing:
            db.session.add(Medicine(
                name=med["name"],
                description=None,
                stock=med["stock"],
                price=med["price"],
                prescription_required=med["prescription_required"],
            ))
            changed = True
        else:
            # Ensure at least some stock so prescription match can add to cart
            if existing.stock is None or existing.stock <= 0:
                existing.stock = med["stock"]
                changed = True
            # Keep a reasonable price if missing/zero
            if existing.price is None or existing.price <= 0:
                existing.price = med["price"]
                changed = True
    if changed:
        db.session.commit()

@app.route('/')
def index():
    if session.get('user_id'):
        if session.get('is_admin'):
            return redirect(url_for('admin.dashboard'))
        return redirect(url_for('user.dashboard'))
    return render_template('home.html')


@app.route('/track')
def track_shipment():
    """Standalone shipment tracking page"""
    return render_template('shipment_tracking_demo.html')

@app.route('/track-simple')
def track_shipment_simple():
    """Simple standalone shipment tracking page (no external dependencies)"""
    return render_template('track_simple.html')

# Start shipment status scheduler
# This will automatically update shipment statuses every 60 seconds
start_scheduler(app)

if __name__ == '__main__':
    app.run(debug=True, port=5001)
