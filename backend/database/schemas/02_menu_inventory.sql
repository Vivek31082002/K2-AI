-- ============================================================================
-- K2 AI QSR Platform - Menu and Inventory Schema
-- ============================================================================
-- This file contains tables for menu items, variants, raw materials,
-- recipes (BOM), and inventory management
-- ============================================================================

-- Menu categories: Organize menu items (e.g., Pizzas, Sides, Beverages)
CREATE TABLE menu_categories (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    organization_id UUID NOT NULL REFERENCES organizations(id) ON DELETE CASCADE,
    name VARCHAR(255) NOT NULL,
    description TEXT,
    display_order INTEGER DEFAULT 0, -- For ordering categories in menu
    is_active BOOLEAN DEFAULT TRUE,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
    
    CONSTRAINT uq_org_category_name UNIQUE (organization_id, name)
);

-- Menu items: Individual food items (e.g., Margherita Pizza, Garlic Bread)
CREATE TABLE menu_items (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    organization_id UUID NOT NULL REFERENCES organizations(id) ON DELETE CASCADE,
    category_id UUID REFERENCES menu_categories(id) ON DELETE SET NULL,
    item_code VARCHAR(100) NOT NULL, -- Unique item code (e.g., 'PIZ001')
    name VARCHAR(255) NOT NULL,
    description TEXT,
    base_price DECIMAL(10, 2) NOT NULL, -- Base selling price
    cost_per_item DECIMAL(10, 2), -- Cost to make (for profit calculation)
    preparation_time_minutes INTEGER, -- Estimated prep time in minutes
    is_vegetarian BOOLEAN,
    is_available BOOLEAN DEFAULT TRUE,
    display_order INTEGER DEFAULT 0,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
    
    CONSTRAINT chk_base_price CHECK (base_price >= 0),
    CONSTRAINT chk_cost_per_item CHECK (cost_per_item IS NULL OR cost_per_item >= 0),
    CONSTRAINT chk_preparation_time CHECK (preparation_time_minutes IS NULL OR preparation_time_minutes > 0),
    CONSTRAINT uq_org_item_code UNIQUE (organization_id, item_code)
);

-- Menu item variants: Sizes, toppings, customizations (e.g., Small/Medium/Large, Extra Cheese)
CREATE TABLE menu_item_variants (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    menu_item_id UUID NOT NULL REFERENCES menu_items(id) ON DELETE CASCADE,
    variant_type VARCHAR(50) NOT NULL, -- 'size', 'topping', 'customization'
    variant_name VARCHAR(255) NOT NULL, -- e.g., 'Large', 'Extra Cheese'
    price_modifier DECIMAL(10, 2) DEFAULT 0, -- Additional price for this variant
    cost_modifier DECIMAL(10, 2) DEFAULT 0, -- Additional cost for this variant
    is_default BOOLEAN DEFAULT FALSE, -- Default variant selection
    is_available BOOLEAN DEFAULT TRUE,
    display_order INTEGER DEFAULT 0,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
    
    CONSTRAINT chk_price_modifier CHECK (price_modifier >= -999999.99),
    CONSTRAINT chk_cost_modifier CHECK (cost_modifier >= -999999.99),
    CONSTRAINT chk_variant_type CHECK (variant_type IN ('size', 'topping', 'customization', 'other'))
);

-- Raw materials: Ingredients and supplies used in recipes
CREATE TABLE raw_materials (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    organization_id UUID NOT NULL REFERENCES organizations(id) ON DELETE CASCADE,
    material_code VARCHAR(100) NOT NULL, -- Unique material code (e.g., 'ING001')
    name VARCHAR(255) NOT NULL,
    unit_of_measure VARCHAR(50) NOT NULL, -- 'kg', 'liters', 'pieces', 'grams'
    storage_type VARCHAR(50), -- 'refrigerated', 'frozen', 'dry', 'ambient'
    shelf_life_days INTEGER, -- Shelf life in days
    reorder_point DECIMAL(10, 3), -- Minimum stock level before reordering
    is_active BOOLEAN DEFAULT TRUE,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
    
    CONSTRAINT chk_shelf_life CHECK (shelf_life_days IS NULL OR shelf_life_days > 0),
    CONSTRAINT chk_reorder_point CHECK (reorder_point IS NULL OR reorder_point >= 0),
    CONSTRAINT uq_org_material_code UNIQUE (organization_id, material_code)
);

