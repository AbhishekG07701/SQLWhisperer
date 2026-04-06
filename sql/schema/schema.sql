-- 1. Users
CREATE TABLE IF NOT EXISTS users (
    user_id INTEGER PRIMARY KEY AUTOINCREMENT,
    phone VARCHAR(15) UNIQUE NOT NULL,
    email VARCHAR(100) UNIQUE,
    name VARCHAR(100) NOT NULL,
    signup_date DATETIME DEFAULT CURRENT_TIMESTAMP,
    is_active INTEGER DEFAULT 1,
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP
);


-- 2. User addresses
CREATE TABLE IF NOT EXISTS user_addresses (
    address_id INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id INTEGER NOT NULL,
    address_line1 VARCHAR(200) NOT NULL,
    address_line2 VARCHAR(200),
    city VARCHAR(50) NOT NULL,
    state VARCHAR(50) NOT NULL,
    pincode VARCHAR(10) NOT NULL,
    lat DECIMAL(10,8),
    lng DECIMAL(11,8),
    is_default INTEGER DEFAULT 0,
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (user_id) REFERENCES users(user_id) ON DELETE CASCADE
);


-- 3. Delivery partners
CREATE TABLE IF NOT EXISTS delivery_partners (
    partner_id INTEGER PRIMARY KEY AUTOINCREMENT,
    phone VARCHAR(15) UNIQUE NOT NULL,
    name VARCHAR(100) NOT NULL,
    vehicle_type TEXT CHECK(vehicle_type IN ('BIKE', 'SCOOTER', 'CAR')) DEFAULT 'BIKE',
    license_no VARCHAR(50),
    is_active INTEGER DEFAULT 1,
    rating DECIMAL(2,1) DEFAULT 5.0,
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP
);


-- 4. Restaurants
CREATE TABLE IF NOT EXISTS restaurants (
    restaurant_id INTEGER PRIMARY KEY AUTOINCREMENT,
    name VARCHAR(200) NOT NULL,
    phone VARCHAR(15),
    address VARCHAR(300) NOT NULL,
    city VARCHAR(50) NOT NULL,
    cuisine VARCHAR(100),
    avg_rating DECIMAL(2,1) DEFAULT 0,
    is_active INTEGER DEFAULT 1,
    lat DECIMAL(10,8),
    lng DECIMAL(11,8),
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP
);


-- 5. Menu items
CREATE TABLE IF NOT EXISTS menu_items (
    item_id INTEGER PRIMARY KEY AUTOINCREMENT,
    restaurant_id INTEGER NOT NULL,
    name VARCHAR(200) NOT NULL,
    description TEXT,
    price DECIMAL(8,2) NOT NULL,
    category VARCHAR(50),
    is_veg INTEGER DEFAULT 0,
    is_available INTEGER DEFAULT 1,
    prep_time_min INTEGER DEFAULT 15,
    FOREIGN KEY (restaurant_id) REFERENCES restaurants(restaurant_id) ON DELETE CASCADE
);


-- 6. Orders
CREATE TABLE IF NOT EXISTS orders (
    order_id INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id INTEGER NOT NULL,
    restaurant_id INTEGER NOT NULL,
    address_id INTEGER NOT NULL,
    order_status TEXT CHECK(order_status IN ('PLACED', 'ACCEPTED', 'PREPARING', 'READY', 'PICKED_UP', 'DELIVERED', 'CANCELLED')) DEFAULT 'PLACED',
    total_amount DECIMAL(8,2) NOT NULL,
    discount_amount DECIMAL(8,2) DEFAULT 0,
    delivery_fee DECIMAL(6,2) DEFAULT 0,
    order_placed_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    delivered_at DATETIME,
    estimated_delivery_min INTEGER,
    FOREIGN KEY (user_id) REFERENCES users(user_id),
    FOREIGN KEY (restaurant_id) REFERENCES restaurants(restaurant_id),
    FOREIGN KEY (address_id) REFERENCES user_addresses(address_id)
);


-- 7. Order items
CREATE TABLE IF NOT EXISTS order_items (
    order_item_id INTEGER PRIMARY KEY AUTOINCREMENT,
    order_id INTEGER NOT NULL,
    item_id INTEGER NOT NULL,
    quantity INTEGER NOT NULL,
    unit_price DECIMAL(8,2) NOT NULL,
    total_price DECIMAL(8,2) NOT NULL,
    notes TEXT,
    FOREIGN KEY (order_id) REFERENCES orders(order_id) ON DELETE CASCADE,
    FOREIGN KEY (item_id) REFERENCES menu_items(item_id)
);


-- 8. Order deliveries
CREATE TABLE IF NOT EXISTS order_deliveries (
    delivery_id INTEGER PRIMARY KEY AUTOINCREMENT,
    order_id INTEGER NOT NULL,
    partner_id INTEGER,
    pickup_time DATETIME,
    delivered_time DATETIME,
    delivery_distance_km DECIMAL(5,2),
    actual_delivery_time_min INTEGER,
    FOREIGN KEY (order_id) REFERENCES orders(order_id) ON DELETE CASCADE,
    FOREIGN KEY (partner_id) REFERENCES delivery_partners(partner_id)
);


