from flask import Blueprint, render_template, request, redirect, url_for, flash, session, current_app
from werkzeug.utils import secure_filename
from models.user import User
from models.medicine import Medicine
from models.order import Order, OrderItem
from models.cart import Cart, CartItem
from models.prescription import Prescription
from models.prescription_item import PrescriptionItem
from utils.auth import login_required
from models import db
from datetime import datetime
import os
import re
from typing import List

# templates are in templates/user/
user_bp = Blueprint('user', __name__, template_folder='user')


@user_bp.before_request
def update_last_seen():
    if 'user_id' in session and not session.get('is_admin'):
        user = User.query.get(session['user_id'])
        if user:
            user.last_seen_at = datetime.utcnow()
            db.session.commit()


@user_bp.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        try:
            email = request.form.get('email', '').strip()
            first_name = request.form.get('first_name', '').strip()
            last_name = request.form.get('last_name', '').strip()
            phone = request.form.get('phone', '').strip()
            address = request.form.get('address', '').strip()
            password = request.form.get('password', '')

            if not all([email, first_name, last_name, phone, address, password]):
                flash("Please fill in all fields.", "danger")
                return redirect(url_for('user.register'))

            if User.query.filter_by(email=email).first():
                flash("Email already registered!", "danger")
                return redirect(url_for('user.register'))

            user = User(
                email=email,
                first_name=first_name,
                last_name=last_name,
                phone=phone,
                address=address
            )
            user.set_password(password)
            db.session.add(user)
            db.session.commit()
            flash("Registration successful. Please login.", "success")
            return redirect(url_for('user.login'))
        except Exception as e:
            db.session.rollback()
            current_app.logger.error(f"Registration error: {str(e)}", exc_info=True)
            flash(f"Registration failed: {str(e)}. Please try again.", "danger")
            return redirect(url_for('user.register'))
    return render_template('register.html')


@user_bp.route('/login', methods=['GET', 'POST'])
def login():
    if session.get('user_id') and not session.get('is_admin'):
        return redirect(url_for('user.dashboard'))

    if session.get('is_admin'):
        session.clear()
        flash("Switched to user login. Please login as a regular user.", "info")

    if request.method == 'POST':
        try:
            email = request.form.get('email', '').strip()
            password = request.form.get('password', '')

            if not all([email, password]):
                flash("Please enter both email and password.", "danger")
                return render_template('login.html')

            user = User.query.filter_by(email=email, is_admin=False).first()

            if not user or not user.check_password(password):
                flash("Invalid email or password.", "danger")
                return render_template('login.html')

            session.clear()
            session['user_id'] = user.id
            session['is_admin'] = False

            user.last_login = datetime.utcnow()
            user.last_seen_at = datetime.utcnow()
            db.session.commit()

            flash("Login successful.", "success")
            return redirect(url_for('user.dashboard'))
        except Exception as e:
            current_app.logger.error(f"Login error: {str(e)}", exc_info=True)
            flash("Login failed. Please try again.", "danger")

    return render_template('login.html')


@user_bp.route('/logout')
def logout():
    session.clear()
    flash("Logged out successfully.", "info")
    return redirect(url_for('index'))


@user_bp.route('/dashboard')
@login_required
def dashboard():
    user = User.query.get(session['user_id'])
    orders = Order.query.filter_by(user_id=session['user_id']).order_by(Order.created_at.desc()).limit(5).all()
    prescriptions = Prescription.query.filter_by(user_id=session['user_id']).order_by(Prescription.created_at.desc()).all()
    return render_template('user/dashboard.html', user=user, orders=orders, prescriptions=prescriptions)


@user_bp.route('/catalog')
@login_required
def catalog():
    medicines = Medicine.query.filter(Medicine.stock > 0).all()
    return render_template('user/catalog.html', medicines=medicines)


def get_or_create_cart(user_id):
    cart = Cart.query.filter_by(user_id=user_id).first()
    if not cart:
        cart = Cart(user_id=user_id)
        db.session.add(cart)
        db.session.commit()
    return cart


@user_bp.route('/add_to_cart/<int:medicine_id>')
@login_required
def add_to_cart(medicine_id):
    cart = get_or_create_cart(session['user_id'])
    existing_item = CartItem.query.filter_by(cart_id=cart.id, medicine_id=medicine_id).first()
    if existing_item:
        existing_item.quantity += 1
    else:
        cart_item = CartItem(cart_id=cart.id, medicine_id=medicine_id, quantity=1)
        db.session.add(cart_item)
    db.session.commit()
    flash("Added to cart.", "success")
    return redirect(url_for('user.catalog'))


