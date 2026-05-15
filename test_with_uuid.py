#!/usr/bin/env python3
"""
Байршлын UUID ашиглан тест мэдээлэл илгээх
"""

import requests
import random
import time
from datetime import datetime
import sys

API_URL = "http://localhost:8000"

# Энд байршлын UUID-г оруулна уу
LOCATION_UUID = None

def get_location_uuid_from_db():
    """Database-аас байршлын UUID авах"""
    try:
        import pymysql
        from config.settings import settings
        
        connection = pymysql.connect(
            host=settings.DB_HOST,
            port=settings.DB_PORT,
            user=settings.DB_USER,
            password=settings.DB_PASSWORD,
            database=settings.DB_NAME,
            charset='utf8mb4',
            cursorclass=pymysql.cursors.DictCursor
        )
        
        with connection.cursor() as cursor:
            cursor.execute("SELECT uuid, name FROM locations ORDER BY created_at DESC LIMIT 1")
            location = cursor.fetchone()
            
            if location:
                print(f"✅ Байршил олдлоо: {location['name']}")
                print(f"   UUID: {location['uuid']}")
                return location['uuid']
            else:
                print("⚠️  Байршил олдсонгүй!")
                return None
        
        connection.close()
        
    except Exception as e:
        print(f"❌ Database алдаа: {e}")
        return None

def send_air_quality(uuid: str):
    """Агаарын чанарын мэдээлэл илгээх"""
    data = {
        "temperature": round(random.uniform(18, 28), 2),
        "humidity": round(random.uniform(30, 70), 2),
        "co2_ppm": round(random.uniform(400, 1000), 2),
        "pm25": round(random.uniform(5, 50), 2),
        "pm10": round(random.uniform(10, 80), 2),
        "voc": round(random.uniform(0.1, 2.0), 2)
    }
    
    try:
        response = requests.post(
            f"{API_URL}/sensors/air-quality/uuid/{uuid}",
            json=data,
            timeout=5
        )
        if response.status_code == 201:
            print(f"  ✅ Агаарын чанар: T={data['temperature']}°C, H={data['humidity']}%, CO2={data['co2_ppm']}ppm")
            return True
        else:
            print(f"  ❌ Агаарын чанар алдаа: {response.status_code} - {response.text}")
            return False
    except Exception as e:
        print(f"  ❌ Агаарын чанар холболтын алдаа: {e}")
        return False

