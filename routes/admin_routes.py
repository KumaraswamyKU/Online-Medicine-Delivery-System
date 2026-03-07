from flask import Blueprint, render_template, request, redirect, url_for, flash, session, current_app, jsonify
from models.user import User
from models.medicine import Medicine
from models.order import Order, OrderItem
from models.prescription import Prescription
from models.cart import Cart, CartItem
from models.shipment import Shipment, ShipmentEvent
from utils.auth import admin_required
from models import db
from datetime import datetime, timedelta
import string
import random


admin_bp = Blueprint('admin', __name__, template_folder='../templates/admin')


@admin_bp.route('/login', methods=['GET', 'POST'])
def login():
    # Redirect if already logged in as admin
    if session.get('is_admin'):
        return redirect(url_for('admin.dashboard'))
    
    # If logged in as regular user, clear session first
    if session.get('user_id') and not session.get('is_admin'):
        session.clear()
        flash("Please login as admin.", "info")
    
    if request.method == 'POST':
        email = request.form.get('email', '').strip()
        password = request.form.get('password', '')
        
        if not email or not password:
            flash("Please enter both email and password.", "danger")
            return render_template('admin/login.html')
        
        try:
            # Query admin user
            admin = User.query.filter_by(email=email, is_admin=True).first()
            
            if not admin:
                flash("Invalid admin credentials. Please check your email and password.", "danger")
                return render_template('admin/login.html')
            
            # Check password
            if not admin.check_password(password):
                flash("Invalid admin credentials. Please check your email and password.", "danger")
                return render_template('admin/login.html')
            
            # Update last login time (safe operation)
            try:
                admin.last_login = datetime.utcnow()
                admin.last_seen_at = datetime.utcnow()
                db.session.commit()
            except Exception as db_error:
                db.session.rollback()
                # Continue even if update fails
                current_app.logger.warning(f"Could not update last_login: {db_error}")
            
            # Clear any existing session
            session.clear()
            
            # Set new admin session
            session['user_id'] = admin.id
            session['is_admin'] = True
            flash("Admin login successful.", "success")
            return redirect(url_for('admin.dashboard'))
            
        except Exception as e:
            import traceback
            error_msg = str(e)
            current_app.logger.error(f"Admin login error: {error_msg}", exc_info=True)
            # Show a more user-friendly error message
            if "no such column" in error_msg.lower() or "operationalerror" in error_msg.lower():
                flash("Database error. Please run the database migration script.", "danger")
            else:
                flash(f"Login error: {error_msg}. Please try again.", "danger")
            return render_template('admin/login.html')
    
    return render_template('admin/login.html')


@admin_bp.route('/dashboard')
@admin_required
def dashboard():
    try:
        orders = Order.query.order_by(Order.created_at.desc()).all()
        # Get pending prescriptions for verification
        pending_prescriptions = Prescription.query.filter_by(status='Pending').order_by(Prescription.created_at.desc()).all()
        
        # Get all users (non-admin) - handle case where first_name might be None
        all_users = User.query.filter(
            User.is_admin == False,
            User.is_active == True
        ).all()
        # Sort manually to handle None values
        all_users = sorted(all_users, key=lambda u: (
            u.first_name or '',
            u.last_name or '',
            u.email or ''
        ))
        
        # Get active users (users who have been active in last 24 hours)
        cutoff_time = datetime.utcnow() - timedelta(hours=24)
        active_users = User.query.filter(
            User.is_admin == False,
            User.is_active == True,
            (User.last_seen_at >= cutoff_time) | (User.last_login >= cutoff_time)
        ).order_by(User.last_seen_at.desc()).all()
        
        # Get low stock medicines
        low_stock = Medicine.query.filter(Medicine.stock <= 5).all()
        
        # Calculate orders per user for all users
        orders_per_user = {}
        latest_status_per_user = {}
        cart_items_counts = {}
        user_orders_dict = {}
        
        # Calculate for all users (for the users list)
        for user in all_users:
            try:
                user_orders = Order.query.filter_by(user_id=user.id).order_by(Order.created_at.desc()).all()
                orders_per_user[user.id] = len(user_orders)
                user_orders_dict[user.id] = user_orders  # Store all orders for this user
                
                if user_orders:
                    latest_order = max(user_orders, key=lambda o: o.created_at)
                    latest_status_per_user[user.id] = latest_order.status
                else:
                    latest_status_per_user[user.id] = '-'
                
                # Count cart items
                cart = Cart.query.filter_by(user_id=user.id).first()
                if cart:
                    cart_items_counts[user.id] = len(cart.items) if hasattr(cart, 'items') else 0
                else:
                    cart_items_counts[user.id] = 0
            except Exception as e:
                current_app.logger.error(f"Error processing user {user.id}: {e}")
                orders_per_user[user.id] = 0
                latest_status_per_user[user.id] = '-'
                cart_items_counts[user.id] = 0
        
        # IMPORTANT: render the admin template, not the user one
        return render_template(
            'admin/dashboard.html',
            orders=orders,
            pending_prescriptions=pending_prescriptions,
            active_users=active_users,
            all_users=all_users,
            low_stock=low_stock,
            orders_per_user=orders_per_user,
            latest_status_per_user=latest_status_per_user,
            cart_items_counts=cart_items_counts,
            user_orders_dict=user_orders_dict
        )
    except Exception as e:
        current_app.logger.error(f"Dashboard error: {str(e)}", exc_info=True)
        flash(f"Error loading dashboard: {str(e)}", "danger")
        return render_template('admin/dashboard.html', 
                             orders=[], 
                             pending_prescriptions=[],
                             active_users=[],
                             all_users=[],
                             low_stock=[],
                             orders_per_user={},
                             latest_status_per_user={},
                             cart_items_counts={},
                             user_orders_dict={})


