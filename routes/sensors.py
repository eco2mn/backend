from fastapi import APIRouter, Depends, HTTPException, status
from typing import List
from models.schemas import (
    SensorCreate, SensorResponse,
    AirQualityDataCreate, AirQualityDataResponse,
    WaterTankDataCreate, WaterTankDataResponse,
    MotionDoorDataCreate, MotionDoorDataResponse,
    FireSmokeDataCreate, FireSmokeDataResponse,
    PowerMeterDataCreate, PowerMeterDataResponse
)
from utils.auth import get_current_user
from config.database import execute_query, get_db

router = APIRouter(prefix="/sensors", tags=["Sensors"])

# Helper function: Update sensor last_data_received timestamp
def update_sensor_last_data(sensor_id: int):
    """Sensor-ийн сүүлийн дата ирсэн цагийг шинэчлэх"""
    try:
        execute_query(
            "UPDATE sensors SET last_data_received = NOW() WHERE id = %s",
            (sensor_id,)
        )
    except Exception as e:
        # Log error but don't fail the request
        print(f"Warning: Could not update last_data_received for sensor {sensor_id}: {e}")

# Sensor CRUD
@router.post("/", response_model=SensorResponse, status_code=status.HTTP_201_CREATED)
async def create_sensor(sensor: SensorCreate, current_user: dict = Depends(get_current_user)):
    """Шинэ sensor үүсгэх"""
    query = """
        INSERT INTO sensors (location_id, sensor_type_id, sensor_name, sensor_id_code, status)
        VALUES (%s, %s, %s, %s, %s)
    """
    sensor_id = execute_query(
        query,
        (sensor.location_id, sensor.sensor_type_id, sensor.sensor_name, 
         sensor.sensor_id_code, sensor.status)
    )
    
    new_sensor = execute_query(
        "SELECT * FROM sensors WHERE id = %s",
        (sensor_id,),
        fetch_one=True
    )
    return new_sensor

@router.get("/", response_model=List[SensorResponse])
async def get_sensors(location_id: int = None, current_user: dict = Depends(get_current_user)):
    """Бүх sensor-уудыг авах"""
    if location_id:
        query = "SELECT * FROM sensors WHERE location_id = %s ORDER BY created_at DESC"
        sensors = execute_query(query, (location_id,), fetch_all=True)
    else:
        query = "SELECT * FROM sensors ORDER BY created_at DESC"
        sensors = execute_query(query, fetch_all=True)
    return sensors

@router.get("/{sensor_id}", response_model=SensorResponse)
async def get_sensor(sensor_id: int, current_user: dict = Depends(get_current_user)):
    """Тодорхой sensor-ийн мэдээлэл авах"""
    sensor = execute_query(
        "SELECT * FROM sensors WHERE id = %s",
        (sensor_id,),
        fetch_one=True
    )
    if not sensor:
        raise HTTPException(status_code=404, detail="Sensor олдсонгүй")
    return sensor

# Air Quality Data
@router.post("/air-quality", response_model=AirQualityDataResponse, status_code=status.HTTP_201_CREATED)
async def create_air_quality_data(data: AirQualityDataCreate):
    """Агаарын чанарын мэдээлэл оруулах (sensor-оос ирнэ)"""
    query = """
        INSERT INTO air_quality_data (sensor_id, temperature, humidity, co2_ppm, pm25, pm10, voc)
        VALUES (%s, %s, %s, %s, %s, %s, %s)
    """
    data_id = execute_query(
        query,
        (data.sensor_id, data.temperature, data.humidity, data.co2_ppm,
         data.pm25, data.pm10, data.voc)
    )
    
    # Update sensor last_data_received
    update_sensor_last_data(data.sensor_id)
    
    new_data = execute_query(
        "SELECT * FROM air_quality_data WHERE id = %s",
        (data_id,),
        fetch_one=True
    )
    return new_data

