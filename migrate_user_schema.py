"""Script to migrate User table from 'name' to 'first_name', 'last_name', 'phone', 'address'"""
from app import app, db
from models.user import User
from sqlalchemy import inspect, text

with app.app_context():
    try:
        inspector = inspect(db.engine)
        columns = [col['name'] for col in inspector.get_columns('user')]
        
        # Check if old 'name' column exists
        if 'name' in columns:
            print("Found 'name' column. Starting migration...")
            
            # Get all users with name field
            users = User.query.all()
            
            # Check if new columns exist, if not add them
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
            
            # Migrate data: split name into first_name and last_name
            print("Migrating user data...")
            for user in users:
                if hasattr(user, 'name') and user.name:
                    # Split name into first and last
                    name_parts = user.name.strip().split(' ', 1)
                    user.first_name = name_parts[0] if name_parts else 'User'
                    user.last_name = name_parts[1] if len(name_parts) > 1 else ''
                else:
                    user.first_name = 'User'
                    user.last_name = ''
                
                # Set default values for phone and address if not set
                if not hasattr(user, 'phone') or not user.phone:
                    user.phone = '0000000000'
                if not hasattr(user, 'address') or not user.address:
                    user.address = 'Not provided'
            
            db.session.commit()
            print("✓ Data migration completed!")
            
            # Note: SQLite doesn't support dropping columns easily
            # The 'name' column will remain but won't be used
            print("\n⚠ Note: The old 'name' column still exists in the database.")
            print("   It won't be used anymore, but SQLite doesn't support dropping columns easily.")
            print("   You can manually drop it if needed using a database tool.")
            
        else:
            print("'name' column not found. Migration may not be needed.")
            # Still check if new columns exist
            if 'first_name' not in columns:
                print("Adding 'first_name' column...")
                with db.engine.connect() as conn:
                    conn.execute(text("ALTER TABLE user ADD COLUMN first_name VARCHAR(50) NOT NULL DEFAULT 'User'"))
                    conn.commit()
            
            if 'last_name' not in columns:
                print("Adding 'last_name' column...")
                with db.engine.connect() as conn:
                    conn.execute(text("ALTER TABLE user ADD COLUMN last_name VARCHAR(50) NOT NULL DEFAULT ''"))
                    conn.commit()
            
            if 'phone' not in columns:
                print("Adding 'phone' column...")
                with db.engine.connect() as conn:
                    conn.execute(text("ALTER TABLE user ADD COLUMN phone VARCHAR(20) NOT NULL DEFAULT '0000000000'"))
                    conn.commit()
            
            if 'address' not in columns:
                print("Adding 'address' column...")
                with db.engine.connect() as conn:
                    conn.execute(text("ALTER TABLE user ADD COLUMN address VARCHAR(255) NOT NULL DEFAULT 'Not provided'"))
                    conn.commit()
            
            print("✓ Schema updated successfully!")
            
    except Exception as e:
        print(f"Error during migration: {e}")
        import traceback
        traceback.print_exc()

