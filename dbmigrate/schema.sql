-- ============================================
-- Edge Data Monitoring System - Бүрэн Database Schema
-- Сүүлийн шинэчлэл: 2026-05-16
-- Хувилбар: 1.0.0 (Production-ready)
-- ============================================

-- Database үүсгэх (хэрэв байхгүй бол)
CREATE DATABASE IF NOT EXISTS eco2 CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
USE eco2;

-- ============================================
-- 1. ХЭРЭГЛЭГЧДИЙН УДИРДЛАГА
-- ============================================

-- Админ хэрэглэгчдийн table
CREATE TABLE IF NOT EXISTS users (
    id INT AUTO_INCREMENT PRIMARY KEY,
    username VARCHAR(50) UNIQUE NOT NULL,
    email VARCHAR(100) UNIQUE NOT NULL,
    hashed_password VARCHAR(255) NOT NULL,
    full_name VARCHAR(100),
    is_active BOOLEAN DEFAULT TRUE,
    is_admin BOOLEAN DEFAULT FALSE,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    INDEX idx_username (username),
    INDEX idx_email (email)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci
COMMENT='Системийн хэрэглэгчид';

-- ============================================
-- 2. БАЙРШИЛ БОЛОН ОБЪЕКТУУД
-- ============================================

-- Байршлууд (Объектууд)
CREATE TABLE IF NOT EXISTS locations (
    id INT AUTO_INCREMENT PRIMARY KEY,
    uuid VARCHAR(36) UNIQUE NOT NULL COMMENT 'Байршлын UUID - бүх sensor энэ UUID ашиглана',
    name VARCHAR(100) NOT NULL COMMENT 'Байршлын нэр (жишээ: Чингэлтэй 55р айл)',
    address VARCHAR(255),
    latitude DECIMAL(10, 8),
    longitude DECIMAL(11, 8),
    description TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    INDEX idx_uuid (uuid),
    INDEX idx_name (name)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci
COMMENT='Байршлууд - UUID-тай объектууд';

-- Нарны цахилгааны систем
CREATE TABLE IF NOT EXISTS solar_systems (
    id INT AUTO_INCREMENT PRIMARY KEY,
    uuid VARCHAR(36) UNIQUE NOT NULL,
    location_id INT NOT NULL,
    system_name VARCHAR(100) NOT NULL,
    capacity_kw DECIMAL(10, 2),
    installation_date DATE,
    status ENUM('active', 'inactive', 'maintenance') DEFAULT 'active',
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    FOREIGN KEY (location_id) REFERENCES locations(id) ON DELETE CASCADE,
    INDEX idx_location (location_id),
    INDEX idx_uuid (uuid)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci
COMMENT='Нарны цахилгааны системүүд';

-- Инвертерийн мэдээлэл
CREATE TABLE IF NOT EXISTS inverters (
    id INT AUTO_INCREMENT PRIMARY KEY,
    uuid VARCHAR(36) UNIQUE NOT NULL,
    solar_system_id INT NOT NULL,
    inverter_name VARCHAR(100) NOT NULL,
    model VARCHAR(100),
    capacity_kw DECIMAL(10, 2),
    serial_number VARCHAR(100),
    status ENUM('online', 'offline', 'error') DEFAULT 'online',
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    FOREIGN KEY (solar_system_id) REFERENCES solar_systems(id) ON DELETE CASCADE,
    INDEX idx_solar_system (solar_system_id),
    INDEX idx_uuid (uuid)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci
COMMENT='Инвертерүүд';

-- ============================================
-- 3. ЦАХИЛГААНЫ МЭДЭЭЛЭЛ
-- ============================================

-- Цахилгааны хэрэглээ болон үйлдвэрлэл
CREATE TABLE IF NOT EXISTS power_data (
    id BIGINT AUTO_INCREMENT PRIMARY KEY,
    location_id INT NOT NULL,
    solar_system_id INT,
    inverter_id INT,
    solar_production_kw DECIMAL(10, 3) DEFAULT 0 COMMENT 'Нарнаас үйлдвэрлэсэн (kW)',
    grid_consumption_kw DECIMAL(10, 3) DEFAULT 0 COMMENT 'Төвөөс хэрэглэсэн (kW)',
    total_consumption_kw DECIMAL(10, 3) DEFAULT 0 COMMENT 'Нийт хэрэглээ (kW)',
    battery_level_percent DECIMAL(5, 2) COMMENT 'Батерейн түвшин (%)',
    timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (location_id) REFERENCES locations(id) ON DELETE CASCADE,
    FOREIGN KEY (solar_system_id) REFERENCES solar_systems(id) ON DELETE SET NULL,
    FOREIGN KEY (inverter_id) REFERENCES inverters(id) ON DELETE SET NULL,
    INDEX idx_timestamp (timestamp),
    INDEX idx_location_timestamp (location_id, timestamp)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci
COMMENT='Цахилгааны үйлдвэрлэл болон хэрэглээний мэдээлэл';

-- ============================================
-- 4. СЕНСОРЫН СИСТЕМ
-- ============================================

-- Сенсорын төрлүүд
CREATE TABLE IF NOT EXISTS sensor_types (
    id INT AUTO_INCREMENT PRIMARY KEY,
    type_name VARCHAR(50) UNIQUE NOT NULL,
    description TEXT,
    unit VARCHAR(20),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci
COMMENT='Сенсорын төрлүүд';

-- Сенсорууд (Sensor online/offline status tracking)
CREATE TABLE IF NOT EXISTS sensors (
    id INT AUTO_INCREMENT PRIMARY KEY,
    location_id INT NOT NULL,
    sensor_type_id INT NOT NULL,
    sensor_name VARCHAR(100) NOT NULL,
    sensor_id_code VARCHAR(36) NOT NULL COMMENT 'Байршлын UUID - бүх sensor ижил UUID ашиглана',
    status ENUM('active', 'inactive', 'error') DEFAULT 'active',
    last_data_received TIMESTAMP NULL COMMENT 'Сүүлийн дата ирсэн цаг - online/offline status-д ашиглана',
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    FOREIGN KEY (location_id) REFERENCES locations(id) ON DELETE CASCADE,
    FOREIGN KEY (sensor_type_id) REFERENCES sensor_types(id) ON DELETE CASCADE,
    INDEX idx_location (location_id),
    INDEX idx_sensor_type (sensor_type_id),
    INDEX idx_sensor_code_type (sensor_id_code, sensor_type_id) COMMENT 'UUID + төрлөөр хайх',
    INDEX idx_last_data_received (last_data_received) COMMENT 'Online/offline status шалгахад'
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci
COMMENT='Сенсорууд - байршлын UUID ашиглана';

-- ============================================
-- 5. СЕНСОРЫН МЭДЭЭЛЭЛ
-- ============================================

-- Агаарын чанарын мэдээлэл
CREATE TABLE IF NOT EXISTS air_quality_data (
    id BIGINT AUTO_INCREMENT PRIMARY KEY,
    sensor_id INT NOT NULL,
    temperature DECIMAL(5, 2) COMMENT 'Температур (°C)',
    humidity DECIMAL(5, 2) COMMENT 'Чийгшил (%)',
    co2_ppm DECIMAL(10, 2) COMMENT 'CO2 (ppm)',
    pm25 DECIMAL(10, 2) COMMENT 'PM2.5 тоосонцор',
    pm10 DECIMAL(10, 2) COMMENT 'PM10 тоосонцор',
    voc DECIMAL(10, 2) COMMENT 'VOC (Volatile Organic Compounds)',
    timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (sensor_id) REFERENCES sensors(id) ON DELETE CASCADE,
    INDEX idx_sensor_timestamp (sensor_id, timestamp)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci
COMMENT='Агаарын чанарын sensor мэдээлэл';

-- Усны савны мэдээлэл
CREATE TABLE IF NOT EXISTS water_tank_data (
    id BIGINT AUTO_INCREMENT PRIMARY KEY,
    sensor_id INT NOT NULL,
    water_level_percent DECIMAL(5, 2) COMMENT 'Усны түвшин (%)',
    water_level_liters DECIMAL(10, 2) COMMENT 'Усны хэмжээ (литр)',
    tank_capacity_liters DECIMAL(10, 2) COMMENT 'Савны багтаамж (литр)',
    timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (sensor_id) REFERENCES sensors(id) ON DELETE CASCADE,
    INDEX idx_sensor_timestamp (sensor_id, timestamp)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci
COMMENT='Усны савны sensor мэдээлэл';

-- Хаалга болон хөдөлгөөний мэдээлэл
CREATE TABLE IF NOT EXISTS motion_door_data (
    id BIGINT AUTO_INCREMENT PRIMARY KEY,
    sensor_id INT NOT NULL,
    event_type ENUM('door_open', 'door_close', 'motion_detected', 'motion_stopped') NOT NULL,
    status BOOLEAN,
    timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (sensor_id) REFERENCES sensors(id) ON DELETE CASCADE,
    INDEX idx_sensor_timestamp (sensor_id, timestamp),
    INDEX idx_event_type (event_type)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci
COMMENT='Хаалга болон хөдөлгөөний sensor мэдээлэл';

-- Гал болон утааны мэдээлэл
CREATE TABLE IF NOT EXISTS fire_smoke_data (
    id BIGINT AUTO_INCREMENT PRIMARY KEY,
    sensor_id INT NOT NULL,
    fire_detected BOOLEAN DEFAULT FALSE COMMENT 'Гал илэрсэн эсэх',
    smoke_detected BOOLEAN DEFAULT FALSE COMMENT 'Утаа илэрсэн эсэх',
    smoke_level_ppm DECIMAL(10, 2) COMMENT 'Утааны түвшин (ppm)',
    temperature DECIMAL(5, 2) COMMENT 'Температур (°C)',
    alert_level ENUM('normal', 'warning', 'critical') DEFAULT 'normal' COMMENT 'Сэрэмжлүүлгийн түвшин',
    timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (sensor_id) REFERENCES sensors(id) ON DELETE CASCADE,
    INDEX idx_sensor_timestamp (sensor_id, timestamp),
    INDEX idx_alert_level (alert_level)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci
COMMENT='Гал болон утааны sensor мэдээлэл';

-- Power meter мэдээлэл (3 төрөл: solar_input, grid_input, output)
CREATE TABLE IF NOT EXISTS power_meter_data (
    id BIGINT AUTO_INCREMENT PRIMARY KEY,
    sensor_id INT NOT NULL,
    meter_type ENUM('solar_input', 'grid_input', 'output') DEFAULT 'output' COMMENT 'Power meter төрөл',
    voltage DECIMAL(10, 2) COMMENT 'Хүчдэл (V)',
    current DECIMAL(10, 3) COMMENT 'Гүйдэл (A)',
    power_kw DECIMAL(10, 3) COMMENT 'Чадал (kW)',
    energy_kwh DECIMAL(15, 3) COMMENT 'Эрчим хүч (kWh)',
    power_factor DECIMAL(4, 3) COMMENT 'Power factor',
    frequency DECIMAL(5, 2) COMMENT 'Давтамж (Hz)',
    timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (sensor_id) REFERENCES sensors(id) ON DELETE CASCADE,
    INDEX idx_sensor_timestamp (sensor_id, timestamp),
    INDEX idx_meter_type (meter_type) COMMENT 'Meter төрлөөр хайх'
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci
COMMENT='Power meter мэдээлэл - 3 төрөл';

-- ============================================
-- 6. АНХДАГЧ МЭДЭЭЛЭЛ
-- ============================================

-- Сенсорын төрлүүдийг оруулах
INSERT INTO sensor_types (type_name, description, unit) VALUES
('power_meter', 'Цахилгааны хэмжигч', 'kW'),
('air_quality', 'Агаарын чанарын sensor', 'ppm'),
('water_tank', 'Усны савны sensor', 'liters'),
('door_sensor', 'Хаалганы sensor', 'boolean'),
('motion_sensor', 'Хөдөлгөөний sensor', 'boolean'),
('fire_sensor', 'Галын sensor', 'boolean'),
('smoke_sensor', 'Утааны sensor', 'ppm')
ON DUPLICATE KEY UPDATE description=VALUES(description);

-- Анхдагч админ хэрэглэгч
-- Username: admin
-- Password: admin123
-- Жич: Production орчинд нууц үгийг заавал солино уу!
INSERT INTO users (username, email, hashed_password, full_name, is_active, is_admin) VALUES
('admin', 'admin@edgedata.mn', '$2b$12$LQv3c1yqBWVHxkd0LHAkCOYz6TtxMQJqhN8/LewY5GyYqVr/qvQu6', 'System Administrator', TRUE, TRUE)
ON DUPLICATE KEY UPDATE email=VALUES(email);

-- ============================================
-- SCHEMA ТАЙЛБАР
-- ============================================

/*
СИСТЕМИЙН ОНЦЛОГ:
-----------------
✅ UUID-based sensor систем
✅ Sensor online/offline status tracking (5 минутын timeout)
✅ Power meter 3 төрөл (solar_input, grid_input, output)
✅ Binary sensors (Door, Motion, Fire, Smoke)
✅ Real-time мониторинг
✅ JWT authentication
✅ Production-ready

UUID ЛОГИК:
-----------
1. Байршил үүсгэхэд UUID автоматаар үүснэ
2. Тухайн байршилд 7 төрлийн sensor автоматаар үүснэ
3. Бүх sensor ижил UUID (байршлын UUID) ашиглана
4. Sensor төрлөөр (sensor_type_id) ялгагдана

ЖИШЭЭ:
------
Чингэлтэй 55р айл:
  - UUID: a1b2c3d4-e5f6-7890-abcd-ef1234567890
  - 7 sensor (бүгд энэ UUID ашиглана):
    * Power meter (type_id=1)
    * Агаарын чанар (type_id=2)
    * Усны сав (type_id=3)
    * Хаалга (type_id=4)
    * Хөдөлгөөн (type_id=5)
    * Гал (type_id=6)
    * Утаа (type_id=7)

SENSOR ONLINE/OFFLINE STATUS:
-----------------------------
- last_data_received талбар дата ирэх бүрд шинэчлэгдэнэ
- 5 минут дотор дата ирсэн = Идэвхтэй (Online)
- 5+ минут дата ирээгүй = Холболт салсан (Offline)
- Хэзээ ч дата ирээгүй = Мэдээлэл байхгүй (No Data)

POWER METER ТӨРЛҮҮД:
--------------------
1. solar_input - Нарнаас орж ирэх цахилгаан
2. grid_input - Төвөөс орж ирэх цахилгаан
3. output - Гарч байгаа цахилгаан (хэрэглээ)

API ENDPOINTS:
--------------
POST /sensors/air-quality/uuid/{location_uuid}
POST /sensors/power-meter/uuid/{location_uuid}
POST /sensors/water-tank/uuid/{location_uuid}
POST /sensors/motion-door/uuid/{location_uuid}
POST /sensors/fire-smoke/uuid/{location_uuid}

ДАВУУ ТАЛ:
----------
✅ Нэг объект = нэг UUID
✅ Sensor төрөл санах шаардлагагүй
✅ Хялбар удирдлага
✅ Хэрэгжүүлэхэд хялбар
✅ Real-time status tracking
✅ Multi-source power monitoring

ХУВИЛБАР:
---------
v1.0.0 - 2026-05-16
- Production-ready
- Docker support
- Sensor online/offline tracking
- Power meter 3 төрөл
- Binary sensors grouped
- Interactive chart filtering
- Edge Data LLC rebranding
*/

