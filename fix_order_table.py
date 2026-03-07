"""Script to fix Order table - add missing payment_status and total_amount columns"""
from app import app
from models import db
from sqlalchemy import inspect, text

with app.app_context():
    try:
        # Check if columns exist, if not add them
        inspector = inspect(db.engine)
        columns = [col['name'] for col in inspector.get_columns('order')]
        
        if 'payment_status' not in columns:
            print("Adding 'payment_status' column to order table...")
            with db.engine.connect() as conn:
                conn.execute(text("ALTER TABLE `order` ADD COLUMN payment_status VARCHAR(50) DEFAULT 'Pending'"))
                conn.commit()
            print("Successfully added 'payment_status' column!")
        else:
            print("'payment_status' column already exists in order table.")
        
        if 'total_amount' not in columns:
            print("Adding 'total_amount' column to order table...")
            with db.engine.connect() as conn:
                conn.execute(text("ALTER TABLE `order` ADD COLUMN total_amount FLOAT NOT NULL DEFAULT 0.0"))
                conn.commit()
            print("Successfully added 'total_amount' column!")
        else:
            print("'total_amount' column already exists in order table.")
            
        print("\n✓ Database schema updated successfully!")
    except Exception as e:
        print(f"Error: {e}")
        # If columns don't exist, try to add them
        try:
            with db.engine.connect() as conn:
                if 'payment_status' not in columns:
                    conn.execute(text("ALTER TABLE `order` ADD COLUMN payment_status VARCHAR(50) DEFAULT 'Pending'"))
                if 'total_amount' not in columns:
                    conn.execute(text("ALTER TABLE `order` ADD COLUMN total_amount FLOAT NOT NULL DEFAULT 0.0"))
                conn.commit()
            print("Successfully added missing columns!")
        except Exception as e2:
            print(f"Could not add columns: {e2}")




