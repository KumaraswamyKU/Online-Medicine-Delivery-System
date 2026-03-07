from app import app, db
from models.user import User
from models.medicine import Medicine
from models.order import Order, OrderItem
from models.prescription import Prescription
from models.cart import CartItem

with app.app_context():
    # Drop all tables and recreate
    print("Dropping all tables...")
    db.drop_all()
    
    print("Creating all tables...")
    db.create_all()
    
    # Create admin user
    print("Creating admin user...")
    admin = User(
        email='admin@test.com',
        first_name='Admin',
        last_name='User',
        phone='1234567890',
        address='Admin Address',
        is_admin=True
    )
    admin.set_password('admin123')
    db.session.add(admin)
    
    # Create regular user
    print("Creating test user...")
    user1 = User(
        email='user@test.com',
        first_name='Test',
        last_name='User',
        phone='9876543210',
        address='Test Address',
        is_admin=False
    )
    user1.set_password('user123')
    db.session.add(user1)
    
    # Create your user account
    print("Creating your user account...")
    user2 = User(
        email='kumaraswamyku2005@gmail.com',
        first_name='Kumaraswamy',
        last_name='User',
        phone='9876543211',
        address='User Address',
        is_admin=False
    )
    user2.set_password('kumar123')
    db.session.add(user2)
    
    # Add sample medicines
    print("Adding medicines...")
    medicines = [
        Medicine(name='Paracetamol 500mg', description='Pain reliever and fever reducer', price=50.0, stock=100),
        Medicine(name='Aspirin 75mg', description='Anti-inflammatory drug', price=80.0, stock=50),
        Medicine(name='Vitamin C 1000mg', description='Immunity booster', price=120.0, stock=3),
        Medicine(name='Cough Syrup', description='For cold and cough relief', price=95.0, stock=25),
        Medicine(name='Amoxicillin 500mg', description='Antibiotic', price=150.0, stock=40),
        Medicine(name='Ibuprofen 400mg', description='Pain and inflammation relief', price=75.0, stock=60),
        Medicine(name='Cetirizine 10mg', description='Anti-allergy medicine', price=30.0, stock=80),
    ]
    
    for med in medicines:
        db.session.add(med)
    
    db.session.commit()
    
    print("\n" + "="*50)
    print("✓ Database initialized successfully!")
    print("="*50)
    print("\n📋 Login Credentials:")
    print("-" * 50)
    print("Admin Panel:")
    print("  URL: http://127.0.0.1:5001/admin/login")
    print("  Email: admin@test.com")
    print("  Password: admin123")
    print("\nUser Account 1:")
    print("  URL: http://127.0.0.1:5001/user/login")
    print("  Email: user@test.com")
    print("  Password: user123")
    print("\nYour Account:")
    print("  URL: http://127.0.0.1:5001/user/login")
    print("  Email: kumaraswamyku2005@gmail.com")
    print("  Password: kumar123")
    print("="*50)
