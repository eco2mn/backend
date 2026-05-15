#!/bin/bash

# ============================================
# ECO2 Monitoring System - Шинэ суулгалт
# ============================================

echo "🚀 Edge Data Monitoring - Шинэ суулгалт"
echo "=========================================="
echo ""

# Colors
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
RED='\033[0;31m'
NC='\033[0m'

# Database тохиргоо
DB_HOST="localhost"
DB_PORT="3307"
DB_USER="root"
DB_PASS="Test#123"
DB_NAME="eco2"

# MySQL холболт шалгах
echo "📊 MySQL холболт шалгаж байна..."
if mysql -h $DB_HOST -P $DB_PORT -u $DB_USER -p$DB_PASS -e "SELECT 1" > /dev/null 2>&1; then
    echo -e "${GREEN}✅ MySQL холбогдлоо${NC}"
else
    echo -e "${RED}❌ MySQL холбогдох алдаа. Тохиргоог шалгана уу.${NC}"
    exit 1
fi

# Хуучин database устгах эсэхийг асуух
echo ""
echo -e "${YELLOW}⚠️  Анхааруулга: Энэ нь хуучин '$DB_NAME' database-ийг устгаад шинээр үүсгэнэ!${NC}"
read -p "Үргэлжлүүлэх үү? (yes/no): " confirm

if [ "$confirm" != "yes" ]; then
    echo "Цуцлагдлаа."
    exit 0
fi

# Хуучин database устгах
echo ""
echo "🗑️  Хуучин database устгаж байна..."
mysql -h $DB_HOST -P $DB_PORT -u $DB_USER -p$DB_PASS -e "DROP DATABASE IF EXISTS $DB_NAME;" 2>/dev/null
echo -e "${GREEN}✅ Хуучин database устгагдлаа${NC}"

# Шинэ schema суулгах
echo ""
echo "📦 Шинэ database schema суулгаж байна..."
mysql -h $DB_HOST -P $DB_PORT -u $DB_USER -p$DB_PASS < dbmigrate/schema.sql 2>/dev/null

if [ $? -eq 0 ]; then
    echo -e "${GREEN}✅ Database schema амжилттай суулгагдлаа${NC}"
else
    echo -e "${RED}❌ Database schema суулгахад алдаа гарлаа${NC}"
    exit 1
fi

# Шалгах
echo ""
echo "🔍 Database шалгаж байна..."
TABLE_COUNT=$(mysql -h $DB_HOST -P $DB_PORT -u $DB_USER -p$DB_PASS $DB_NAME -e "SHOW TABLES;" 2>/dev/null | wc -l)
TABLE_COUNT=$((TABLE_COUNT - 1))

echo -e "${GREEN}✅ $TABLE_COUNT tables үүсгэгдлээ${NC}"

# Хэрэглэгч шалгах
USER_COUNT=$(mysql -h $DB_HOST -P $DB_PORT -u $DB_USER -p$DB_PASS $DB_NAME -e "SELECT COUNT(*) as count FROM users;" 2>/dev/null | tail -1)
echo -e "${GREEN}✅ $USER_COUNT хэрэглэгч бүртгэгдлээ${NC}"

# Sensor төрөл шалгах
SENSOR_TYPE_COUNT=$(mysql -h $DB_HOST -P $DB_PORT -u $DB_USER -p$DB_PASS $DB_NAME -e "SELECT COUNT(*) as count FROM sensor_types;" 2>/dev/null | tail -1)
echo -e "${GREEN}✅ $SENSOR_TYPE_COUNT sensor төрөл бүртгэгдлээ${NC}"

# Дүгнэлт
echo ""
echo "=========================================="
echo -e "${GREEN}🎉 Суулгалт амжилттай дууслаа!${NC}"
echo ""
echo "Анхдагч нэвтрэх мэдээлэл:"
echo "  Username: admin"
echo "  Password: admin123"
echo ""
echo "⚠️  Production орчинд нууц үгийг заавал солино уу!"
echo ""
echo "Backend ажиллуулах:"
echo "  cd backend"
echo "  python main.py"
echo ""
echo "Frontend ажиллуулах:"
echo "  cd frontend"
echo "  npm run dev"
echo "=========================================="
