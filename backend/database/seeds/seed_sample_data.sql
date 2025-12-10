-- ============================================================================
-- K2 AI QSR Platform - Sample Seed Data
-- ============================================================================
-- This script inserts realistic Indian QSR sample data for testing and development
-- Run this after all schema migrations (00-07) have been executed
-- ============================================================================

-- Clear existing data (optional - uncomment if you want to reset)
-- TRUNCATE TABLE recipe_items, inventory, menu_item_variants, menu_items, 
--             menu_categories, raw_materials, outlet_operating_hours, 
--             outlets, organizations CASCADE;

-- ============================================================================
-- 1. ORGANIZATION
-- ============================================================================

INSERT INTO organizations (
    id, name, gstin, subscription_tier, subscription_start_date, 
    subscription_end_date, is_active, contact_email, contact_phone, address
) VALUES (
    'a0eebc99-9c0b-4ef8-bb6d-6bb9bd380a11',
    'Pizza Paradise',
    '27AABCU9603R1ZX',
    'premium',
    '2024-01-01 00:00:00+05:30',
    '2025-12-31 23:59:59+05:30',
    TRUE,
    'contact@pizzaparadise.in',
    '+91-9876543210',
    '123, Food Street, Andheri West, Mumbai - 400053, Maharashtra, India'
);

-- ============================================================================
-- 2. OUTLETS (5 outlets across different Indian cities)
-- ============================================================================

-- Outlet 1: Mumbai
INSERT INTO outlets (
    id, organization_id, outlet_code, name, city, state, address,
    latitude, longitude, pos_system, pos_api_key, pos_store_id,
    operational_status, opening_date
) VALUES (
    'b1eebc99-9c0b-4ef8-bb6d-6bb9bd380a11',
    'a0eebc99-9c0b-4ef8-bb6d-6bb9bd380a11',
    'OUT001',
    'Pizza Paradise - Andheri',
    'Mumbai',
    'Maharashtra',
    'Shop No. 5, Ground Floor, Andheri West, Mumbai - 400053',
    19.1364,
    72.8296,
    'petpooja',
    'pp_api_key_mumbai_001',
    'PP_STORE_MUM_001',
    'active',
    '2024-01-15'
);

-- Outlet 2: Delhi
INSERT INTO outlets (
    id, organization_id, outlet_code, name, city, state, address,
    latitude, longitude, pos_system, pos_api_key, pos_store_id,
    operational_status, opening_date
) VALUES (
    'b2eebc99-9c0b-4ef8-bb6d-6bb9bd380a11',
    'a0eebc99-9c0b-4ef8-bb6d-6bb9bd380a11',
    'OUT002',
    'Pizza Paradise - Connaught Place',
    'Delhi',
    'Delhi',
    'Shop No. 12, Block A, Connaught Place, New Delhi - 110001',
    28.6304,
    77.2177,
    'posist',
    'pos_api_key_delhi_002',
    'POS_STORE_DEL_002',
    'active',
    '2024-02-01'
);

-- Outlet 3: Bangalore
INSERT INTO outlets (
    id, organization_id, outlet_code, name, city, state, address,
    latitude, longitude, pos_system, pos_api_key, pos_store_id,
    operational_status, opening_date
) VALUES (
    'b3eebc99-9c0b-4ef8-bb6d-6bb9bd380a11',
    'a0eebc99-9c0b-4ef8-bb6d-6bb9bd380a11',
    'OUT003',
    'Pizza Paradise - Koramangala',
    'Bangalore',
    'Karnataka',
    'No. 45, 5th Block, Koramangala, Bangalore - 560095',
    12.9352,
    77.6245,
    'petpooja',
    'pp_api_key_blr_003',
    'PP_STORE_BLR_003',
    'active',
    '2024-02-15'
);

-- Outlet 4: Chennai
INSERT INTO outlets (
    id, organization_id, outlet_code, name, city, state, address,
    latitude, longitude, pos_system, pos_api_key, pos_store_id,
    operational_status, opening_date
) VALUES (
    'b4eebc99-9c0b-4ef8-bb6d-6bb9bd380a11',
    'a0eebc99-9c0b-4ef8-bb6d-6bb9bd380a11',
    'OUT004',
    'Pizza Paradise - T. Nagar',
    'Chennai',
    'Tamil Nadu',
    'No. 78, Usman Road, T. Nagar, Chennai - 600017',
    13.0418,
    80.2341,
    'eatos',
    'eat_api_key_chn_004',
    'EAT_STORE_CHN_004',
    'active',
    '2024-03-01'
);

