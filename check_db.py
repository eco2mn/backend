#!/usr/bin/env python3
"""Database шалгах script"""

import pymysql
from config.settings import settings
from utils.auth import get_password_hash

def check_database():
    """Database болон хэрэглэгчдийг шалгах"""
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
        print("✅ Database холбогдлоо")
        
        with connection.cursor() as cursor:
            # Tables шалгах
            cursor.execute("SHOW TABLES")
            tables = cursor.fetchall()
            print(f"\n📊 Tables ({len(tables)}):")
            for table in tables:
                table_name = list(table.values())[0]
                cursor.execute(f"SELECT COUNT(*) as count FROM {table_name}")
                count = cursor.fetchone()['count']
                print(f"  - {table_name}: {count} rows")
            
            # Хэрэглэгчдийг шалгах
            cursor.execute("SELECT id, username, email, is_admin, is_active FROM users")
            users = cursor.fetchall()
            print(f"\n👥 Хэрэглэгчид ({len(users)}):")
            for user in users:
                print(f"  - {user['username']} ({user['email']}) - Admin: {user['is_admin']}, Active: {user['is_active']}")
            
            # Хэрэв хэрэглэгч байхгүй бол үүсгэх
            if len(users) == 0:
                print("\n⚠️  Хэрэглэгч байхгүй байна. Админ үүсгэж байна...")
                hashed_password = get_password_hash("admin123")
                cursor.execute("""
                    INSERT INTO users (username, email, hashed_password, full_name, is_active, is_admin)
                    VALUES (%s, %s, %s, %s, %s, %s)
                """, ("admin", "admin@eco2.mn", hashed_password, "System Administrator", True, True))
                connection.commit()
                print("✅ Админ хэрэглэгч үүсгэгдлээ")
                print("   Username: admin")
                print("   Password: admin123")
        
        connection.close()
        return True
        
    except Exception as e:
        print(f"❌ Алдаа: {e}")
        return False

if __name__ == "__main__":
    check_database()
