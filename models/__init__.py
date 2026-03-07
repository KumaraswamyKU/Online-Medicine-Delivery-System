from flask_sqlalchemy import SQLAlchemy

db = SQLAlchemy()

# Import all models to ensure they're registered
from models.user import User
from models.medicine import Medicine
from models.order import Order, OrderItem
from models.cart import Cart, CartItem
from models.prescription import Prescription
from models.prescription_item import PrescriptionItem
from models.shipment import Shipment, ShipmentEvent