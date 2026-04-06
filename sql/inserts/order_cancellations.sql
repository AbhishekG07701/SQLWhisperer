-- Order Cancellations
INSERT OR IGNORE INTO order_cancellations (id, order_id, cancelled_by, reason, cancelled_at, refund_amount)
VALUES
(1, 3, 'CUSTOMER', 'Changed mind, no longer need the order.', '2026-03-02 18:25:00', 300.00),
(2, 13, 'RESTAURANT', 'Item unavailable, unable to fulfill order.', '2026-03-09 11:30:00', 370.00),
(3, 33, 'CUSTOMER', 'Order placed by mistake.', '2026-03-20 19:20:00', 445.00),
(4, 43, 'CUSTOMER', 'Found a better option elsewhere.', '2026-03-25 18:30:00', 370.00),
(5, 40, 'RESTAURANT', 'Technical issue with kitchen, cannot process.', '2026-03-24 13:00:00', 455.00),
(6, 15, 'DELIVERY', 'Delivery partner unavailable, order cancelled.', '2026-03-10 18:20:00', 400.00),
(7, 45, 'DELIVERY', 'Delivery partner delayed, customer requested cancellation.', '2026-03-26 18:30:00', 380.00),
(8, 48, 'CUSTOMER', 'Accidental order, cancelling.', '2026-03-28 11:50:00', 320.00),
(9, 36, 'RESTAURANT', 'Some ingredients unavailable, cannot prepare.', '2026-03-22 12:30:00', 520.00),
(10, 38, 'DELIVERY', 'Delivery failed due to traffic and customer unavailable.', '2026-03-23 11:30:00', 295.00);