@admin_bp.route('/inventory')
@admin_required
def inventory():
    medicines = Medicine.query.all()
    return render_template('admin/inventory.html', medicines=medicines)


@admin_bp.route('/add_medicine', methods=['POST'])
@admin_required
def add_medicine():
    name = request.form['name']
    desc = request.form.get('description', '')
    price = float(request.form['price'])
    stock = int(request.form['stock'])
    prescription_required = request.form.get('prescription_required') == 'on'
    
    med = Medicine(
        name=name,
        description=desc,
        price=price,
        stock=stock,
        prescription_required=prescription_required
    )
    db.session.add(med)
    db.session.commit()
    flash("Medicine added successfully.", "success")
    return redirect(url_for('admin.inventory'))


# Admin Verification - Verify prescriptions (Prescription Valid? Decision)
@admin_bp.route('/verify_prescription/<int:prescription_id>', methods=['GET', 'POST'])
@admin_required
def verify_prescription(prescription_id):
    prescription = Prescription.query.get_or_404(prescription_id)
    
    if request.method == 'POST':
        action = request.form.get('action')  # 'valid' or 'invalid'
        notes = request.form.get('notes', '')
        
        if action == 'valid':
            prescription.status = 'Valid'
            prescription.verified_at = datetime.utcnow()
            prescription.admin_id = session['user_id']
            prescription.notes = notes
            db.session.commit()
            flash("Prescription verified as valid.", "success")
        elif action == 'invalid':
            prescription.status = 'Invalid'
            prescription.verified_at = datetime.utcnow()
            prescription.admin_id = session['user_id']
            prescription.notes = notes
            db.session.commit()
            flash("Prescription marked as invalid.", "warning")
        
        return redirect(url_for('admin.dashboard'))
    
    return render_template('admin/verify_prescription.html', prescription=prescription)


@admin_bp.route('/prescriptions')
@admin_required
def prescriptions():
    prescriptions_list = Prescription.query.order_by(Prescription.created_at.desc()).all()
    return render_template('admin/prescriptions.html', prescriptions=prescriptions_list)


@admin_bp.route('/approve_order/<int:order_id>')
@admin_required
def approve_order(order_id):
    order = Order.query.get_or_404(order_id)
    if order.status == 'Pending':
        order.status = 'Verified'
        db.session.commit()
        flash("Order approved.", "success")
    else:
        flash("Order already processed.", "info")
    return redirect(url_for('admin.dashboard'))


@admin_bp.route('/update_order_status/<int:order_id>', methods=['POST'])
@admin_required
def update_order_status(order_id):
    order = Order.query.get_or_404(order_id)
    new_status = request.form.get('status')
    
    if new_status in ['Pending', 'Verified', 'Dispatched', 'Delivered', 'Cancelled']:
        order.status = new_status
        
        # Auto-create shipment when order is dispatched
        if new_status == 'Dispatched':
            existing_shipment = Shipment.query.filter_by(order_id=order_id).first()
            if not existing_shipment:
                # Generate tracking ID
                chars = string.ascii_uppercase + string.digits
                random_suffix = ''.join(random.choices(chars, k=8))
                tracking_id = f"DEMO-{random_suffix}"
                
                # Create shipment
                shipment = Shipment(
                    order_id=order_id,
                    carrier='MediCare Express',
                    tracking_id=tracking_id,
                    shipped_at=datetime.utcnow(),
                    expected_at=datetime.utcnow() + timedelta(days=3),
                    current_status='label_created',
                    last_update_at=datetime.utcnow(),
                    shipment_metadata={'created_by': 'admin'}
                )
                db.session.add(shipment)
                db.session.flush()
                
                # Create initial event
                event = ShipmentEvent(
                    shipment_id=shipment.id,
                    status='label_created',
                    message='Shipment label created and ready for pickup',
                    location='Warehouse',
                    created_at=datetime.utcnow()
                )
                db.session.add(event)
                flash(f"Order status updated to {new_status}. Shipment created with tracking ID: {tracking_id}", "success")
            else:
                flash(f"Order status updated to {new_status}. Shipment already exists.", "success")
        else:
            flash(f"Order status updated to {new_status}.", "success")
        
        db.session.commit()
    else:
        flash("Invalid status.", "danger")
    
    return redirect(url_for('admin.dashboard'))