-- Outlet 5: Pune
INSERT INTO outlets (
    id, organization_id, outlet_code, name, city, state, address,
    latitude, longitude, pos_system, pos_api_key, pos_store_id,
    operational_status, opening_date
) VALUES (
    'b5eebc99-9c0b-4ef8-bb6d-6bb9bd380a11',
    'a0eebc99-9c0b-4ef8-bb6d-6bb9bd380a11',
    'OUT005',
    'Pizza Paradise - Viman Nagar',
    'Pune',
    'Maharashtra',
    'Shop No. 23, Viman Nagar, Pune - 411014',
    18.5674,
    73.9142,
    'posist',
    'pos_api_key_pune_005',
    'POS_STORE_PUN_005',
    'active',
    '2024-03-15'
);

-- Operating hours for all outlets (Monday to Sunday)
-- Outlet 1 - Mumbai
INSERT INTO outlet_operating_hours (outlet_id, day_of_week, open_time, close_time, is_closed)
SELECT 'b1eebc99-9c0b-4ef8-bb6d-6bb9bd380a11', day_num, '11:00:00', '23:00:00', FALSE
FROM generate_series(0, 6) AS day_num;

-- Outlet 2 - Delhi
INSERT INTO outlet_operating_hours (outlet_id, day_of_week, open_time, close_time, is_closed)
SELECT 'b2eebc99-9c0b-4ef8-bb6d-6bb9bd380a11', day_num, '11:00:00', '23:30:00', FALSE
FROM generate_series(0, 6) AS day_num;

-- Outlet 3 - Bangalore
INSERT INTO outlet_operating_hours (outlet_id, day_of_week, open_time, close_time, is_closed)
SELECT 'b3eebc99-9c0b-4ef8-bb6d-6bb9bd380a11', day_num, '11:00:00', '23:00:00', FALSE
FROM generate_series(0, 6) AS day_num;

-- Outlet 4 - Chennai
INSERT INTO outlet_operating_hours (outlet_id, day_of_week, open_time, close_time, is_closed)
SELECT 'b4eebc99-9c0b-4ef8-bb6d-6bb9bd380a11', day_num, '11:30:00', '23:00:00', FALSE
FROM generate_series(0, 6) AS day_num;

-- Outlet 5 - Pune
INSERT INTO outlet_operating_hours (outlet_id, day_of_week, open_time, close_time, is_closed)
SELECT 'b5eebc99-9c0b-4ef8-bb6d-6bb9bd380a11', day_num, '11:00:00', '23:00:00', FALSE
FROM generate_series(0, 6) AS day_num;

-- ============================================================================
-- 3. MENU CATEGORIES
-- ============================================================================

INSERT INTO menu_categories (id, organization_id, name, description, display_order, is_active)
VALUES
    ('c1eebc99-9c0b-4ef8-bb6d-6bb9bd380a11', 'a0eebc99-9c0b-4ef8-bb6d-6bb9bd380a11', 'Pizzas', 'Freshly baked pizzas with authentic flavors', 1, TRUE),
    ('c2eebc99-9c0b-4ef8-bb6d-6bb9bd380a11', 'a0eebc99-9c0b-4ef8-bb6d-6bb9bd380a11', 'Sides', 'Delicious sides and appetizers', 2, TRUE),
    ('c3eebc99-9c0b-4ef8-bb6d-6bb9bd380a11', 'a0eebc99-9c0b-4ef8-bb6d-6bb9bd380a11', 'Beverages', 'Refreshing drinks and beverages', 3, TRUE);

-- ============================================================================
-- 4. RAW MATERIALS (10 ingredients)
-- ============================================================================

INSERT INTO raw_materials (
    id, organization_id, material_code, name, unit_of_measure, 
    storage_type, shelf_life_days, reorder_point, is_active
) VALUES
    ('d1eebc99-9c0b-4ef8-bb6d-6bb9bd380a11', 'a0eebc99-9c0b-4ef8-bb6d-6bb9bd380a11', 'ING001', 'Pizza Dough Base', 'pieces', 'frozen', 30, 50, TRUE),
    ('d2eebc99-9c0b-4ef8-bb6d-6bb9bd380a11', 'a0eebc99-9c0b-4ef8-bb6d-6bb9bd380a11', 'ING002', 'Mozzarella Cheese', 'kg', 'refrigerated', 7, 10, TRUE),
    ('d3eebc99-9c0b-4ef8-bb6d-6bb9bd380a11', 'a0eebc99-9c0b-4ef8-bb6d-6bb9bd380a11', 'ING003', 'Tomato Sauce', 'liters', 'refrigerated', 5, 5, TRUE),
    ('d4eebc99-9c0b-4ef8-bb6d-6bb9bd380a11', 'a0eebc99-9c0b-4ef8-bb6d-6bb9bd380a11', 'ING004', 'Paneer (Cottage Cheese)', 'kg', 'refrigerated', 3, 8, TRUE),
    ('d5eebc99-9c0b-4ef8-bb6d-6bb9bd380a11', 'a0eebc99-9c0b-4ef8-bb6d-6bb9bd380a11', 'ING005', 'Chicken (Boneless)', 'kg', 'frozen', 7, 12, TRUE),
    ('d6eebc99-9c0b-4ef8-bb6d-6bb9bd380a11', 'a0eebc99-9c0b-4ef8-bb6d-6bb9bd380a11', 'ING006', 'Bell Peppers', 'kg', 'refrigerated', 5, 5, TRUE),
    ('d7eebc99-9c0b-4ef8-bb6d-6bb9bd380a11', 'a0eebc99-9c0b-4ef8-bb6d-6bb9bd380a11', 'ING007', 'Onions', 'kg', 'ambient', 10, 8, TRUE),
    ('d8eebc99-9c0b-4ef8-bb6d-6bb9bd380a11', 'a0eebc99-9c0b-4ef8-bb6d-6bb9bd380a11', 'ING008', 'Oregano', 'grams', 'dry', 180, 200, TRUE),
    ('d9eebc99-9c0b-4ef8-bb6d-6bb9bd380a11', 'a0eebc99-9c0b-4ef8-bb6d-6bb9bd380a11', 'ING009', 'Garlic Bread Base', 'pieces', 'frozen', 20, 30, TRUE),
    ('d10ebc99-9c0b-4ef8-bb6d-6bb9bd380a11', 'a0eebc99-9c0b-4ef8-bb6d-6bb9bd380a11', 'ING010', 'Butter', 'kg', 'refrigerated', 14, 3, TRUE);

