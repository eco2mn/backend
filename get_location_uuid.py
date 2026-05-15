#!/usr/bin/env python3
"""
Байршлын UUID авах script
"""

import pymysql
from config.settings import settings

def get_locations():
    """Бүх байршлын UUID-г харуулах"""
    try:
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
            cursor.execute("SELECT id, uuid, name, address FROM locations ORDER BY created_at DESC")
            locations = cursor.fetchall()
            
            if not locations:
                print("⚠️  Байршил олдсонгүй!")
                print("   Frontend дээр байршил үүсгэнэ үү:")
                print("   http://localhost:3000/admin/locations")
                return None
            
            print("=" * 80)
            print("📍 Байршлууд:")
            print("=" * 80)
            
            for loc in locations:
                print(f"\n🏢 {loc['name']}")
                print(f"   Хаяг: {loc['address']}")
                print(f"   UUID: {loc['uuid']}")
                print(f"   ID: {loc['id']}")
                
                # Sensor-уудыг шалгах
                cursor.execute("""
                    SELECT s.sensor_name, st.description, st.type_name
                    FROM sensors s
                    JOIN sensor_types st ON s.sensor_type_id = st.id
                    WHERE s.location_id = %s
                    ORDER BY st.id
                """, (loc['id'],))
                sensors = cursor.fetchall()
                
                if sensors:
                    print(f"\n   📡 Sensor-ууд ({len(sensors)}):")
                    for sensor in sensors:
                        print(f"      - {sensor['description']} ({sensor['type_name']})")
                else:
                    print(f"\n   ⚠️  Sensor байхгүй байна")
            
            print("\n" + "=" * 80)
            print(f"Нийт: {len(locations)} байршил")
            print("=" * 80)
            
            return locations
        
        connection.close()
        
    except Exception as e:
        print(f"❌ Алдаа: {e}")
        return None

if __name__ == "__main__":
    get_locations()