@router.post("/air-quality/uuid/{location_uuid}", response_model=AirQualityDataResponse, status_code=status.HTTP_201_CREATED)
async def create_air_quality_data_by_uuid(location_uuid: str, data: dict):
    """Байршлын UUID ашиглан агаарын чанарын мэдээлэл оруулах"""
    # UUID болон sensor төрлөөр sensor олох (sensor_type_id = 2 нь air_quality)
    sensor = execute_query(
        "SELECT id FROM sensors WHERE sensor_id_code = %s AND sensor_type_id = 2",
        (location_uuid,),
        fetch_one=True
    )
    
    if not sensor:
        raise HTTPException(status_code=404, detail="Агаарын чанарын sensor олдсонгүй")
    
    query = """
        INSERT INTO air_quality_data (sensor_id, temperature, humidity, co2_ppm, pm25, pm10, voc)
        VALUES (%s, %s, %s, %s, %s, %s, %s)
    """
    data_id = execute_query(
        query,
        (sensor['id'], data.get('temperature'), data.get('humidity'), data.get('co2_ppm'),
         data.get('pm25'), data.get('pm10'), data.get('voc'))
    )
    
    # Update sensor last_data_received
    update_sensor_last_data(sensor['id'])
    
    new_data = execute_query(
        "SELECT * FROM air_quality_data WHERE id = %s",
        (data_id,),
        fetch_one=True
    )
    return new_data

@router.get("/air-quality/{sensor_id}", response_model=List[AirQualityDataResponse])
async def get_air_quality_data(
    sensor_id: int,
    limit: int = 100,
    current_user: dict = Depends(get_current_user)
):
    """Агаарын чанарын мэдээлэл авах"""
    query = """
        SELECT * FROM air_quality_data 
        WHERE sensor_id = %s 
        ORDER BY timestamp DESC 
        LIMIT %s
    """
    data = execute_query(query, (sensor_id, limit), fetch_all=True)
    return data

# Water Tank Data
@router.post("/water-tank", response_model=WaterTankDataResponse, status_code=status.HTTP_201_CREATED)
async def create_water_tank_data(data: WaterTankDataCreate):
    """Усны савны мэдээлэл оруулах"""
    query = """
        INSERT INTO water_tank_data (sensor_id, water_level_percent, water_level_liters, tank_capacity_liters)
        VALUES (%s, %s, %s, %s)
    """
    data_id = execute_query(
        query,
        (data.sensor_id, data.water_level_percent, data.water_level_liters, data.tank_capacity_liters)
    )
    
    # Update sensor last_data_received
    update_sensor_last_data(data.sensor_id)
    
    new_data = execute_query(
        "SELECT * FROM water_tank_data WHERE id = %s",
        (data_id,),
        fetch_one=True
    )
    return new_data

@router.get("/water-tank/{sensor_id}", response_model=List[WaterTankDataResponse])
async def get_water_tank_data(
    sensor_id: int,
    limit: int = 100,
    current_user: dict = Depends(get_current_user)
):
    """Усны савны мэдээлэл авах"""
    query = """
        SELECT * FROM water_tank_data 
        WHERE sensor_id = %s 
        ORDER BY timestamp DESC 
        LIMIT %s
    """
    data = execute_query(query, (sensor_id, limit), fetch_all=True)
    return data

# Motion/Door Data
@router.post("/motion-door", response_model=MotionDoorDataResponse, status_code=status.HTTP_201_CREATED)
async def create_motion_door_data(data: MotionDoorDataCreate):
    """Хаалга/хөдөлгөөний мэдээлэл оруулах"""
    query = """
        INSERT INTO motion_door_data (sensor_id, event_type, status)
        VALUES (%s, %s, %s)
    """
    data_id = execute_query(
        query,
        (data.sensor_id, data.event_type, data.status)
    )
    
    # Update sensor last_data_received
    update_sensor_last_data(data.sensor_id)
    
    new_data = execute_query(
        "SELECT * FROM motion_door_data WHERE id = %s",
        (data_id,),
        fetch_one=True
    )
    return new_data

@router.get("/motion-door/{sensor_id}", response_model=List[MotionDoorDataResponse])
async def get_motion_door_data(
    sensor_id: int,
    limit: int = 100,
    current_user: dict = Depends(get_current_user)
):
    """Хаалга/хөдөлгөөний мэдээлэл авах"""
    query = """
        SELECT * FROM motion_door_data 
        WHERE sensor_id = %s 
        ORDER BY timestamp DESC 
        LIMIT %s
    """
    data = execute_query(query, (sensor_id, limit), fetch_all=True)
    return data