def send_power_meter(uuid: str):
    """Power meter мэдээлэл илгээх - 3 төрлийн хэмжигч"""
    
    # 1. SOLAR INPUT - Нарнаас инвертер рүү орох
    solar_power = round(random.uniform(3.0, 8.0), 2)  # 3-8 kW нарны үйлдвэрлэл
    solar_voltage = round(random.uniform(215, 225), 2)
    solar_current = round(solar_power * 1000 / solar_voltage, 3)
    
    solar_data = {
        "meter_type": "solar_input",
        "voltage": solar_voltage,
        "current": solar_current,
        "power_kw": solar_power,
        "energy_kwh": round(random.uniform(50, 200), 3),
        "power_factor": round(random.uniform(0.95, 0.99), 3),
        "frequency": round(random.uniform(49.8, 50.2), 2)
    }
    
    # 2. GRID INPUT - Станцаас инвертер рүү орох
    grid_power = round(random.uniform(1.0, 4.0), 2)  # 1-4 kW станцын хэрэглээ
    grid_voltage = round(random.uniform(215, 225), 2)
    grid_current = round(grid_power * 1000 / grid_voltage, 3)
    
    grid_data = {
        "meter_type": "grid_input",
        "voltage": grid_voltage,
        "current": grid_current,
        "power_kw": grid_power,
        "energy_kwh": round(random.uniform(30, 150), 3),
        "power_factor": round(random.uniform(0.90, 0.95), 3),
        "frequency": round(random.uniform(49.8, 50.2), 2)
    }
    
    # 3. OUTPUT - Инвертерээс байршил руу гарах (нийт хэрэглээ)
    output_power = round(solar_power + grid_power - random.uniform(0.1, 0.5), 2)  # Бага зэрэг алдагдалтай
    output_voltage = round(random.uniform(215, 225), 2)
    output_current = round(output_power * 1000 / output_voltage, 3)
    
    output_data = {
        "meter_type": "output",
        "voltage": output_voltage,
        "current": output_current,
        "power_kw": output_power,
        "energy_kwh": round(random.uniform(80, 350), 3),
        "power_factor": round(random.uniform(0.92, 0.98), 3),
        "frequency": round(random.uniform(49.8, 50.2), 2)
    }
    
    success_count = 0
    
    # Нарны оролт илгээх
    try:
        response = requests.post(
            f"{API_URL}/sensors/power-meter/uuid/{uuid}",
            json=solar_data,
            timeout=5
        )
        if response.status_code == 201:
            print(f"  ✅ ☀️  Нарны оролт: {solar_data['power_kw']}kW")
            success_count += 1
        else:
            print(f"  ❌ Нарны оролт алдаа: {response.status_code}")
    except Exception as e:
        print(f"  ❌ Нарны оролт холболтын алдаа: {e}")
    
    time.sleep(0.3)
    
    # Станцын оролт илгээх
    try:
        response = requests.post(
            f"{API_URL}/sensors/power-meter/uuid/{uuid}",
            json=grid_data,
            timeout=5
        )
        if response.status_code == 201:
            print(f"  ✅ ⚡ Станцын оролт: {grid_data['power_kw']}kW")
            success_count += 1
        else:
            print(f"  ❌ Станцын оролт алдаа: {response.status_code}")
    except Exception as e:
        print(f"  ❌ Станцын оролт холболтын алдаа: {e}")
    
    time.sleep(0.3)
    
    # Гаралт илгээх
    try:
        response = requests.post(
            f"{API_URL}/sensors/power-meter/uuid/{uuid}",
            json=output_data,
            timeout=5
        )
        if response.status_code == 201:
            print(f"  ✅ 🏠 Гаралт (Хэрэглээ): {output_data['power_kw']}kW")
            success_count += 1
        else:
            print(f"  ❌ Гаралт алдаа: {response.status_code}")
    except Exception as e:
        print(f"  ❌ Гаралт холболтын алдаа: {e}")
    
    # Нийлбэр харуулах
    if success_count == 3:
        efficiency = round((output_power / (solar_power + grid_power)) * 100, 1)
        print(f"     💡 Нийт оролт: {solar_power + grid_power:.2f}kW → Гаралт: {output_power:.2f}kW (Үр ашиг: {efficiency}%)")
    
    return success_count == 3

def send_water_tank(uuid: str):
    """Усны савны мэдээлэл илгээх"""
    tank_capacity = 1000
    water_level_percent = round(random.uniform(20, 95), 2)
    water_level_liters = round(tank_capacity * water_level_percent / 100, 2)
    
    data = {
        "water_level_percent": water_level_percent,
        "water_level_liters": water_level_liters,
        "tank_capacity_liters": tank_capacity
    }
    
    try:
        response = requests.post(
            f"{API_URL}/sensors/water-tank/uuid/{uuid}",
            json=data,
            timeout=5
        )
        if response.status_code == 201:
            print(f"  ✅ Усны сав: {data['water_level_percent']}% ({data['water_level_liters']}л)")
            return True
        else:
            print(f"  ❌ Усны сав алдаа: {response.status_code} - {response.text}")
            return False
    except Exception as e:
        print(f"  ❌ Усны сав холболтын алдаа: {e}")
        return False

def send_motion_door(uuid: str):
    """Хаалга/хөдөлгөөний мэдээлэл илгээх"""
    events = ["door_open", "door_close", "motion_detected", "motion_stopped"]
    event_type = random.choice(events)
    
    data = {
        "event_type": event_type,
        "status": event_type in ["door_open", "motion_detected"]
    }
    
    try:
        response = requests.post(
            f"{API_URL}/sensors/motion-door/uuid/{uuid}",
            json=data,
            timeout=5
        )
        if response.status_code == 201:
            print(f"  ✅ Хаалга/Хөдөлгөөн: {event_type}")
            return True
        else:
            print(f"  ❌ Хаалга/Хөдөлгөөн алдаа: {response.status_code} - {response.text}")
            return False
    except Exception as e:
        print(f"  ❌ Хаалга/Хөдөлгөөн холболтын алдаа: {e}")
        return False

