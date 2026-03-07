# How to Check Shipment Status

This guide explains all the ways you can check and track shipments in the MediCare system.

## 📋 Table of Contents
1. [For Users (Logged In)](#for-users-logged-in)
2. [Standalone Tracking Page](#standalone-tracking-page)
3. [Using API Endpoints](#using-api-endpoints)
4. [For Admins](#for-admins)

---

## 👤 For Users (Logged In)

### Method 1: From Dashboard

1. **Login** to your account at `/user/login`
2. Go to your **Dashboard** (`/user/dashboard`)
3. Scroll down to the **"Recent Orders"** section
4. Click **"View"** next to any order
5. You'll see the complete tracking information with:
   - Tracking ID
   - Current status
   - Progress bar
   - Timeline of all events

### Method 2: Direct Order Tracking URL

If you know your order ID, go directly to:
```
/user/order_tracking/<order_id>
```

**Example:**
- Order ID: 123
- URL: `http://localhost:5001/user/order_tracking/123`

### What You'll See:
- ✅ Order details (ID, date, amount, payment status)
- ✅ Shipment information (tracking ID, carrier, expected delivery)
- ✅ Current status with visual progress bar
- ✅ Complete timeline of all shipment events
- ✅ Auto-refresh every 30 seconds (for active shipments)

---

## 🔍 Standalone Tracking Page

### For Anyone (No Login Required)

1. Go to: `/track`
2. Enter your **Tracking ID** (format: `DEMO-XXXXXXXX`)
3. Click **"Track"** button
4. View complete shipment details

**Example Tracking IDs:**
- `DEMO-ABC12345`
- `DEMO-XYZ98765`

**What You'll See:**
- Shipment details
- Current status with badge
- Progress percentage
- Complete event timeline

---

## 🔌 Using API Endpoints

### For Developers/Testing

#### 1. Get Order with Shipment Details

**Endpoint:** `GET /shipment/orders/<order_id>`

**Example:**
```bash
curl http://localhost:5001/shipment/orders/123
```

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
    "shipment": {
        "id": 1,
        "order_id": 123,
        "tracking_id": "DEMO-ABC12345",
        "carrier": "MediCare Express",
        "current_status": "in_transit",
        "expected_at": "2024-01-18T10:00:00"
    },
    "shipment_events": [
        {
            "status": "label_created",
            "message": "Shipment label created",
            "location": "Warehouse",
            "created_at": "2024-01-15T10:00:00"
        }
    ]
}
```

#### 2. Track by Tracking ID

**Endpoint:** `GET /shipment/shipment/tracking/<tracking_id>`

**Example:**
```bash
curl http://localhost:5001/shipment/shipment/tracking/DEMO-ABC12345
```

**Response:**
```json
{
    "shipment": { ... },
    "order": { ... },
    "events": [ ... ]
}
```

#### 3. Using Python Requests

```python
import requests

# Get order tracking
response = requests.get('http://localhost:5001/shipment/orders/123')
data = response.json()
print(f"Status: {data['shipment']['current_status']}")
print(f"Tracking ID: {data['shipment']['tracking_id']}")

# Track by ID
response = requests.get('http://localhost:5001/shipment/shipment/tracking/DEMO-ABC12345')
data = response.json()
print(data)
```

#### 4. Using JavaScript/Fetch

```javascript
// Get order tracking
fetch('/shipment/orders/123')
    .then(response => response.json())
    .then(data => {
        console.log('Current Status:', data.shipment.current_status);
        console.log('Tracking ID:', data.shipment.tracking_id);
        console.log('Events:', data.shipment_events);
    });

// Track by ID
fetch('/shipment/shipment/tracking/DEMO-ABC12345')
    .then(response => response.json())
    .then(data => {
        console.log('Shipment:', data.shipment);
    });
```

---

## 👨‍💼 For Admins

### Method 1: From Admin Dashboard

1. **Login** as admin at `/admin/login`
2. Go to **Admin Dashboard** (`/admin/dashboard`)
3. View all orders in the orders table
4. Click on any order to see details
5. When you update order status to **"Dispatched"**, a shipment is automatically created

### Method 2: Create Shipment Manually

**Endpoint:** `POST /admin/create_shipment/<order_id>`

**Example:**
```bash
curl -X POST http://localhost:5001/admin/create_shipment/123 \
  -H "Content-Type: application/x-www-form-urlencoded" \
  -d "carrier=MediCare Express&expected_days=3"
```

### Method 3: Update Shipment Status

**Endpoint:** `POST /shipment/shipment/<shipment_id>/status`

**Example:**
```bash
curl -X POST http://localhost:5001/shipment/shipment/1/status \
  -H "Content-Type: application/json" \
  -d '{
    "status": "delivered",
    "message": "Package delivered successfully",
    "location": "Customer Address"
  }'
```

---

## 📊 Understanding Status Values

| Status | Description | Progress |
|--------|-------------|----------|
| `label_created` | Shipment label created | 20% |
| `picked_up` | Package picked up by carrier | 40% |
| `in_transit` | Package in transit | 60% |
| `out_for_delivery` | Out for delivery | 80% |
| `delivered` | Delivered successfully | 100% |
| `cancelled` | Shipment cancelled | 0% |
| `exception` | Exception/issue occurred | 0% |

---

## 🔄 Automatic Status Updates

The system automatically updates shipment statuses every **60 seconds**:
- `label_created` → `picked_up` → `in_transit` → `out_for_delivery` → `delivered`

You don't need to manually update statuses - the simulator handles it automatically!

---

## 💡 Quick Tips

1. **Find Your Tracking ID:**
   - Check your email (if notifications are enabled)
   - View order details from dashboard
   - Ask admin for tracking ID

2. **Track Multiple Orders:**
   - Use the dashboard to see all your orders
   - Each order has its own tracking page

3. **Real-time Updates:**
   - The tracking page auto-refreshes every 30 seconds
   - Status changes appear automatically

4. **No Shipment Yet?**
   - If you don't see shipment info, the order hasn't been dispatched
   - Contact admin or wait for order processing

---

## 🆘 Troubleshooting

**Problem:** "No shipment found"
- **Solution:** Order may not be dispatched yet. Check order status.

**Problem:** "Tracking ID not found"
- **Solution:** Verify the tracking ID format: `DEMO-XXXXXXXX` (8 characters)

**Problem:** Status not updating
- **Solution:** Check if scheduler is running. Restart the Flask app.

**Problem:** Can't access tracking page
- **Solution:** Make sure you're logged in and the order belongs to you.

---

## 📞 Need Help?

- Check the order status in your dashboard
- Contact admin for manual status updates
- Review the API documentation in `SHIPMENT_MODULE_README.md`

---

**Last Updated:** 2024-01-15




