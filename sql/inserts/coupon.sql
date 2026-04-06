-- Coupon
INSERT OR IGNORE INTO coupons (coupon_id, code, discount_type, discount_value, min_order_amount, max_discount_amount, expiry_date, usage_limit, used_count, is_active) VALUES
(1, 'SWIFT10', 'PERCENTAGE', 10.00, 200.00, 50.00, '2026-12-31', 100, 25, 1),
(2, 'BITE50', 'FIXED', 50.00, 300.00, 50.00, '2026-11-30', 50, 10, 1),
(3, 'FIRST100', 'FIXED', 100.00, 500.00, 100.00, '2026-09-30', 30, 5, 1),
(4, 'HUNGRY20', 'PERCENTAGE', 20.00, 400.00, 80.00, '2026-10-15', 75, 20, 1),
(5, 'MEAL15', 'PERCENTAGE', 15.00, 250.00, 40.00, '2026-08-31', 60, 15, 1),
(6, 'DELIGHT30', 'FIXED', 30.00, 150.00, 30.00, '2026-12-15', 100, 40, 1),
(7, 'SAVE25', 'PERCENTAGE', 25.00, 350.00, 70.00, '2026-11-15', 80, 35, 1),
(8, 'FAST50', 'FIXED', 50.00, 500.00, 50.00, '2026-10-31', 40, 8, 1),
(9, 'TASTY5', 'FIXED', 5.00, 100.00, 5.00, '2026-09-15', 200, 50, 1),
(10, 'LUCKY30', 'PERCENTAGE', 30.00, 400.00, 75.00, '2026-12-01', 60, 12, 1);