@admin_bp.route('/create_shipment/<int:order_id>', methods=['POST'])
@admin_required
def create_shipment(order_id):
    """Create a shipment for an order (API endpoint)"""
    try:
        order = Order.query.get_or_404(order_id)
        
        # Check if shipment already exists
        existing_shipment = Shipment.query.filter_by(order_id=order_id).first()
        if existing_shipment:
            return jsonify({
                'error': 'Shipment already exists for this order',
                'shipment': existing_shipment.to_dict()
            }), 400
        
        # Generate tracking ID
        chars = string.ascii_uppercase + string.digits
        random_suffix = ''.join(random.choices(chars, k=8))
        tracking_id = f"DEMO-{random_suffix}"
        
        # Ensure uniqueness
        while Shipment.query.filter_by(tracking_id=tracking_id).first():
            random_suffix = ''.join(random.choices(chars, k=8))
            tracking_id = f"DEMO-{random_suffix}"
        
        # Create shipment
        shipment = Shipment(
            order_id=order_id,
            carrier=request.form.get('carrier', 'MediCare Express'),
            tracking_id=tracking_id,
            shipped_at=datetime.utcnow(),
            expected_at=datetime.utcnow() + timedelta(days=int(request.form.get('expected_days', 3))),
            current_status='label_created',
            last_update_at=datetime.utcnow(),
            shipment_metadata={'created_by': 'admin'}
        )
        db.session.add(shipment)
        db.session.flush()
        
        # Create initial event
        event = ShipmentEvent(
            shipment_id=shipment.id,
            status='label_created',
            message='Shipment label created and ready for pickup',
            location='Warehouse',
            created_at=datetime.utcnow()
        )
        db.session.add(event)
        db.session.commit()
        
        flash(f"Shipment created successfully. Tracking ID: {tracking_id}", "success")
        return jsonify({
            'success': True,
            'message': 'Shipment created successfully',
            'shipment': shipment.to_dict()
        }), 201
        
    except Exception as e:
        db.session.rollback()
        current_app.logger.error(f"Error creating shipment: {str(e)}", exc_info=True)
        return jsonify({
            'error': 'Failed to create shipment',
            'message': str(e)
        }), 500


@admin_bp.route('/active_users')
@admin_required
def active_users():
    # Get active users (last 24 hours)
    cutoff_time = datetime.utcnow() - timedelta(hours=24)
    active_users_list = User.query.filter(
        User.is_admin == False,
        User.is_active == True,
        (User.last_seen_at >= cutoff_time) | (User.last_login >= cutoff_time)
    ).order_by(User.last_seen_at.desc()).all()
    
    # Get orders for each user
    user_orders_dict = {}
    for user in active_users_list:
        user_orders_dict[user.id] = Order.query.filter_by(user_id=user.id).order_by(Order.created_at.desc()).all()
    
    return render_template(
        'admin/active_users.html',
        active_users=active_users_list,
        user_orders=user_orders_dict
    )


@admin_bp.route('/logout')
def logout():
    session.clear()
    flash("Admin logged out successfully.", "info")
    return redirect(url_for('index'))


@admin_bp.route('/user_detail/<int:user_id>')
@admin_required
def user_detail(user_id):
    user = User.query.get_or_404(user_id)
    if user.is_admin:
        flash("Cannot view admin user details.", "danger")
        return redirect(url_for('admin.dashboard'))
    
    # Get user orders
    orders = Order.query.filter_by(user_id=user_id).order_by(Order.created_at.desc()).all()
    
    # Get user cart items
    cart = Cart.query.filter_by(user_id=user_id).first()
    cart_items = []
    if cart:
        cart_items = CartItem.query.filter_by(cart_id=cart.id).all()
    
    return render_template(
        'admin/user_detail.html',
        user=user,
        orders=orders,
        cart_items=cart_items
    )
