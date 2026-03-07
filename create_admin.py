"""Script to create admin user with specified credentials"""
from app import app, db
from models.user import User

with app.app_context():
    email = 'kumarswamyku2005@gmail.com'
    password = 'Kumar@123'
    first_name = 'Kumaraswamy'
    last_name = 'Admin'
    phone = '1234567890'
    address = 'Admin Address'
    
    # Check if user already exists
    existing_user = User.query.filter_by(email=email).first()
    
    if existing_user:
        print(f"User with email {email} already exists. Updating to admin...")
        existing_user.is_admin = True
        existing_user.set_password(password)
        existing_user.first_name = first_name
        existing_user.last_name = last_name
        existing_user.phone = phone
        existing_user.address = address
        db.session.commit()
        print(f"✓ User updated successfully!")
        print(f"  Email: {email}")
        print(f"  Password: {password}")
        print(f"  Admin: True")
    else:
        print(f"Creating new admin user...")
        admin = User(
            email=email,
            first_name=first_name,
            last_name=last_name,
            phone=phone,
            address=address,
            is_admin=True
        )
        admin.set_password(password)
        db.session.add(admin)
        db.session.commit()
        print(f"✓ Admin user created successfully!")
        print(f"  Email: {email}")
        print(f"  Password: {password}")
        print(f"  Admin: True")
    
    print(f"\n📋 Admin Login Credentials:")
    print(f"  URL: http://127.0.0.1:5001/admin/login")
    print(f"  Email: {email}")
    print(f"  Password: {password}")
    print("="*50)




