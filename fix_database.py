"""Script to fix database schema - add missing price column to order_item table"""
from app import app
from models import db
from sqlalchemy import inspect, text

with app.app_context():
    try:
        # Check if column exists, if not add it
        inspector = inspect(db.engine)
        columns = [col['name'] for col in inspector.get_columns('order_item')]
        
        if 'price' not in columns:
            print("Adding 'price' column to order_item table...")
            with db.engine.connect() as conn:
                conn.execute(text("ALTER TABLE order_item ADD COLUMN price FLOAT NOT NULL DEFAULT 0.0"))
                conn.commit()
            print("Successfully added 'price' column!")
        else:
            print("'price' column already exists in order_item table.")
    except Exception as e:
        print(f"Error: {e}")
        # If column doesn't exist, try to add it
        try:
            with db.engine.connect() as conn:
                conn.execute(text("ALTER TABLE order_item ADD COLUMN price FLOAT NOT NULL DEFAULT 0.0"))
                conn.commit()
            print("Successfully added 'price' column!")
        except Exception as e2:
            print(f"Could not add column: {e2}")