@user_bp.route('/cart')
@login_required
def cart():
    from sqlalchemy.orm import joinedload
    cart = Cart.query.filter_by(user_id=session['user_id']).first()
    cart_items = []
    total = 0.0
    if cart:
        cart_items = CartItem.query.options(joinedload(CartItem.medicine)).filter_by(cart_id=cart.id).all()
        for item in cart_items:
            if item.medicine and item.medicine.price:
                total += float(item.medicine.price) * int(item.quantity)
    return render_template('user/cart.html', cart_items=cart_items, total=total)


@user_bp.route('/remove_from_cart/<int:cart_item_id>')
@login_required
def remove_from_cart(cart_item_id):
    cart_item = CartItem.query.get_or_404(cart_item_id)
    cart = cart_item.cart
    if cart.user_id != session['user_id']:
        flash("Unauthorized access.", "danger")
        return redirect(url_for('user.cart'))
    db.session.delete(cart_item)
    db.session.commit()
    flash("Item removed from cart.", "success")
    return redirect(url_for('user.cart'))


@user_bp.route('/checkout', methods=['GET', 'POST'])
@login_required
def checkout():
    from sqlalchemy.orm import joinedload
    cart = Cart.query.filter_by(user_id=session['user_id']).first()
    if not cart:
        flash("Your cart is empty.", "warning")
        return redirect(url_for('user.catalog'))

    cart_items = CartItem.query.options(joinedload(CartItem.medicine)).filter_by(cart_id=cart.id).all()
    if not cart_items:
        flash("Your cart is empty.", "warning")
        return redirect(url_for('user.catalog'))

    total = 0.0
    for item in cart_items:
        if item.medicine and item.medicine.price:
            total += float(item.medicine.price) * int(item.quantity)

    if request.method == 'POST':
        payment_method = request.form.get('payment_method', 'cash')

        order = Order(
            user_id=session['user_id'],
            status='Pending',
            payment_status='Pending' if payment_method != 'cash' else 'Successful',
            total_amount=total
        )
        db.session.add(order)
        db.session.flush()

        for cart_item in cart_items:
            if cart_item.medicine.stock < cart_item.quantity:
                db.session.rollback()
                flash(f"Insufficient stock for {cart_item.medicine.name}.", "danger")
                return redirect(url_for('user.cart'))

            order_item = OrderItem(
                order_id=order.id,
                medicine_id=cart_item.medicine_id,
                quantity=cart_item.quantity,
                price=cart_item.medicine.price
            )
            db.session.add(order_item)
            cart_item.medicine.stock -= cart_item.quantity

        CartItem.query.filter_by(cart_id=cart.id).delete()
        db.session.delete(cart)
        db.session.commit()

        if payment_method == 'cash':
            order.payment_status = 'Successful'
            db.session.commit()
            flash("Order placed successfully! Our agent will reach you soon.", "success")
            return redirect(url_for('user.payment_success', order_id=order.id))
        else:
            return redirect(url_for('user.payment_qr', order_id=order.id, payment_method=payment_method))

    return render_template('user/checkout.html', cart_items=cart_items, total=total)


@user_bp.route('/payment_qr/<int:order_id>', methods=['GET', 'POST'])
@login_required
def payment_qr(order_id):
    order = Order.query.get_or_404(order_id)
    if order.user_id != session['user_id']:
        flash("Unauthorized access.", "danger")
        return redirect(url_for('user.dashboard'))

    if request.method == 'POST':
        order.payment_status = 'Successful'
        db.session.commit()
        flash("Payment completed successfully!", "success")
        return redirect(url_for('user.payment_success', order_id=order.id))

    payment_method = request.args.get('payment_method', 'card')

    import qrcode
    import io
    import base64

    qr_data = f"upi://pay?pa=medicare@upi&pn=MediCare&am={order.total_amount}&tn=Order#{order.id}&cu=INR"
    qr = qrcode.QRCode(version=1, box_size=10, border=5)
    qr.add_data(qr_data)
    qr.make(fit=True)
    img = qr.make_image(fill_color="black", back_color="white")

    img_buffer = io.BytesIO()
    img.save(img_buffer, format='PNG')
    img_str = base64.b64encode(img_buffer.getvalue()).decode()

    return render_template('user/payment_qr.html', order=order, payment_method=payment_method, qr_image=img_str)


