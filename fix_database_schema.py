"""Script to fix database schema - ensure all required columns exist and are nullable"""
from app import app, db
from models.user import User
from sqlalchemy import inspect, text

with app.app_context():
    try:
        inspector = inspect(db.engine)
        columns = [col['name'] for col in inspector.get_columns('user')]
        
        print("Current columns in user table:", columns)
        print("\nChecking and adding missing columns...")
        
        # Add new columns if they don't exist (make them nullable)
        if 'first_name' not in columns:
            print("Adding 'first_name' column...")
            with db.engine.connect() as conn:
                conn.execute(text("ALTER TABLE user ADD COLUMN first_name VARCHAR(50)"))
                conn.commit()
            print("  ✓ Added first_name")
        
        if 'last_name' not in columns:
            print("Adding 'last_name' column...")
            with db.engine.connect() as conn:
                conn.execute(text("ALTER TABLE user ADD COLUMN last_name VARCHAR(50)"))
                conn.commit()
            print("  ✓ Added last_name")
        
        if 'phone' not in columns:
            print("Adding 'phone' column...")
            with db.engine.connect() as conn:
                conn.execute(text("ALTER TABLE user ADD COLUMN phone VARCHAR(20)"))
                conn.commit()
            print("  ✓ Added phone")
        
        if 'address' not in columns:
            print("Adding 'address' column...")
            with db.engine.connect() as conn:
                conn.execute(text("ALTER TABLE user ADD COLUMN address VARCHAR(255)"))
                conn.commit()
            print("  ✓ Added address")
        
        # Keep name column for backward compatibility
        if 'name' not in columns:
            print("Adding 'name' column (for backward compatibility)...")
            with db.engine.connect() as conn:
                conn.execute(text("ALTER TABLE user ADD COLUMN name VARCHAR(100)"))
                conn.commit()
            print("  ✓ Added name")
        
        print(f"\n{'='*50}")
        print("✓ Database schema updated successfully!")
        print(f"{'='*50}")
        
        # Verify the schema
        inspector = inspect(db.engine)
        columns_after = [col['name'] for col in inspector.get_columns('user')]
        print("\nFinal columns in user table:", columns_after)
        
    except Exception as e:
        print(f"Error: {e}")
        import traceback
        traceback.print_exc()