-- ============================================================================
-- 5. MENU ITEMS (20 items: 12 pizzas, 5 sides, 3 beverages)
-- ============================================================================

-- PIZZAS (12 items)
INSERT INTO menu_items (
    id, organization_id, category_id, item_code, name, description,
    base_price, cost_per_item, preparation_time_minutes, is_vegetarian,
    is_available, display_order
) VALUES
    -- Vegetarian Pizzas
    ('e1eebc99-9c0b-4ef8-bb6d-6bb9bd380a11', 'a0eebc99-9c0b-4ef8-bb6d-6bb9bd380a11', 'c1eebc99-9c0b-4ef8-bb6d-6bb9bd380a11', 'PIZ001', 'Margherita', 'Classic pizza with tomato sauce, mozzarella cheese, and fresh basil', 199.00, 85.00, 15, TRUE, TRUE, 1),
    ('e2eebc99-9c0b-4ef8-bb6d-6bb9bd380a11', 'a0eebc99-9c0b-4ef8-bb6d-6bb9bd380a11', 'c1eebc99-9c0b-4ef8-bb6d-6bb9bd380a11', 'PIZ002', 'Paneer Makhani', 'Creamy makhani sauce with paneer, onions, and bell peppers', 299.00, 125.00, 18, TRUE, TRUE, 2),
    ('e3eebc99-9c0b-4ef8-bb6d-6bb9bd380a11', 'a0eebc99-9c0b-4ef8-bb6d-6bb9bd380a11', 'c1eebc99-9c0b-4ef8-bb6d-6bb9bd380a11', 'PIZ003', 'Veggie Supreme', 'Loaded with bell peppers, onions, mushrooms, olives, and corn', 329.00, 140.00, 20, TRUE, TRUE, 3),
    ('e4eebc99-9c0b-4ef8-bb6d-6bb9bd380a11', 'a0eebc99-9c0b-4ef8-bb6d-6bb9bd380a11', 'c1eebc99-9c0b-4ef8-bb6d-6bb9bd380a11', 'PIZ004', 'Farmhouse', 'Fresh vegetables with tomato sauce and mozzarella cheese', 279.00, 115.00, 17, TRUE, TRUE, 4),
    ('e5eebc99-9c0b-4ef8-bb6d-6bb9bd380a11', 'a0eebc99-9c0b-4ef8-bb6d-6bb9bd380a11', 'c1eebc99-9c0b-4ef8-bb6d-6bb9bd380a11', 'PIZ005', 'Paneer Tikka', 'Spiced paneer cubes with onions and bell peppers', 319.00, 135.00, 19, TRUE, TRUE, 5),
    ('e6eebc99-9c0b-4ef8-bb6d-6bb9bd380a11', 'a0eebc99-9c0b-4ef8-bb6d-6bb9bd380a11', 'c1eebc99-9c0b-4ef8-bb6d-6bb9bd380a11', 'PIZ006', 'Cheese Burst', 'Extra cheese stuffed in the crust with mozzarella topping', 349.00, 150.00, 22, TRUE, TRUE, 6),
    
    -- Non-Vegetarian Pizzas
    ('e7eebc99-9c0b-4ef8-bb6d-6bb9bd380a11', 'a0eebc99-9c0b-4ef8-bb6d-6bb9bd380a11', 'c1eebc99-9c0b-4ef8-bb6d-6bb9bd380a11', 'PIZ007', 'Chicken Dominator', 'Double chicken with onions, bell peppers, and spicy sauce', 399.00, 170.00, 20, FALSE, TRUE, 7),
    ('e8eebc99-9c0b-4ef8-bb6d-6bb9bd380a11', 'a0eebc99-9c0b-4ef8-bb6d-6bb9bd380a11', 'c1eebc99-9c0b-4ef8-bb6d-6bb9bd380a11', 'PIZ008', 'Chicken Tikka', 'Tandoori spiced chicken with onions and bell peppers', 379.00, 160.00, 19, FALSE, TRUE, 8),
    ('e9eebc99-9c0b-4ef8-bb6d-6bb9bd380a11', 'a0eebc99-9c0b-4ef8-bb6d-6bb9bd380a11', 'c1eebc99-9c0b-4ef8-bb6d-6bb9bd380a11', 'PIZ009', 'Pepperoni', 'Classic pepperoni with mozzarella cheese', 359.00, 155.00, 18, FALSE, TRUE, 9),
    ('e10ebc99-9c0b-4ef8-bb6d-6bb9bd380a11', 'a0eebc99-9c0b-4ef8-bb6d-6bb9bd380a11', 'c1eebc99-9c0b-4ef8-bb6d-6bb9bd380a11', 'PIZ010', 'Chicken Supreme', 'Chicken with mixed vegetables and cheese', 389.00, 165.00, 20, FALSE, TRUE, 10),
    ('e11ebc99-9c0b-4ef8-bb6d-6bb9bd380a11', 'a0eebc99-9c0b-4ef8-bb6d-6bb9bd380a11', 'c1eebc99-9c0b-4ef8-bb6d-6bb9bd380a11', 'PIZ011', 'BBQ Chicken', 'BBQ sauce with grilled chicken and onions', 369.00, 158.00, 19, FALSE, TRUE, 11),
    ('e12ebc99-9c0b-4ef8-bb6d-6bb9bd380a11', 'a0eebc99-9c0b-4ef8-bb6d-6bb9bd380a11', 'c1eebc99-9c0b-4ef8-bb6d-6bb9bd380a11', 'PIZ012', 'Meat Lovers', 'Chicken, pepperoni, and sausage with extra cheese', 429.00, 185.00, 22, FALSE, TRUE, 12),

    -- SIDES (5 items)
    ('e13ebc99-9c0b-4ef8-bb6d-6bb9bd380a11', 'a0eebc99-9c0b-4ef8-bb6d-6bb9bd380a11', 'c2eebc99-9c0b-4ef8-bb6d-6bb9bd380a11', 'SID001', 'Garlic Bread', 'Freshly baked bread with garlic butter and herbs', 99.00, 35.00, 8, TRUE, TRUE, 1),
    ('e14ebc99-9c0b-4ef8-bb6d-6bb9bd380a11', 'a0eebc99-9c0b-4ef8-bb6d-6bb9bd380a11', 'c2eebc99-9c0b-4ef8-bb6d-6bb9bd380a11', 'SID002', 'Cheese Garlic Bread', 'Garlic bread topped with mozzarella cheese', 149.00, 55.00, 10, TRUE, TRUE, 2),
    ('e15ebc99-9c0b-4ef8-bb6d-6bb9bd380a11', 'a0eebc99-9c0b-4ef8-bb6d-6bb9bd380a11', 'c2eebc99-9c0b-4ef8-bb6d-6bb9bd380a11', 'SID003', 'French Fries', 'Crispy golden french fries with seasoning', 89.00, 30.00, 7, TRUE, TRUE, 3),
    ('e16ebc99-9c0b-4ef8-bb6d-6bb9bd380a11', 'a0eebc99-9c0b-4ef8-bb6d-6bb9bd380a11', 'c2eebc99-9c0b-4ef8-bb6d-6bb9bd380a11', 'SID004', 'Chicken Wings (6 pcs)', 'Spicy chicken wings with tangy sauce', 199.00, 85.00, 12, FALSE, TRUE, 4),
    ('e17ebc99-9c0b-4ef8-bb6d-6bb9bd380a11', 'a0eebc99-9c0b-4ef8-bb6d-6bb9bd380a11', 'c2eebc99-9c0b-4ef8-bb6d-6bb9bd380a11', 'SID005', 'Paneer Tikka (6 pcs)', 'Tandoori spiced paneer cubes', 179.00, 75.00, 15, TRUE, TRUE, 5),

    -- BEVERAGES (3 items)
    ('e18ebc99-9c0b-4ef8-bb6d-6bb9bd380a11', 'a0eebc99-9c0b-4ef8-bb6d-6bb9bd380a11', 'c3eebc99-9c0b-4ef8-bb6d-6bb9bd380a11', 'BEV001', 'Coca Cola (500ml)', 'Chilled Coca Cola soft drink', 45.00, 18.00, 2, TRUE, TRUE, 1),
    ('e19ebc99-9c0b-4ef8-bb6d-6bb9bd380a11', 'a0eebc99-9c0b-4ef8-bb6d-6bb9bd380a11', 'c3eebc99-9c0b-4ef8-bb6d-6bb9bd380a11', 'BEV002', 'Fresh Lime Soda', 'Refreshing lime soda with mint', 55.00, 20.00, 3, TRUE, TRUE, 2),
    ('e20ebc99-9c0b-4ef8-bb6d-6bb9bd380a11', 'a0eebc99-9c0b-4ef8-bb6d-6bb9bd380a11', 'c3eebc99-9c0b-4ef8-bb6d-6bb9bd380a11', 'BEV003', 'Mango Lassi', 'Creamy mango yogurt drink', 65.00, 25.00, 4, TRUE, TRUE, 3);

