"""Test script to verify admin user exists and can be accessed"""
from app import app, db
from models.user import User

with app.app_context():
    try:
        email = 'kumarswamyku2005@gmail.com'
        
        print("="*50)
        print("Testing Admin User Access")
        print("="*50)
        
        # Try to query the admin user
        admin = User.query.filter_by(email=email, is_admin=True).first()
        
        if not admin:
            print(f"❌ Admin user with email '{email}' not found!")
            print("\nAll admin users in database:")
            all_admins = User.query.filter_by(is_admin=True).all()
            for a in all_admins:
                print(f"  - {a.email}")
        else:
            print(f"✓ Admin user found!")
            print(f"  ID: {admin.id}")
            print(f"  Email: {admin.email}")
            print(f"  Is Admin: {admin.is_admin}")
            
            # Try to access fields safely
            try:
                print(f"  First Name: {admin.first_name}")
            except Exception as e:
                print(f"  First Name: Error accessing - {e}")
            
            try:
                print(f"  Last Name: {admin.last_name}")
            except Exception as e:
                print(f"  Last Name: Error accessing - {e}")
            
            try:
                print(f"  Phone: {admin.phone}")
            except Exception as e:
                print(f"  Phone: Error accessing - {e}")
            
            try:
                print(f"  Address: {admin.address}")
            except Exception as e:
                print(f"  Address: Error accessing - {e}")
            
            # Test password check
            try:
                test_password = 'Kumar@123'
                if admin.check_password(test_password):
                    print(f"  ✓ Password check passed for '{test_password}'")
                else:
                    print(f"  ❌ Password check failed for '{test_password}'")
            except Exception as e:
                print(f"  Password check error: {e}")
            
            # Test full_name property
            try:
                print(f"  Full Name: {admin.full_name}")
            except Exception as e:
                print(f"  Full Name: Error - {e}")
        
        print("\n" + "="*50)
        print("Database Schema Check")
        print("="*50)
        
        # Check what columns exist in the user table
        from sqlalchemy import inspect
        inspector = inspect(db.engine)
        try:
            columns = inspector.get_columns('user')
            print("Columns in 'user' table:")
            for col in columns:
                print(f"  - {col['name']} ({col['type']})")
        except Exception as e:
            print(f"Error inspecting table: {e}")
        
    except Exception as e:
        print(f"❌ Error: {e}")
        import traceback
        traceback.print_exc()