-- 9. Delivery ratings
CREATE TABLE IF NOT EXISTS delivery_ratings (
    rating_id INTEGER PRIMARY KEY AUTOINCREMENT,
    delivery_id INTEGER NOT NULL,
    user_id INTEGER NOT NULL,
    rating DECIMAL(2,1) CHECK (rating >= 1 AND rating <= 5),
    feedback TEXT,
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (delivery_id) REFERENCES order_deliveries(delivery_id),
    FOREIGN KEY (user_id) REFERENCES users(user_id)
);


-- 10. Payments
CREATE TABLE IF NOT EXISTS payments (
    payment_id INTEGER PRIMARY KEY AUTOINCREMENT,
    order_id INTEGER NOT NULL,
    amount DECIMAL(8,2) NOT NULL,
    payment_method TEXT CHECK(payment_method IN ('RAZORPAY', 'PAYTM', 'UPI', 'CARD', 'WALLET')) NOT NULL,
    payment_status TEXT CHECK(payment_status IN ('PENDING', 'COMPLETED', 'FAILED', 'REFUNDED')) DEFAULT 'PENDING',
    payment_ref_id VARCHAR(100),
    paid_at DATETIME,
    FOREIGN KEY (order_id) REFERENCES orders(order_id) ON DELETE CASCADE
);


-- 11. Coupons
CREATE TABLE IF NOT EXISTS coupons (
    coupon_id INTEGER PRIMARY KEY AUTOINCREMENT,
    code VARCHAR(20) UNIQUE NOT NULL,
    discount_type TEXT CHECK(discount_type IN ('PERCENTAGE', 'FIXED')) NOT NULL,
    discount_value DECIMAL(6,2) NOT NULL,
    min_order_amount DECIMAL(8,2),
    max_discount_amount DECIMAL(8,2),
    expiry_date DATE NOT NULL,
    usage_limit INTEGER,
    used_count INTEGER DEFAULT 0,
    is_active INTEGER DEFAULT 1
);


-- 12. Order coupons
CREATE TABLE IF NOT EXISTS order_coupons (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    order_id INTEGER NOT NULL,
    coupon_id INTEGER NOT NULL,
    discount_applied DECIMAL(8,2) NOT NULL,
    FOREIGN KEY (order_id) REFERENCES orders(order_id) ON DELETE CASCADE,
    FOREIGN KEY (coupon_id) REFERENCES coupons(coupon_id)
);


-- 13. Support tickets
CREATE TABLE IF NOT EXISTS support_tickets (
    ticket_id INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id INTEGER NOT NULL,
    order_id INTEGER,
    subject VARCHAR(200) NOT NULL,
    description TEXT NOT NULL,
    priority TEXT CHECK(priority IN ('LOW', 'MEDIUM', 'HIGH', 'URGENT')) DEFAULT 'MEDIUM',
    status TEXT CHECK(status IN ('OPEN', 'IN_PROGRESS', 'RESOLVED', 'CLOSED')) DEFAULT 'OPEN',
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    resolved_at DATETIME,
    FOREIGN KEY (user_id) REFERENCES users(user_id),
    FOREIGN KEY (order_id) REFERENCES orders(order_id)
);


-- 14. Restaurant ratings
CREATE TABLE IF NOT EXISTS restaurant_ratings (
    rating_id INTEGER PRIMARY KEY AUTOINCREMENT,
    restaurant_id INTEGER NOT NULL,
    user_id INTEGER NOT NULL,
    rating DECIMAL(2,1) CHECK (rating >= 1 AND rating <= 5),
    review_text TEXT,
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (restaurant_id) REFERENCES restaurants(restaurant_id),
    FOREIGN KEY (user_id) REFERENCES users(user_id)
);


-- 15. Sessions
CREATE TABLE IF NOT EXISTS user_sessions (
    session_id INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id INTEGER NOT NULL,
    session_start DATETIME DEFAULT CURRENT_TIMESTAMP,
    session_end DATETIME,
    device_type TEXT CHECK(device_type IN ('ANDROID', 'IOS', 'WEB')) NOT NULL,
    duration_seconds INTEGER,
    FOREIGN KEY (user_id) REFERENCES users(user_id)
);


-- 16. Order cancellations
CREATE TABLE IF NOT EXISTS order_cancellations (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    order_id INTEGER NOT NULL,
    cancelled_by TEXT CHECK(cancelled_by IN ('CUSTOMER', 'RESTAURANT', 'DELIVERY')) NOT NULL,
    reason TEXT NOT NULL,
    cancelled_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    refund_amount DECIMAL(8,2),
    FOREIGN KEY (order_id) REFERENCES orders(order_id) ON DELETE CASCADE
);