-- Pizza Size Variants (Small, Medium, Large)
INSERT INTO menu_item_variants (menu_item_id, variant_type, variant_name, price_modifier, cost_modifier, is_default, display_order)
SELECT id, 'size', 'Small (6")', 0, 0, TRUE, 1
FROM menu_items WHERE item_code LIKE 'PIZ%';

INSERT INTO menu_item_variants (menu_item_id, variant_type, variant_name, price_modifier, cost_modifier, is_default, display_order)
SELECT id, 'size', 'Medium (9")', 100.00, 40.00, FALSE, 2
FROM menu_items WHERE item_code LIKE 'PIZ%';

INSERT INTO menu_item_variants (menu_item_id, variant_type, variant_name, price_modifier, cost_modifier, is_default, display_order)
SELECT id, 'size', 'Large (12")', 200.00, 80.00, FALSE, 3
FROM menu_items WHERE item_code LIKE 'PIZ%';

-- Extra Cheese Topping
INSERT INTO menu_item_variants (menu_item_id, variant_type, variant_name, price_modifier, cost_modifier, is_default, display_order)
SELECT id, 'topping', 'Extra Cheese', 50.00, 20.00, FALSE, 4
FROM menu_items WHERE item_code LIKE 'PIZ%';

-- ============================================================================
-- 6. RECIPE ITEMS (BOM - Bill of Materials)
-- ============================================================================

