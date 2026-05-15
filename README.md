# Edge Data Monitoring System - Backend

FastAPI дээр суурилсан нарны цахилгаан болон сенсорын мониторинг системийн backend.

## Технологи

- **FastAPI**: Modern Python web framework
- **MySQL**: Database
- **PyMySQL**: MySQL connector
- **JWT**: Authentication
- **Pydantic**: Data validation

## Суулгах

1. Virtual environment үүсгэх:
```bash
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate
```

2. Dependencies суулгах:
```bash
pip install -r requirements.txt
```

3. Environment variables тохируулах:
```bash
cp .env.example .env
# .env файлыг засах
```

4. Database migration ажиллуулах:
```bash
# MySQL-д нэвтэрч SQL файлуудыг ажиллуулах
mysql -h localhost -P 3307 -u root -p eco2 < dbmigrate/001_create_tables.sql
mysql -h localhost -P 3307 -u root -p eco2 < dbmigrate/002_insert_initial_data.sql
```

## Ажиллуулах

```bash
python main.py
```

API: http://localhost:8000
Docs: http://localhost:8000/docs

## Анхдагч нэвтрэх мэдээлэл

- Username: `admin`
- Password: `admin123`

## API Endpoints

### Authentication
- `POST /auth/login` - Нэвтрэх
- `POST /auth/register` - Бүртгүүлэх

### Power Management
- `GET /power/locations` - Байршлууд
- `POST /power/locations` - Байршил үүсгэх
- `GET /power/solar-systems` - Нарны системүүд
- `POST /power/solar-systems` - Нарны систем үүсгэх
- `GET /power/inverters` - Инвертерүүд
- `POST /power/inverters` - Инвертер үүсгэх
- `POST /power/data` - Цахилгааны мэдээлэл оруулах
- `GET /power/data/{location_id}` - Цахилгааны мэдээлэл авах

### Sensors
- `GET /sensors/` - Бүх сенсорууд
- `POST /sensors/` - Сенсор үүсгэх
- `POST /sensors/air-quality` - Агаарын чанарын мэдээлэл
- `GET /sensors/air-quality/{sensor_id}` - Агаарын чанарын мэдээлэл авах
- `POST /sensors/water-tank` - Усны савны мэдээлэл
- `POST /sensors/motion-door` - Хаалга/хөдөлгөөний мэдээлэл
- `POST /sensors/fire-smoke` - Гал/утааны мэдээлэл
- `POST /sensors/power-meter` - Power meter мэдээлэл

## Бүтэц

```
backend/
├── config/          # Тохиргоо файлууд
├── models/          # Pydantic schemas
├── routes/          # API endpoints
├── utils/           # Helper functions
├── dbmigrate/       # SQL migration файлууд
├── main.py          # Application entry point
└── requirements.txt # Dependencies
```