def send_fire_smoke(uuid: str):
    """Гал/утааны мэдээлэл илгээх"""
    smoke_detected = random.random() < 0.1
    fire_detected = random.random() < 0.05
    
    alert_level = "normal"
    if fire_detected:
        alert_level = "critical"
    elif smoke_detected:
        alert_level = "warning"
    
    data = {
        "fire_detected": fire_detected,
        "smoke_detected": smoke_detected,
        "smoke_level_ppm": round(random.uniform(0, 50), 2) if smoke_detected else 0,
        "temperature": round(random.uniform(20, 35), 2),
        "alert_level": alert_level
    }
    
    try:
        response = requests.post(
            f"{API_URL}/sensors/fire-smoke/uuid/{uuid}",
            json=data,
            timeout=5
        )
        if response.status_code == 201:
            status = "🔥 ГАЛ!" if fire_detected else ("💨 УТАА!" if smoke_detected else "✅ Хэвийн")
            print(f"  {status} Гал/Утаа: {alert_level}")
            return True
        else:
            print(f"  ❌ Гал/Утаа алдаа: {response.status_code} - {response.text}")
            return False
    except Exception as e:
        print(f"  ❌ Гал/Утаа холболтын алдаа: {e}")
        return False

def main():
    """Үндсэн функц"""
    print("=" * 80)
    print("🚀 Edge Data Monitoring - Multi-Source Power Meter Test")
    print("=" * 80)
    print()
    print("📊 3 төрлийн Power Meter:")
    print("   ☀️  Solar Input  - Нарнаас инвертер рүү орох")
    print("   ⚡ Grid Input   - Станцаас инвертер рүү орох")
    print("   🏠 Output       - Инвертерээс байршил руу гарах")
    print()
    
    # UUID авах
    global LOCATION_UUID
    if not LOCATION_UUID:
        print("📡 Байршлын UUID автоматаар авч байна...")
        LOCATION_UUID = get_location_uuid_from_db()
        
        if not LOCATION_UUID:
            print()
            print("⚠️  Байршил үүсгэх хэрэгтэй:")
            print("   1. Frontend ажиллуулах: cd frontend && npm run dev")
            print("   2. http://localhost:3000 нээх")
            print("   3. Dashboard → Байршил → Шинэ байршил")
            print("   4. Энэ script дахин ажиллуулах")
            sys.exit(1)
    
    print()
    print(f"📍 Байршлын UUID: {LOCATION_UUID}")
    print()
    print("⏳ 10 секунд тутамд бүх sensor-ийн мэдээлэл илгээнэ...")
    print("   Ctrl+C дарж зогсоох")
    print("=" * 80)
    
    # Backend ажиллаж байгаа эсэхийг шалгах
    try:
        response = requests.get(f"{API_URL}/health", timeout=2)
        if response.status_code != 200:
            print()
            print("⚠️  Backend ажиллахгүй байна!")
            print("   Backend ажиллуулах: cd backend && python main.py")
            sys.exit(1)
    except Exception as e:
        print()
        print(f"❌ Backend холбогдохгүй байна: {e}")
        print("   Backend ажиллуулах: cd backend && python main.py")
        sys.exit(1)
    
    # Мэдээлэл илгээх давталт
    cycle = 0
    while True:
        cycle += 1
        print(f"\n⏰ Цикл #{cycle} - {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        print("-" * 80)
        
        # Бүх sensor-ийн мэдээлэл илгээх
        send_air_quality(LOCATION_UUID)
        time.sleep(0.5)
        
        send_power_meter(LOCATION_UUID)  # 3 төрлийн power meter илгээнэ
        time.sleep(0.5)
        
        send_water_tank(LOCATION_UUID)
        time.sleep(0.5)
        
        send_motion_door(LOCATION_UUID)
        time.sleep(0.5)
        
        send_fire_smoke(LOCATION_UUID)
        
        print("-" * 80)
        print("⏳ 10 секунд хүлээж байна... (Ctrl+C дарж зогсоох)")
        time.sleep(10)

if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\n\n👋 Програм зогслоо")
        sys.exit(0)