-- Margherita Pizza Recipe
INSERT INTO recipe_items (menu_item_id, raw_material_id, quantity_required, unit_of_measure)
VALUES
    ('e1eebc99-9c0b-4ef8-bb6d-6bb9bd380a11', 'd1eebc99-9c0b-4ef8-bb6d-6bb9bd380a11', 1, 'pieces'), -- Dough
    ('e1eebc99-9c0b-4ef8-bb6d-6bb9bd380a11', 'd3eebc99-9c0b-4ef8-bb6d-6bb9bd380a11', 0.05, 'liters'), -- Tomato Sauce
    ('e1eebc99-9c0b-4ef8-bb6d-6bb9bd380a11', 'd2eebc99-9c0b-4ef8-bb6d-6bb9bd380a11', 0.15, 'kg'), -- Mozzarella
    ('e1eebc99-9c0b-4ef8-bb6d-6bb9bd380a11', 'd8eebc99-9c0b-4ef8-bb6d-6bb9bd380a11', 5, 'grams'); -- Oregano

-- Paneer Makhani Pizza Recipe
INSERT INTO recipe_items (menu_item_id, raw_material_id, quantity_required, unit_of_measure)
VALUES
    ('e2eebc99-9c0b-4ef8-bb6d-6bb9bd380a11', 'd1eebc99-9c0b-4ef8-bb6d-6bb9bd380a11', 1, 'pieces'),
    ('e2eebc99-9c0b-4ef8-bb6d-6bb9bd380a11', 'd4eebc99-9c0b-4ef8-bb6d-6bb9bd380a11', 0.12, 'kg'), -- Paneer
    ('e2eebc99-9c0b-4ef8-bb6d-6bb9bd380a11', 'd3eebc99-9c0b-4ef8-bb6d-6bb9bd380a11', 0.06, 'liters'),
    ('e2eebc99-9c0b-4ef8-bb6d-6bb9bd380a11', 'd2eebc99-9c0b-4ef8-bb6d-6bb9bd380a11', 0.15, 'kg'),
    ('e2eebc99-9c0b-4ef8-bb6d-6bb9bd380a11', 'd6eebc99-9c0b-4ef8-bb6d-6bb9bd380a11', 0.05, 'kg'), -- Bell Peppers
    ('e2eebc99-9c0b-4ef8-bb6d-6bb9bd380a11', 'd7eebc99-9c0b-4ef8-bb6d-6bb9bd380a11', 0.03, 'kg'); -- Onions

