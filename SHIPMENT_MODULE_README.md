# Shipment & Order Tracking Module

Complete shipment tracking system for the Online Medicine Delivery System.

## Features

- ✅ Shipment creation with unique tracking IDs
- ✅ Real-time status updates
- ✅ Event logging and timeline
- ✅ Automatic status progression (simulator)
- ✅ RESTful API endpoints
- ✅ Frontend tracking interface

## Database Models

### Shipment
- `id` - Primary Key
- `order_id` - Foreign Key to Order (unique)
- `carrier` - Carrier name (default: "MediCare Express")
- `tracking_id` - Unique tracking ID (format: DEMO-XXXXXXXX)
- `shipped_at` - Shipment date
- `expected_at` - Expected delivery date
- `current_status` - Current status (see allowed statuses below)
- `last_update_at` - Last status update timestamp
- `metadata` - JSON field for additional data

### ShipmentEvent
- `id` - Primary Key
- `shipment_id` - Foreign Key to Shipment
- `status` - Event status
- `message` - Event description
- `location` - Event location
- `created_at` - Event timestamp

### Allowed Statuses
1. `label_created` - Shipment label created
2. `picked_up` - Package picked up by carrier
3. `in_transit` - Package in transit
4. `out_for_delivery` - Out for delivery
5. `delivered` - Delivered successfully
6. `cancelled` - Shipment cancelled
7. `exception` - Exception/issue occurred

## API Endpoints

### 1. Create Shipment
**POST** `/shipment/orders/<order_id>/shipment`

Creates a new shipment for an order.

**Request Body (optional):**
```json
{
    "carrier": "MediCare Express",
    "expected_days": 3
}
```

**Response:**
```json
{
    "success": true,
    "message": "Shipment created successfully",
    "shipment": {
        "id": 1,
        "order_id": 123,
        "carrier": "MediCare Express",
        "tracking_id": "DEMO-ABC12345",
        "shipped_at": "2024-01-15T10:00:00",
        "expected_at": "2024-01-18T10:00:00",
        "current_status": "label_created",
        "last_update_at": "2024-01-15T10:00:00",
        "metadata": {}
    }
}
```

### 2. Update Shipment Status
**POST** `/shipment/shipment/<shipment_id>/status`

Updates the status of a shipment.

**Request Body:**
```json
{
    "status": "picked_up",
    "message": "Package picked up by carrier",
    "location": "Distribution Center"
}
```

**Response:**
```json
{
    "success": true,
    "message": "Shipment status updated",
    "shipment": { ... }
}
```

### 3. Get Order with Shipment
**GET** `/shipment/orders/<order_id>`

Retrieves order details with shipment information and events.

**Response:**
```json
{
    "order": {
        "id": 123,
        "user_id": 1,
        "status": "Dispatched",
        "payment_status": "Successful",
        "total_amount": 500.00,
        "created_at": "2024-01-15T09:00:00"
    },
    "shipment": { ... },
    "shipment_events": [
        {
            "id": 1,
            "shipment_id": 1,
            "status": "label_created",
            "message": "Shipment label created",
            "location": "Warehouse",
            "created_at": "2024-01-15T10:00:00"
        }
    ]
}
```

### 4. Track by Tracking ID
**GET** `/shipment/shipment/tracking/<tracking_id>`

Tracks a shipment by its tracking ID.

**Response:**
```json
{
    "shipment": { ... },
    "order": {
        "id": 123,
        "status": "Dispatched",
        "total_amount": 500.00
    },
    "events": [ ... ]
}
```

## Automatic Status Simulator

The system includes an automatic status progression simulator that runs in the background.

### How It Works

- Runs every 60 seconds
- Automatically progresses shipments through status stages:
  - `label_created` → `picked_up` → `in_transit` → `out_for_delivery` → `delivered`
- Skips shipments that are `delivered`, `cancelled`, or `exception`
- Creates events for each status change

### Starting the Scheduler

The scheduler is automatically started when the Flask app starts (see `app.py`):

```python
from services.shipment_scheduler import start_scheduler
start_scheduler(app)
```

## Usage Examples

### Creating a Shipment (Admin)

When an admin updates an order status to "Dispatched", a shipment is automatically created. Alternatively, you can create a shipment manually:

```python
# Via API
POST /shipment/orders/123/shipment
{
    "carrier": "MediCare Express",
    "expected_days": 3
}

# Or via admin route
POST /admin/create_shipment/123
```

### Tracking a Shipment (User)

Users can track their shipments via the order tracking page:

```
GET /user/order_tracking/<order_id>
```

Or use the standalone tracking demo:

```
GET /shipment_tracking_demo.html
```

### Updating Status Manually

```python
POST /shipment/shipment/1/status
{
    "status": "delivered",
    "message": "Package delivered successfully",
    "location": "Customer Address"
}
```

## Frontend Integration

### Order Tracking Page

The order tracking page (`templates/user/order_tracking.html`) automatically:
- Fetches order and shipment data
- Displays tracking timeline
- Auto-refreshes every 30 seconds for active shipments
- Shows progress bar and status badges

### Standalone Tracking Demo

A standalone tracking page is available at `templates/shipment_tracking_demo.html` for testing purposes.

## File Structure

```
├── models/
│   └── shipment.py          # Shipment and ShipmentEvent models
├── routes/
│   └── shipment_routes.py   # API endpoints for shipments
├── services/
│   └── shipment_scheduler.py # Background status simulator
├── templates/
│   ├── user/
│   │   └── order_tracking.html  # User tracking page
│   └── shipment_tracking_demo.html  # Standalone demo
└── app.py                   # Main Flask app (registers blueprint & scheduler)
```

## Database Migration

The models are automatically created when the app starts. To manually create tables:

```python
from app import app, db
with app.app_context():
    db.create_all()
```

## Error Handling

All endpoints return appropriate HTTP status codes:
- `200` - Success
- `201` - Created
- `400` - Bad Request (validation errors)
- `404` - Not Found
- `500` - Internal Server Error

Error responses include:
```json
{
    "error": "Error message",
    "message": "Detailed error description"
}
```

## Testing

### Test Shipment Creation

```bash
curl -X POST http://localhost:5001/shipment/orders/1/shipment \
  -H "Content-Type: application/json" \
  -d '{"carrier": "MediCare Express", "expected_days": 3}'
```

### Test Status Update

```bash
curl -X POST http://localhost:5001/shipment/shipment/1/status \
  -H "Content-Type: application/json" \
  -d '{"status": "picked_up", "message": "Picked up", "location": "Warehouse"}'
```

### Test Tracking

```bash
curl http://localhost:5001/shipment/shipment/tracking/DEMO-ABC12345
```

## Notes

- Tracking IDs are generated in format: `DEMO-XXXXXXXX` (8 random alphanumeric characters)
- The simulator progresses shipments every 60 seconds
- Shipments are automatically created when orders are dispatched (if not already created)
- All timestamps use UTC
- The system uses SQLAlchemy ORM for database operations

## Future Enhancements

- [ ] Email notifications on status changes
- [ ] SMS notifications
- [ ] Real-time WebSocket updates
- [ ] Integration with external shipping APIs
- [ ] Delivery signature capture
- [ ] Route optimization
- [ ] Delivery time predictions using ML




