#!/usr/bin/env python3
"""
Sensor-уудын last_data_received статусыг шалгах
"""

import mysql.connector
from config.settings import settings
from datetime import datetime

def check_sensors():
    """Sensor-уудын статусыг шалгах"""
    try:
        conn = mysql.connector.connect(
            host=settings.DB_HOST,
            port=settings.DB_PORT,
            user=settings.DB_USER,
            password=settings.DB_PASSWORD,
            database=settings.DB_NAME
        )
        cursor = conn.cursor(dictionary=True)
        
        print("=" * 80)
        print("🔍 Sensor-уудын last_data_received статус")
        print("=" * 80)
        
        query = """
            SELECT 
                id,
                sensor_name,
                sensor_type_id,
                status,
                last_data_received,
                TIMESTAMPDIFF(MINUTE, last_data_received, NOW()) as minutes_ago
            FROM sensors
            ORDER BY id
        """
        
        cursor.execute(query)
        sensors = cursor.fetchall()
        
        if not sensors:
            print("\n❌ Sensor олдсонгүй")
            return
        
        print(f"\n📊 Нийт {len(sensors)} sensor олдлоо:\n")
        
        for sensor in sensors:
            sensor_id = sensor['id']
            name = sensor['sensor_name']
            type_id = sensor['sensor_type_id']
            last_data = sensor['last_data_received']
            minutes_ago = sensor['minutes_ago']
            
            # Sensor төрлийн нэр
            type_names = {
                1: 'Power Meter',
                2: 'Агаарын чанар',
                3: 'Усны сав',
                4: 'Хаалга',
                5: 'Хөдөлгөөн',
                6: 'Гал',
                7: 'Утаа'
            }
            type_name = type_names.get(type_id, 'Unknown')
            
            # Статус тодорхойлох
            if last_data is None:
                status_icon = "⚪"
                status_text = "Мэдээлэл байхгүй"
                status_color = "GRAY"
            elif minutes_ago <= 5:
                status_icon = "🟢"
                status_text = "Идэвхтэй"
                status_color = "GREEN"
            else:
                status_icon = "🔴"
                status_text = "Холболт салсан"
                status_color = "RED"
            
            print(f"{status_icon} ID:{sensor_id:2d} | {type_name:15s} | {name:30s}")
            
            if last_data:
                print(f"   └─ Сүүлийн дата: {last_data} ({minutes_ago} минутын өмнө)")
                print(f"   └─ Статус: {status_text}")
            else:
                print(f"   └─ Сүүлийн дата: Хэзээ ч ирээгүй")
                print(f"   └─ Статус: {status_text}")
            print()
        
        # Статистик
        online_count = sum(1 for s in sensors if s['last_data_received'] and s['minutes_ago'] <= 5)
        offline_count = sum(1 for s in sensors if s['last_data_received'] and s['minutes_ago'] > 5)
        no_data_count = sum(1 for s in sensors if s['last_data_received'] is None)
        
        print("=" * 80)
        print("📈 Статистик:")
        print(f"   🟢 Идэвхтэй: {online_count}")
        print(f"   🔴 Холболт салсан: {offline_count}")
        print(f"   ⚪ Мэдээлэл байхгүй: {no_data_count}")
        print("=" * 80)
        
        cursor.close()
        conn.close()
        
    except mysql.connector.Error as e:
        print(f"\n❌ Database алдаа: {e}")
    except Exception as e:
        print(f"\n❌ Алдаа: {e}")

if __name__ == "__main__":
    check_sensors()