-- Veggie Supreme Pizza Recipe
INSERT INTO recipe_items (menu_item_id, raw_material_id, quantity_required, unit_of_measure)
VALUES
    ('e3eebc99-9c0b-4ef8-bb6d-6bb9bd380a11', 'd1eebc99-9c0b-4ef8-bb6d-6bb9bd380a11', 1, 'pieces'),
    ('e3eebc99-9c0b-4ef8-bb6d-6bb9bd380a11', 'd3eebc99-9c0b-4ef8-bb6d-6bb9bd380a11', 0.05, 'liters'),
    ('e3eebc99-9c0b-4ef8-bb6d-6bb9bd380a11', 'd2eebc99-9c0b-4ef8-bb6d-6bb9bd380a11', 0.18, 'kg'),
    ('e3eebc99-9c0b-4ef8-bb6d-6bb9bd380a11', 'd6eebc99-9c0b-4ef8-bb6d-6bb9bd380a11', 0.08, 'kg'),
    ('e3eebc99-9c0b-4ef8-bb6d-6bb9bd380a11', 'd7eebc99-9c0b-4ef8-bb6d-6bb9bd380a11', 0.05, 'kg'),
    ('e3eebc99-9c0b-4ef8-bb6d-6bb9bd380a11', 'd8eebc99-9c0b-4ef8-bb6d-6bb9bd380a11', 5, 'grams');

-- Farmhouse Pizza Recipe
INSERT INTO recipe_items (menu_item_id, raw_material_id, quantity_required, unit_of_measure)
VALUES
    ('e4eebc99-9c0b-4ef8-bb6d-6bb9bd380a11', 'd1eebc99-9c0b-4ef8-bb6d-6bb9bd380a11', 1, 'pieces'),
    ('e4eebc99-9c0b-4ef8-bb6d-6bb9bd380a11', 'd3eebc99-9c0b-4ef8-bb6d-6bb9bd380a11', 0.05, 'liters'),
    ('e4eebc99-9c0b-4ef8-bb6d-6bb9bd380a11', 'd2eebc99-9c0b-4ef8-bb6d-6bb9bd380a11', 0.15, 'kg'),
    ('e4eebc99-9c0b-4ef8-bb6d-6bb9bd380a11', 'd6eebc99-9c0b-4ef8-bb6d-6bb9bd380a11', 0.06, 'kg'),
    ('e4eebc99-9c0b-4ef8-bb6d-6bb9bd380a11', 'd7eebc99-9c0b-4ef8-bb6d-6bb9bd380a11', 0.04, 'kg'),
    ('e4eebc99-9c0b-4ef8-bb6d-6bb9bd380a11', 'd8eebc99-9c0b-4ef8-bb6d-6bb9bd380a11', 5, 'grams');

-- Paneer Tikka Pizza Recipe
INSERT INTO recipe_items (menu_item_id, raw_material_id, quantity_required, unit_of_measure)
VALUES
    ('e5eebc99-9c0b-4ef8-bb6d-6bb9bd380a11', 'd1eebc99-9c0b-4ef8-bb6d-6bb9bd380a11', 1, 'pieces'),
    ('e5eebc99-9c0b-4ef8-bb6d-6bb9bd380a11', 'd4eebc99-9c0b-4ef8-bb6d-6bb9bd380a11', 0.15, 'kg'),
    ('e5eebc99-9c0b-4ef8-bb6d-6bb9bd380a11', 'd3eebc99-9c0b-4ef8-bb6d-6bb9bd380a11', 0.05, 'liters'),
    ('e5eebc99-9c0b-4ef8-bb6d-6bb9bd380a11', 'd2eebc99-9c0b-4ef8-bb6d-6bb9bd380a11', 0.15, 'kg'),
    ('e5eebc99-9c0b-4ef8-bb6d-6bb9bd380a11', 'd6eebc99-9c0b-4ef8-bb6d-6bb9bd380a11', 0.05, 'kg'),
    ('e5eebc99-9c0b-4ef8-bb6d-6bb9bd380a11', 'd7eebc99-9c0b-4ef8-bb6d-6bb9bd380a11', 0.04, 'kg');

-- Cheese Burst Pizza Recipe
INSERT INTO recipe_items (menu_item_id, raw_material_id, quantity_required, unit_of_measure)
VALUES
    ('e6eebc99-9c0b-4ef8-bb6d-6bb9bd380a11', 'd1eebc99-9c0b-4ef8-bb6d-6bb9bd380a11', 1, 'pieces'),
    ('e6eebc99-9c0b-4ef8-bb6d-6bb9bd380a11', 'd2eebc99-9c0b-4ef8-bb6d-6bb9bd380a11', 0.25, 'kg'), -- Extra cheese
    ('e6eebc99-9c0b-4ef8-bb6d-6bb9bd380a11', 'd3eebc99-9c0b-4ef8-bb6d-6bb9bd380a11', 0.05, 'liters'),
    ('e6eebc99-9c0b-4ef8-bb6d-6bb9bd380a11', 'd8eebc99-9c0b-4ef8-bb6d-6bb9bd380a11', 5, 'grams');

