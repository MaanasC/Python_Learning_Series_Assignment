CREATE DATABASE IF NOT EXISTS asset_tracking_db;

USE asset_tracking_db;

CREATE TABLE IF NOT EXISTS users (
    user_id INT AUTO_INCREMENT PRIMARY KEY,
    username VARCHAR(50) UNIQUE NOT NULL,
    password VARCHAR(100) NOT NULL
);

CREATE TABLE IF NOT EXISTS assets (
    asset_id INT AUTO_INCREMENT PRIMARY KEY,
    asset_name VARCHAR(100) NOT NULL,
    serial_number VARCHAR(50) UNIQUE NOT NULL,
    purchase_date DATE NOT NULL,
    location VARCHAR(100) NOT NULL,
    condition_status VARCHAR(20) NOT NULL,
    next_maintenance_date DATE NOT NULL
);

CREATE TABLE IF NOT EXISTS maintenance_records (
    record_id INT AUTO_INCREMENT PRIMARY KEY,
    asset_id INT NOT NULL,
    service_date DATE NOT NULL,
    work_description TEXT NOT NULL,
    maintenance_cost DECIMAL(10, 2) NOT NULL,
    FOREIGN KEY (asset_id) REFERENCES assets(asset_id) ON DELETE CASCADE
);

INSERT INTO users (username, password) 
VALUES ('admin', 'admin123')
ON DUPLICATE KEY UPDATE username=username;

INSERT INTO assets (asset_name, serial_number, purchase_date, location, condition_status, next_maintenance_date)
VALUES ('CNC Machine A1', 'CNC-2023-001', '2023-01-15', 'Workshop A', 'Good', '2025-01-15'),
	   ('Hydraulic Press B2', 'HYD-2022-045', '2022-06-20', 'Workshop B', 'Needs Repair', '2024-12-01');
       
INSERT INTO maintenance_records (asset_id, service_date, work_description, maintenance_cost)
VALUES (1, '2024-07-15', 'Regular servicing and lubrication of moving parts', 5500.00),
       (2, '2024-11-10', 'Replaced hydraulic pump and seals', 15000.00),
	   (3, '2024-10-05', 'Emergency brake repair and tire replacement', 8500.00),
       (1, '2024-10-20', 'Software update and calibration', 3200.00);