@user_bp.route('/payment_success/<int:order_id>')
@login_required
def payment_success(order_id):
    order = Order.query.get_or_404(order_id)
    if order.user_id != session['user_id']:
        flash("Unauthorized access.", "danger")
        return redirect(url_for('user.dashboard'))

    if order.payment_status != 'Successful':
        order.payment_status = 'Successful'
        db.session.commit()

    return render_template('user/payment_success.html', order=order)


@user_bp.route('/upload_prescription', methods=['GET', 'POST'])
@login_required
def upload_prescription():
    if request.method == 'POST':
        if 'prescription' not in request.files:
            flash("No file selected.", "danger")
            return redirect(url_for('user.upload_prescription'))

        file = request.files['prescription']
        if file.filename == '':
            flash("No file selected.", "danger")
            return redirect(url_for('user.upload_prescription'))

        if file:
            previous_prescriptions = Prescription.query.filter_by(user_id=session['user_id']).all()
            for prev_prescription in previous_prescriptions:
                prev_filepath = os.path.join(current_app.config['UPLOAD_FOLDER'], prev_prescription.filename)
                if os.path.exists(prev_filepath):
                    try:
                        os.remove(prev_filepath)
                    except Exception:
                        pass
                PrescriptionItem.query.filter_by(prescription_id=prev_prescription.id).delete()
                db.session.delete(prev_prescription)
            db.session.commit()

            filename = secure_filename(file.filename)
            timestamp = datetime.now().strftime('%Y%m%d_%H%M%S_')
            filename = timestamp + filename
            filepath = os.path.join(current_app.config['UPLOAD_FOLDER'], filename)
            os.makedirs(current_app.config['UPLOAD_FOLDER'], exist_ok=True)
            file.save(filepath)

            prescription = Prescription(
                user_id=session['user_id'],
                filename=filename,
                status='Processed'
            )
            db.session.add(prescription)
            db.session.flush()

            try:
                import PyPDF2
                text = ""
                if filepath.lower().endswith('.pdf'):
                    with open(filepath, 'rb') as f:
                        reader = PyPDF2.PdfReader(f)
                        for page in reader.pages:
                            text += page.extract_text() or ''
            except Exception:
                text = ""

            all_medicines = Medicine.query.all()
            matched_medicines = []
            text_lower = text.lower()

            for med in all_medicines:
                med_name_lower = med.name.lower()
                if med_name_lower in text_lower:
                    matched_medicines.append(med)

            cart = get_or_create_cart(session['user_id'])
            added_count = 0

            for med in matched_medicines:
                if med.stock > 0:
                    item = PrescriptionItem(
                        prescription_id=prescription.id,
                        requested_name=med.name,
                        medicine_id=med.id,
                        available=True,
                        in_stock=True
                    )
                    db.session.add(item)

                    existing_cart_item = CartItem.query.filter_by(
                        cart_id=cart.id,
                        medicine_id=med.id
                    ).first()
                    if existing_cart_item:
                        if existing_cart_item.quantity < med.stock:
                            existing_cart_item.quantity += 1
                            added_count += 1
                    else:
                        cart_item = CartItem(
                            cart_id=cart.id,
                            medicine_id=med.id,
                            quantity=1
                        )
                        db.session.add(cart_item)
                        added_count += 1

            db.session.commit()

            if added_count > 0:
                flash(f"Prescription processed! {added_count} medicine(s) added to cart.", "success")
                return redirect(url_for('user.cart'))
            else:
                flash("Prescription processed! No medicines found or all are out of stock.", "warning")
                return redirect(url_for('user.view_prescription_status', prescription_id=prescription.id))

    available_medicines = Medicine.query.filter(Medicine.stock > 0).order_by(Medicine.name).limit(15).all()
    return render_template('user/upload_prescription.html', available_medicines=available_medicines)


@user_bp.route('/prescription_status/<int:prescription_id>')
@login_required
def view_prescription_status(prescription_id):
    prescription = Prescription.query.get_or_404(prescription_id)
    if prescription.user_id != session['user_id']:
        flash("Unauthorized access.", "danger")
        return redirect(url_for('user.dashboard'))

    items = PrescriptionItem.query.filter_by(prescription_id=prescription.id).all()
    available_medicines = Medicine.query.filter(Medicine.stock > 0).order_by(Medicine.name).limit(20).all()
    return render_template('user/prescription_status.html', prescription=prescription, items=items, available_medicines=available_medicines)


@user_bp.route('/order_tracking/<int:order_id>')
@login_required
def order_tracking(order_id):
    order = Order.query.get_or_404(order_id)
    if order.user_id != session['user_id']:
        flash("Unauthorized access.", "danger")
        return redirect(url_for('user.dashboard'))
    return render_template('user/order_tracking.html', order=order)