-- Chicken Dominator Pizza Recipe
INSERT INTO recipe_items (menu_item_id, raw_material_id, quantity_required, unit_of_measure)
VALUES
    ('e7eebc99-9c0b-4ef8-bb6d-6bb9bd380a11', 'd1eebc99-9c0b-4ef8-bb6d-6bb9bd380a11', 1, 'pieces'),
    ('e7eebc99-9c0b-4ef8-bb6d-6bb9bd380a11', 'd5eebc99-9c0b-4ef8-bb6d-6bb9bd380a11', 0.20, 'kg'), -- Chicken
    ('e7eebc99-9c0b-4ef8-bb6d-6bb9bd380a11', 'd3eebc99-9c0b-4ef8-bb6d-6bb9bd380a11', 0.06, 'liters'),
    ('e7eebc99-9c0b-4ef8-bb6d-6bb9bd380a11', 'd2eebc99-9c0b-4ef8-bb6d-6bb9bd380a11', 0.18, 'kg'),
    ('e7eebc99-9c0b-4ef8-bb6d-6bb9bd380a11', 'd6eebc99-9c0b-4ef8-bb6d-6bb9bd380a11', 0.06, 'kg'),
    ('e7eebc99-9c0b-4ef8-bb6d-6bb9bd380a11', 'd7eebc99-9c0b-4ef8-bb6d-6bb9bd380a11', 0.05, 'kg');

-- Chicken Tikka Pizza Recipe
INSERT INTO recipe_items (menu_item_id, raw_material_id, quantity_required, unit_of_measure)
VALUES
    ('e8eebc99-9c0b-4ef8-bb6d-6bb9bd380a11', 'd1eebc99-9c0b-4ef8-bb6d-6bb9bd380a11', 1, 'pieces'),
    ('e8eebc99-9c0b-4ef8-bb6d-6bb9bd380a11', 'd5eebc99-9c0b-4ef8-bb6d-6bb9bd380a11', 0.18, 'kg'),
    ('e8eebc99-9c0b-4ef8-bb6d-6bb9bd380a11', 'd3eebc99-9c0b-4ef8-bb6d-6bb9bd380a11', 0.05, 'liters'),
    ('e8eebc99-9c0b-4ef8-bb6d-6bb9bd380a11', 'd2eebc99-9c0b-4ef8-bb6d-6bb9bd380a11', 0.15, 'kg'),
    ('e8eebc99-9c0b-4ef8-bb6d-6bb9bd380a11', 'd6eebc99-9c0b-4ef8-bb6d-6bb9bd380a11', 0.05, 'kg'),
    ('e8eebc99-9c0b-4ef8-bb6d-6bb9bd380a11', 'd7eebc99-9c0b-4ef8-bb6d-6bb9bd380a11', 0.04, 'kg');

-- Pepperoni Pizza Recipe
INSERT INTO recipe_items (menu_item_id, raw_material_id, quantity_required, unit_of_measure)
VALUES
    ('e9eebc99-9c0b-4ef8-bb6d-6bb9bd380a11', 'd1eebc99-9c0b-4ef8-bb6d-6bb9bd380a11', 1, 'pieces'),
    ('e9eebc99-9c0b-4ef8-bb6d-6bb9bd380a11', 'd3eebc99-9c0b-4ef8-bb6d-6bb9bd380a11', 0.05, 'liters'),
    ('e9eebc99-9c0b-4ef8-bb6d-6bb9bd380a11', 'd2eebc99-9c0b-4ef8-bb6d-6bb9bd380a11', 0.16, 'kg'),
    ('e9eebc99-9c0b-4ef8-bb6d-6bb9bd380a11', 'd8eebc99-9c0b-4ef8-bb6d-6bb9bd380a11', 5, 'grams');

-- Chicken Supreme Pizza Recipe
INSERT INTO recipe_items (menu_item_id, raw_material_id, quantity_required, unit_of_measure)
VALUES
    ('e10ebc99-9c0b-4ef8-bb6d-6bb9bd380a11', 'd1eebc99-9c0b-4ef8-bb6d-6bb9bd380a11', 1, 'pieces'),
    ('e10ebc99-9c0b-4ef8-bb6d-6bb9bd380a11', 'd5eebc99-9c0b-4ef8-bb6d-6bb9bd380a11', 0.18, 'kg'),
    ('e10ebc99-9c0b-4ef8-bb6d-6bb9bd380a11', 'd3eebc99-9c0b-4ef8-bb6d-6bb9bd380a11', 0.05, 'liters'),
    ('e10ebc99-9c0b-4ef8-bb6d-6bb9bd380a11', 'd2eebc99-9c0b-4ef8-bb6d-6bb9bd380a11', 0.16, 'kg'),
    ('e10ebc99-9c0b-4ef8-bb6d-6bb9bd380a11', 'd6eebc99-9c0b-4ef8-bb6d-6bb9bd380a11', 0.06, 'kg'),
    ('e10ebc99-9c0b-4ef8-bb6d-6bb9bd380a11', 'd7eebc99-9c0b-4ef8-bb6d-6bb9bd380a11', 0.05, 'kg');