# Fire/Smoke Data
@router.post("/fire-smoke", response_model=FireSmokeDataResponse, status_code=status.HTTP_201_CREATED)
async def create_fire_smoke_data(data: FireSmokeDataCreate):
    """Гал/утааны мэдээлэл оруулах"""
    query = """
        INSERT INTO fire_smoke_data (sensor_id, fire_detected, smoke_detected, smoke_level_ppm, temperature, alert_level)
        VALUES (%s, %s, %s, %s, %s, %s)
    """
    data_id = execute_query(
        query,
        (data.sensor_id, data.fire_detected, data.smoke_detected, 
         data.smoke_level_ppm, data.temperature, data.alert_level)
    )
    
    # Update sensor last_data_received
    update_sensor_last_data(data.sensor_id)
    
    new_data = execute_query(
        "SELECT * FROM fire_smoke_data WHERE id = %s",
        (data_id,),
        fetch_one=True
    )
    return new_data

@router.get("/fire-smoke/{sensor_id}", response_model=List[FireSmokeDataResponse])
async def get_fire_smoke_data(
    sensor_id: int,
    limit: int = 100,
    current_user: dict = Depends(get_current_user)
):
    """Гал/утааны мэдээлэл авах"""
    query = """
        SELECT * FROM fire_smoke_data 
        WHERE sensor_id = %s 
        ORDER BY timestamp DESC 
        LIMIT %s
    """
    data = execute_query(query, (sensor_id, limit), fetch_all=True)
    return data

# Power Meter Data
@router.post("/power-meter", response_model=PowerMeterDataResponse, status_code=status.HTTP_201_CREATED)
async def create_power_meter_data(data: PowerMeterDataCreate):
    """Power meter мэдээлэл оруулах"""
    query = """
        INSERT INTO power_meter_data (sensor_id, meter_type, voltage, current, power_kw, energy_kwh, power_factor, frequency)
        VALUES (%s, %s, %s, %s, %s, %s, %s, %s)
    """
    data_id = execute_query(
        query,
        (data.sensor_id, data.meter_type, data.voltage, data.current, data.power_kw,
         data.energy_kwh, data.power_factor, data.frequency)
    )
    
    # Update sensor last_data_received
    update_sensor_last_data(data.sensor_id)
    
    new_data = execute_query(
        "SELECT * FROM power_meter_data WHERE id = %s",
        (data_id,),
        fetch_one=True
    )
    return new_data

@router.get("/power-meter/{sensor_id}", response_model=List[PowerMeterDataResponse])
async def get_power_meter_data(
    sensor_id: int,
    limit: int = 100,
    current_user: dict = Depends(get_current_user)
):
    """Power meter мэдээлэл авах"""
    query = """
        SELECT * FROM power_meter_data 
        WHERE sensor_id = %s 
        ORDER BY timestamp DESC 
        LIMIT %s
    """
    data = execute_query(query, (sensor_id, limit), fetch_all=True)
    return data


# UUID endpoints for other sensor types
@router.post("/power-meter/uuid/{location_uuid}", response_model=PowerMeterDataResponse, status_code=status.HTTP_201_CREATED)
async def create_power_meter_data_by_uuid(location_uuid: str, data: dict):
    """Байршлын UUID ашиглан power meter мэдээлэл оруулах"""
    sensor = execute_query(
        "SELECT id FROM sensors WHERE sensor_id_code = %s AND sensor_type_id = 1",
        (location_uuid,),
        fetch_one=True
    )
    
    if not sensor:
        raise HTTPException(status_code=404, detail="Power meter sensor олдсонгүй")
    
    # meter_type default = 'output' if not provided
    meter_type = data.get('meter_type', 'output')
    
    query = """
        INSERT INTO power_meter_data (sensor_id, meter_type, voltage, current, power_kw, energy_kwh, power_factor, frequency)
        VALUES (%s, %s, %s, %s, %s, %s, %s, %s)
    """
    data_id = execute_query(
        query,
        (sensor['id'], meter_type, data.get('voltage'), data.get('current'), data.get('power_kw'),
         data.get('energy_kwh'), data.get('power_factor'), data.get('frequency'))
    )
    
    # Update sensor last_data_received
    update_sensor_last_data(sensor['id'])
    
    new_data = execute_query(
        "SELECT * FROM power_meter_data WHERE id = %s",
        (data_id,),
        fetch_one=True
    )
    return new_data

