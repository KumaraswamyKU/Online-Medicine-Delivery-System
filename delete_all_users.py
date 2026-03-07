"""Script to delete all non-admin users from the database"""
from app import app, db
from models.user import User
from models.order import Order, OrderItem
from models.cart import Cart, CartItem
from models.prescription import Prescription
from models.prescription_item import PrescriptionItem

with app.app_context():
    try:
        # Get all non-admin users
        users = User.query.filter_by(is_admin=False).all()
        
        if not users:
            print("No non-admin users found to delete.")
        else:
            print(f"Found {len(users)} non-admin user(s) to delete.")
            
            # Delete related data for each user
            for user in users:
                user_id = user.id
                print(f"\nDeleting user: {user.full_name} ({user.email})")
                
                # Delete prescription items and prescriptions
                prescriptions = Prescription.query.filter_by(user_id=user_id).all()
                for prescription in prescriptions:
                    PrescriptionItem.query.filter_by(prescription_id=prescription.id).delete()
                    db.session.delete(prescription)
                
                # Delete order items and orders
                orders = Order.query.filter_by(user_id=user_id).all()
                for order in orders:
                    OrderItem.query.filter_by(order_id=order.id).delete()
                    db.session.delete(order)
                
                # Delete cart items and cart
                cart = Cart.query.filter_by(user_id=user_id).first()
                if cart:
                    CartItem.query.filter_by(cart_id=cart.id).delete()
                    db.session.delete(cart)
                
                # Delete the user
                db.session.delete(user)
                print(f"  ✓ Deleted user {user_id} and all related data")
            
            # Commit all deletions
            db.session.commit()
            print(f"\n{'='*50}")
            print(f"✓ Successfully deleted {len(users)} user(s) and all related data!")
            print(f"{'='*50}")
            
    except Exception as e:
        print(f"Error deleting users: {e}")
        import traceback
        traceback.print_exc()
        db.session.rollback()