-- BBQ Chicken Pizza Recipe
INSERT INTO recipe_items (menu_item_id, raw_material_id, quantity_required, unit_of_measure)
VALUES
    ('e11ebc99-9c0b-4ef8-bb6d-6bb9bd380a11', 'd1eebc99-9c0b-4ef8-bb6d-6bb9bd380a11', 1, 'pieces'),
    ('e11ebc99-9c0b-4ef8-bb6d-6bb9bd380a11', 'd5eebc99-9c0b-4ef8-bb6d-6bb9bd380a11', 0.18, 'kg'),
    ('e11ebc99-9c0b-4ef8-bb6d-6bb9bd380a11', 'd3eebc99-9c0b-4ef8-bb6d-6bb9bd380a11', 0.05, 'liters'),
    ('e11ebc99-9c0b-4ef8-bb6d-6bb9bd380a11', 'd2eebc99-9c0b-4ef8-bb6d-6bb9bd380a11', 0.15, 'kg'),
    ('e11ebc99-9c0b-4ef8-bb6d-6bb9bd380a11', 'd7eebc99-9c0b-4ef8-bb6d-6bb9bd380a11', 0.04, 'kg');

-- Meat Lovers Pizza Recipe
INSERT INTO recipe_items (menu_item_id, raw_material_id, quantity_required, unit_of_measure)
VALUES
    ('e12ebc99-9c0b-4ef8-bb6d-6bb9bd380a11', 'd1eebc99-9c0b-4ef8-bb6d-6bb9bd380a11', 1, 'pieces'),
    ('e12ebc99-9c0b-4ef8-bb6d-6bb9bd380a11', 'd5eebc99-9c0b-4ef8-bb6d-6bb9bd380a11', 0.22, 'kg'), -- More meat
    ('e12ebc99-9c0b-4ef8-bb6d-6bb9bd380a11', 'd3eebc99-9c0b-4ef8-bb6d-6bb9bd380a11', 0.06, 'liters'),
    ('e12ebc99-9c0b-4ef8-bb6d-6bb9bd380a11', 'd2eebc99-9c0b-4ef8-bb6d-6bb9bd380a11', 0.20, 'kg'),
    ('e12ebc99-9c0b-4ef8-bb6d-6bb9bd380a11', 'd8eebc99-9c0b-4ef8-bb6d-6bb9bd380a11', 5, 'grams');

-- Garlic Bread Recipe
INSERT INTO recipe_items (menu_item_id, raw_material_id, quantity_required, unit_of_measure)
VALUES
    ('e13ebc99-9c0b-4ef8-bb6d-6bb9bd380a11', 'd9eebc99-9c0b-4ef8-bb6d-6bb9bd380a11', 1, 'pieces'), -- Bread base
    ('e13ebc99-9c0b-4ef8-bb6d-6bb9bd380a11', 'd10ebc99-9c0b-4ef8-bb6d-6bb9bd380a11', 0.02, 'kg'), -- Butter
    ('e13ebc99-9c0b-4ef8-bb6d-6bb9bd380a11', 'd8eebc99-9c0b-4ef8-bb6d-6bb9bd380a11', 3, 'grams'); -- Oregano

-- Cheese Garlic Bread Recipe
INSERT INTO recipe_items (menu_item_id, raw_material_id, quantity_required, unit_of_measure)
VALUES
    ('e14ebc99-9c0b-4ef8-bb6d-6bb9bd380a11', 'd9eebc99-9c0b-4ef8-bb6d-6bb9bd380a11', 1, 'pieces'),
    ('e14ebc99-9c0b-4ef8-bb6d-6bb9bd380a11', 'd10ebc99-9c0b-4ef8-bb6d-6bb9bd380a11', 0.02, 'kg'),
    ('e14ebc99-9c0b-4ef8-bb6d-6bb9bd380a11', 'd2eebc99-9c0b-4ef8-bb6d-6bb9bd380a11', 0.08, 'kg'), -- Cheese
    ('e14ebc99-9c0b-4ef8-bb6d-6bb9bd380a11', 'd8eebc99-9c0b-4ef8-bb6d-6bb9bd380a11', 3, 'grams');

-- ============================================================================
-- VERIFICATION QUERIES (Optional - uncomment to verify data)
-- ============================================================================

-- SELECT 'Organizations' as table_name, COUNT(*) as count FROM organizations
-- UNION ALL
-- SELECT 'Outlets', COUNT(*) FROM outlets
-- UNION ALL
-- SELECT 'Menu Categories', COUNT(*) FROM menu_categories
-- UNION ALL
-- SELECT 'Menu Items', COUNT(*) FROM menu_items
-- UNION ALL
-- SELECT 'Raw Materials', COUNT(*) FROM raw_materials
-- UNION ALL
-- SELECT 'Recipe Items', COUNT(*) FROM recipe_items
-- UNION ALL
-- SELECT 'Menu Variants', COUNT(*) FROM menu_item_variants;

-- ============================================================================
-- END OF SEED DATA
-- ============================================================================