@router.post("/water-tank/uuid/{location_uuid}", response_model=WaterTankDataResponse, status_code=status.HTTP_201_CREATED)
async def create_water_tank_data_by_uuid(location_uuid: str, data: dict):
    """Байршлын UUID ашиглан усны савны мэдээлэл оруулах"""
    sensor = execute_query(
        "SELECT id FROM sensors WHERE sensor_id_code = %s AND sensor_type_id = 3",
        (location_uuid,),
        fetch_one=True
    )
    
    if not sensor:
        raise HTTPException(status_code=404, detail="Усны савны sensor олдсонгүй")
    
    query = """
        INSERT INTO water_tank_data (sensor_id, water_level_percent, water_level_liters, tank_capacity_liters)
        VALUES (%s, %s, %s, %s)
    """
    data_id = execute_query(
        query,
        (sensor['id'], data.get('water_level_percent'), data.get('water_level_liters'), 
         data.get('tank_capacity_liters'))
    )
    
    # Update sensor last_data_received
    update_sensor_last_data(sensor['id'])
    
    new_data = execute_query(
        "SELECT * FROM water_tank_data WHERE id = %s",
        (data_id,),
        fetch_one=True
    )
    return new_data

@router.post("/motion-door/uuid/{location_uuid}", response_model=MotionDoorDataResponse, status_code=status.HTTP_201_CREATED)
async def create_motion_door_data_by_uuid(location_uuid: str, data: dict):
    """Байршлын UUID ашиглан хаалга/хөдөлгөөний мэдээлэл оруулах"""
    # sensor_type_id = 4 (door) эсвэл 5 (motion)
    sensor_type = 4 if 'door' in data.get('event_type', '') else 5
    
    sensor = execute_query(
        "SELECT id FROM sensors WHERE sensor_id_code = %s AND sensor_type_id = %s",
        (location_uuid, sensor_type),
        fetch_one=True
    )
    
    if not sensor:
        raise HTTPException(status_code=404, detail="Хаалга/хөдөлгөөний sensor олдсонгүй")
    
    query = """
        INSERT INTO motion_door_data (sensor_id, event_type, status)
        VALUES (%s, %s, %s)
    """
    data_id = execute_query(
        query,
        (sensor['id'], data.get('event_type'), data.get('status'))
    )
    
    # Update sensor last_data_received
    update_sensor_last_data(sensor['id'])
    
    new_data = execute_query(
        "SELECT * FROM motion_door_data WHERE id = %s",
        (data_id,),
        fetch_one=True
    )
    return new_data

@router.post("/fire-smoke/uuid/{location_uuid}", response_model=FireSmokeDataResponse, status_code=status.HTTP_201_CREATED)
async def create_fire_smoke_data_by_uuid(location_uuid: str, data: dict):
    """Байршлын UUID ашиглан гал/утааны мэдээлэл оруулах"""
    # sensor_type_id = 6 (fire) эсвэл 7 (smoke)
    sensor_type = 6 if data.get('fire_detected') else 7
    
    sensor = execute_query(
        "SELECT id FROM sensors WHERE sensor_id_code = %s AND sensor_type_id IN (6, 7)",
        (location_uuid,),
        fetch_one=True
    )
    
    if not sensor:
        raise HTTPException(status_code=404, detail="Гал/утааны sensor олдсонгүй")
    
    query = """
        INSERT INTO fire_smoke_data (sensor_id, fire_detected, smoke_detected, smoke_level_ppm, temperature, alert_level)
        VALUES (%s, %s, %s, %s, %s, %s)
    """
    data_id = execute_query(
        query,
        (sensor['id'], data.get('fire_detected'), data.get('smoke_detected'),
         data.get('smoke_level_ppm'), data.get('temperature'), data.get('alert_level'))
    )
    
    # Update sensor last_data_received
    update_sensor_last_data(sensor['id'])
    
    new_data = execute_query(
        "SELECT * FROM fire_smoke_data WHERE id = %s",
        (data_id,),
        fetch_one=True
    )
    return new_data
