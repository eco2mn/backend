#!/usr/bin/env python3
"""Админ нууц үг шинэчлэх script"""

import pymysql
from config.settings import settings
from utils.auth import get_password_hash

def reset_admin_password():
    """Админ нууц үгийг шинэчлэх"""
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
        
        # Шинэ нууц үг hash хийх
        new_password = "admin123"
        hashed_password = get_password_hash(new_password)
        
        print(f"\n🔐 Нууц үг hash хийж байна...")
        print(f"   Plain password: {new_password}")
        print(f"   Hashed: {hashed_password[:50]}...")
        
        with connection.cursor() as cursor:
            # Admin хэрэглэгчийн нууц үг шинэчлэх
            cursor.execute("""
                UPDATE users 
                SET hashed_password = %s 
                WHERE username = 'admin'
            """, (hashed_password,))
            
            connection.commit()
            
            if cursor.rowcount > 0:
                print(f"\n✅ Админ нууц үг амжилттай шинэчлэгдлээ!")
                print(f"   Username: admin")
                print(f"   Password: {new_password}")
            else:
                print("\n⚠️  Admin хэрэглэгч олдсонгүй")
        
        connection.close()
        return True
        
    except Exception as e:
        print(f"❌ Алдаа: {e}")
        import traceback
        traceback.print_exc()
        return False

if __name__ == "__main__":
    reset_admin_password()