-- Recipe items: Bill of Materials (BOM) - ingredients required per menu item
CREATE TABLE recipe_items (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    menu_item_id UUID NOT NULL REFERENCES menu_items(id) ON DELETE CASCADE,
    raw_material_id UUID NOT NULL REFERENCES raw_materials(id) ON DELETE CASCADE,
    quantity_required DECIMAL(10, 3) NOT NULL, -- Quantity needed per serving
    unit_of_measure VARCHAR(50) NOT NULL, -- Unit for this recipe (may differ from material's base unit)
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
    
    CONSTRAINT chk_quantity_required CHECK (quantity_required > 0),
    CONSTRAINT uq_menu_item_material UNIQUE (menu_item_id, raw_material_id)
);

-- Inventory: Current stock levels per outlet
CREATE TABLE inventory (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    outlet_id UUID NOT NULL REFERENCES outlets(id) ON DELETE CASCADE,
    raw_material_id UUID NOT NULL REFERENCES raw_materials(id) ON DELETE CASCADE,
    current_stock DECIMAL(10, 3) NOT NULL DEFAULT 0, -- Current quantity in stock
    unit_of_measure VARCHAR(50) NOT NULL,
    last_updated TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
    
    CONSTRAINT chk_current_stock CHECK (current_stock >= 0),
    CONSTRAINT uq_outlet_material UNIQUE (outlet_id, raw_material_id)
);

-- Inventory transactions: All stock movements (purchases, consumption, adjustments)
CREATE TABLE inventory_transactions (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    outlet_id UUID NOT NULL REFERENCES outlets(id) ON DELETE CASCADE,
    raw_material_id UUID NOT NULL REFERENCES raw_materials(id) ON DELETE CASCADE,
    transaction_type VARCHAR(50) NOT NULL, -- 'purchase', 'consumption', 'adjustment', 'waste', 'transfer'
    quantity DECIMAL(10, 3) NOT NULL, -- Positive for additions, negative for deductions
    unit_of_measure VARCHAR(50) NOT NULL,
    unit_cost DECIMAL(10, 2), -- Cost per unit for purchases
    total_cost DECIMAL(10, 2), -- Total transaction cost
    reference_order_id UUID, -- Link to order if consumption is from an order
    notes TEXT,
    transaction_date TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
    
    CONSTRAINT chk_transaction_type CHECK (
        transaction_type IN ('purchase', 'consumption', 'adjustment', 'waste', 'transfer', 'return')
    ),
    CONSTRAINT chk_quantity_nonzero CHECK (quantity != 0),
    CONSTRAINT chk_unit_cost CHECK (unit_cost IS NULL OR unit_cost >= 0),
    CONSTRAINT chk_total_cost CHECK (total_cost IS NULL OR total_cost >= 0)
);

-- Indexes for performance
CREATE INDEX idx_menu_categories_organization_id ON menu_categories(organization_id);
CREATE INDEX idx_menu_items_organization_id ON menu_items(organization_id);
CREATE INDEX idx_menu_items_category_id ON menu_items(category_id);
CREATE INDEX idx_menu_items_item_code ON menu_items(item_code);
CREATE INDEX idx_menu_items_is_available ON menu_items(is_available);
CREATE INDEX idx_menu_item_variants_menu_item_id ON menu_item_variants(menu_item_id);
CREATE INDEX idx_raw_materials_organization_id ON raw_materials(organization_id);
CREATE INDEX idx_raw_materials_material_code ON raw_materials(material_code);
CREATE INDEX idx_recipe_items_menu_item_id ON recipe_items(menu_item_id);
CREATE INDEX idx_recipe_items_raw_material_id ON recipe_items(raw_material_id);
CREATE INDEX idx_inventory_outlet_id ON inventory(outlet_id);
CREATE INDEX idx_inventory_raw_material_id ON inventory(raw_material_id);
CREATE INDEX idx_inventory_transactions_outlet_id ON inventory_transactions(outlet_id);
CREATE INDEX idx_inventory_transactions_raw_material_id ON inventory_transactions(raw_material_id);
CREATE INDEX idx_inventory_transactions_type ON inventory_transactions(transaction_type);
CREATE INDEX idx_inventory_transactions_date ON inventory_transactions(transaction_date);
CREATE INDEX idx_inventory_transactions_reference_order ON inventory_transactions(reference_order_id);

-- Comments for documentation
COMMENT ON TABLE menu_categories IS 'Categories to organize menu items (e.g., Pizzas, Sides, Beverages)';
COMMENT ON TABLE menu_items IS 'Individual food items with pricing and cost information';
COMMENT ON TABLE menu_item_variants IS 'Variants of menu items (sizes, toppings, customizations)';
COMMENT ON TABLE raw_materials IS 'Ingredients and supplies used in recipes';
COMMENT ON TABLE recipe_items IS 'Bill of Materials (BOM) showing ingredients required per menu item';
COMMENT ON TABLE inventory IS 'Current stock levels for raw materials per outlet';
COMMENT ON TABLE inventory_transactions IS 'All stock movements including purchases, consumption, and adjustments';

COMMENT ON COLUMN menu_items.cost_per_item IS 'Cost to make this item (used for profit margin calculations)';
COMMENT ON COLUMN menu_item_variants.price_modifier IS 'Additional price added/subtracted for this variant';
COMMENT ON COLUMN raw_materials.storage_type IS 'Storage requirements: refrigerated, frozen, dry, ambient';
COMMENT ON COLUMN inventory_transactions.quantity IS 'Positive for additions (purchases), negative for deductions (consumption)';

-- Triggers to update updated_at timestamp
CREATE TRIGGER update_menu_categories_updated_at
    BEFORE UPDATE ON menu_categories
    FOR EACH ROW
    EXECUTE FUNCTION update_updated_at_column();

CREATE TRIGGER update_menu_items_updated_at
    BEFORE UPDATE ON menu_items
    FOR EACH ROW
    EXECUTE FUNCTION update_updated_at_column();

CREATE TRIGGER update_menu_item_variants_updated_at
    BEFORE UPDATE ON menu_item_variants
    FOR EACH ROW
    EXECUTE FUNCTION update_updated_at_column();

CREATE TRIGGER update_raw_materials_updated_at
    BEFORE UPDATE ON raw_materials
    FOR EACH ROW
    EXECUTE FUNCTION update_updated_at_column();

CREATE TRIGGER update_recipe_items_updated_at
    BEFORE UPDATE ON recipe_items
    FOR EACH ROW
    EXECUTE FUNCTION update_updated_at_column();

CREATE TRIGGER update_inventory_updated_at
    BEFORE UPDATE ON inventory
    FOR EACH ROW
    EXECUTE FUNCTION update_updated_at_column();

