CREATE DATABASE IF NOT EXISTS foodiehub;
USE foodiehub;

CREATE TABLE IF NOT EXISTS Customer (
    customer_id INT AUTO_INCREMENT PRIMARY KEY,
    name VARCHAR(100) NOT NULL,
    email VARCHAR(150) NOT NULL,
    phone VARCHAR(25) NOT NULL,
    address TEXT NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS Restaurant (
    restaurant_id INT AUTO_INCREMENT PRIMARY KEY,
    name VARCHAR(120) NOT NULL,
    address VARCHAR(255),
    phone VARCHAR(25),
    cuisine_type VARCHAR(80),
    is_active BOOLEAN DEFAULT TRUE
);

CREATE TABLE IF NOT EXISTS Food_Item (
    food_item_id INT AUTO_INCREMENT PRIMARY KEY,
    restaurant_id INT NOT NULL,
    name VARCHAR(120) NOT NULL,
    description TEXT,
    price DECIMAL(10,2) NOT NULL,
    image_url VARCHAR(500),
    is_available BOOLEAN DEFAULT TRUE,
    FOREIGN KEY (restaurant_id) REFERENCES Restaurant(restaurant_id)
);

CREATE TABLE IF NOT EXISTS Orders (
    order_id INT AUTO_INCREMENT PRIMARY KEY,
    customer_id INT NOT NULL,
    order_date DATETIME DEFAULT CURRENT_TIMESTAMP,
    total_amount DECIMAL(10,2) NOT NULL,
    status VARCHAR(30) DEFAULT 'Placed',
    delivery_address TEXT NOT NULL,
    FOREIGN KEY (customer_id) REFERENCES Customer(customer_id)
);

CREATE TABLE IF NOT EXISTS Order_Item (
    order_item_id INT AUTO_INCREMENT PRIMARY KEY,
    order_id INT NOT NULL,
    food_item_id INT NOT NULL,
    quantity INT NOT NULL,
    unit_price DECIMAL(10,2) NOT NULL,
    FOREIGN KEY (order_id) REFERENCES Orders(order_id),
    FOREIGN KEY (food_item_id) REFERENCES Food_Item(food_item_id)
);

CREATE TABLE IF NOT EXISTS Payment (
    payment_id INT AUTO_INCREMENT PRIMARY KEY,
    order_id INT NOT NULL,
    amount DECIMAL(10,2) NOT NULL,
    payment_method VARCHAR(40) NOT NULL,
    payment_status VARCHAR(30) DEFAULT 'Pending',
    payment_date DATETIME NULL,
    FOREIGN KEY (order_id) REFERENCES Orders(order_id)
);

CREATE TABLE IF NOT EXISTS Delivery (
    delivery_id INT AUTO_INCREMENT PRIMARY KEY,
    order_id INT NOT NULL,
    delivery_status VARCHAR(40) DEFAULT 'Preparing',
    delivery_person VARCHAR(100),
    delivery_address TEXT NOT NULL,
    estimated_delivery DATETIME NULL,
    FOREIGN KEY (order_id) REFERENCES Orders(order_id)
);

INSERT INTO Restaurant (name, address, phone, cuisine_type) VALUES
('Spice Route', 'Main Road', '9000000001', 'Indian'),
('Pasta Corner', 'City Centre', '9000000002', 'Italian'),
('Green Bowl', 'Market Street', '9000000003', 'Healthy');

INSERT INTO Food_Item (restaurant_id, name, description, price, image_url) VALUES
(1, 'Paneer Butter Masala', 'Creamy paneer curry served with a rich tomato gravy.', 220.00, 'https://images.unsplash.com/photo-1631452180519-c014fe946bc7?auto=format&fit=crop&w=900&q=80'),
(1, 'Veg Biryani', 'Fragrant rice, vegetables and aromatic spices.', 180.00, 'https://images.unsplash.com/photo-1589302168068-964664d93dc0?auto=format&fit=crop&w=900&q=80'),
(2, 'Creamy Alfredo Pasta', 'Pasta in a smooth creamy sauce.', 250.00, 'https://images.unsplash.com/photo-1645112411341-6c4fd023714a?auto=format&fit=crop&w=900&q=80'),
(2, 'Margherita Pizza', 'Classic pizza with tomato, mozzarella and basil.', 280.00, 'https://images.unsplash.com/photo-1579751626657-72bc17010498?auto=format&fit=crop&w=900&q=80'),
(3, 'Fresh Buddha Bowl', 'A colourful bowl of vegetables, grains and greens.', 190.00, 'https://images.unsplash.com/photo-1512621776951-a57141f2eefd?auto=format&fit=crop&w=900&q=80');
