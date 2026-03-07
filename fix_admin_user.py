"""Script to fix admin user with new schema fields"""
from app import app, db
from models.user import User
from sqlalchemy import inspect, text

with app.app_context():
    try:
        inspector = inspect(db.engine)
        columns = [col['name'] for col in inspector.get_columns('user')]
        
        # Add new columns if they don't exist
        if 'first_name' not in columns:
            print("Adding 'first_name' column...")
            with db.engine.connect() as conn:
                conn.execute(text("ALTER TABLE user ADD COLUMN first_name VARCHAR(50)"))
                conn.commit()
        
        if 'last_name' not in columns:
            print("Adding 'last_name' column...")
            with db.engine.connect() as conn:
                conn.execute(text("ALTER TABLE user ADD COLUMN last_name VARCHAR(50)"))
                conn.commit()
        
        if 'phone' not in columns:
            print("Adding 'phone' column...")
            with db.engine.connect() as conn:
                conn.execute(text("ALTER TABLE user ADD COLUMN phone VARCHAR(20)"))
                conn.commit()
        
        if 'address' not in columns:
            print("Adding 'address' column...")
            with db.engine.connect() as conn:
                conn.execute(text("ALTER TABLE user ADD COLUMN address VARCHAR(255)"))
                conn.commit()
        
        # Update all users (especially admin) with missing fields
        users = User.query.all()
        print(f"\nFound {len(users)} user(s). Updating missing fields...")
        
        for user in users:
            updated = False
            
            if not user.first_name:
                if hasattr(user, 'name') and user.name:
                    name_parts = user.name.strip().split(' ', 1)
                    user.first_name = name_parts[0] if name_parts else 'User'
                    user.last_name = name_parts[1] if len(name_parts) > 1 else ''
                else:
                    user.first_name = 'Admin' if user.is_admin else 'User'
                    user.last_name = 'User'
                updated = True
            
            if not user.phone:
                user.phone = '0000000000'
                updated = True
            
            if not user.address:
                user.address = 'Admin Address' if user.is_admin else 'Not provided'
                updated = True
            
            if updated:
                print(f"  ✓ Updated user: {user.email}")
        
        db.session.commit()
        print(f"\n{'='*50}")
        print("✓ All users updated successfully!")
        print(f"{'='*50}")
        
    except Exception as e:
        print(f"Error: {e}")
        import traceback
        traceback.print_exc()
        db.session.rollback()

