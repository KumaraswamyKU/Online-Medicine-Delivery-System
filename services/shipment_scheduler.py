"""
Shipment Status Simulator Service
Automatically progresses shipments through status stages
"""
from models import db
from models.shipment import Shipment, ShipmentEvent
from datetime import datetime
import logging

logger = logging.getLogger(__name__)

# Status progression order
STATUS_PROGRESSION = [
    'label_created',
    'picked_up',
    'in_transit',
    'out_for_delivery',
    'delivered'
]

# Status messages
STATUS_MESSAGES = {
    'label_created': 'Shipment label created and ready for pickup',
    'picked_up': 'Package picked up by carrier',
    'in_transit': 'Package is in transit to destination',
    'out_for_delivery': 'Package is out for delivery',
    'delivered': 'Package has been delivered successfully'
}

# Status locations
STATUS_LOCATIONS = {
    'label_created': 'Warehouse',
    'picked_up': 'Distribution Center',
    'in_transit': 'In Transit',
    'out_for_delivery': 'Local Delivery Hub',
    'delivered': 'Delivery Address'
}


def get_next_status(current_status):
    """Get the next status in the progression"""
    try:
        current_index = STATUS_PROGRESSION.index(current_status)
        if current_index < len(STATUS_PROGRESSION) - 1:
            return STATUS_PROGRESSION[current_index + 1]
    except ValueError:
        pass
    return None


def update_shipment_statuses(app):
    """
    Update all active shipments to next status
    This function should be called periodically (e.g., every minute)
    """
    with app.app_context():
        try:
            # Find all shipments that are not delivered or cancelled
            active_shipments = Shipment.query.filter(
                ~Shipment.current_status.in_(['delivered', 'cancelled', 'exception'])
            ).all()
            
            updated_count = 0
            
            for shipment in active_shipments:
                next_status = get_next_status(shipment.current_status)
                
                if next_status:
                    # Update shipment status
                    old_status = shipment.current_status
                    shipment.current_status = next_status
                    shipment.last_update_at = datetime.utcnow()
                    
                    # Create event
                    event = ShipmentEvent(
                        shipment_id=shipment.id,
                        status=next_status,
                        message=STATUS_MESSAGES.get(next_status, f'Status updated to {next_status}'),
                        location=STATUS_LOCATIONS.get(next_status, ''),
                        created_at=datetime.utcnow()
                    )
                    db.session.add(event)
                    updated_count += 1
                    
                    logger.info(f"Updated shipment {shipment.tracking_id} from {old_status} to {next_status}")
            
            if updated_count > 0:
                db.session.commit()
                logger.info(f"Updated {updated_count} shipment(s)")
            else:
                logger.debug("No shipments to update")
                
        except Exception as e:
            db.session.rollback()
            logger.error(f"Error updating shipments: {str(e)}", exc_info=True)


def start_scheduler(app):
    """
    Start the background scheduler for automatic shipment updates
    Uses threading to run updates every minute
    """
    import threading
    import time
    
    def scheduler_loop():
        """Background loop that runs every 60 seconds"""
        while True:
            try:
                update_shipment_statuses(app)
            except Exception as e:
                logger.error(f"Scheduler error: {str(e)}", exc_info=True)
            time.sleep(60)  # Wait 60 seconds
    
    # Start scheduler in background thread
    scheduler_thread = threading.Thread(target=scheduler_loop, daemon=True)
    scheduler_thread.start()
    logger.info("Shipment status scheduler started (updates every 60 seconds)")
    
    return scheduler_thread




