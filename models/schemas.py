from pydantic import BaseModel, EmailStr
from typing import Optional
from datetime import datetime
from enum import Enum

# Enum төрлүүд
class StatusEnum(str, Enum):
    active = "active"
    inactive = "inactive"
    maintenance = "maintenance"
    error = "error"
    online = "online"
    offline = "offline"

class AlertLevelEnum(str, Enum):
    normal = "normal"
    warning = "warning"
    critical = "critical"

class EventTypeEnum(str, Enum):
    door_open = "door_open"
    door_close = "door_close"
    motion_detected = "motion_detected"
    motion_stopped = "motion_stopped"

# User schemas
class UserBase(BaseModel):
    username: str
    email: EmailStr
    full_name: Optional[str] = None

class UserCreate(UserBase):
    password: str

class UserLogin(BaseModel):
    username: str
    password: str

class UserResponse(UserBase):
    id: int
    is_active: bool
    is_admin: bool
    created_at: datetime

class Token(BaseModel):
    access_token: str
    token_type: str

class TokenData(BaseModel):
    username: Optional[str] = None

# Location schemas
class LocationBase(BaseModel):
    name: str
    address: Optional[str] = None
    latitude: Optional[float] = None
    longitude: Optional[float] = None
    description: Optional[str] = None

class LocationCreate(LocationBase):
    pass

class LocationResponse(LocationBase):
    id: int
    uuid: str
    created_at: datetime

# Solar System schemas
class SolarSystemBase(BaseModel):
    location_id: int
    system_name: str
    capacity_kw: Optional[float] = None
    installation_date: Optional[str] = None
    status: Optional[str] = "active"

class SolarSystemCreate(SolarSystemBase):
    pass

class SolarSystemResponse(SolarSystemBase):
    id: int
    created_at: datetime

# Inverter schemas
class InverterBase(BaseModel):
    solar_system_id: int
    inverter_name: str
    model: Optional[str] = None
    capacity_kw: Optional[float] = None
    serial_number: Optional[str] = None
    status: Optional[str] = "online"

class InverterCreate(InverterBase):
    pass

class InverterResponse(InverterBase):
    id: int
    created_at: datetime

# Power Data schemas
class PowerDataCreate(BaseModel):
    location_id: int
    solar_system_id: Optional[int] = None
    inverter_id: Optional[int] = None
    solar_production_kw: Optional[float] = 0
    grid_consumption_kw: Optional[float] = 0
    total_consumption_kw: Optional[float] = 0
    battery_level_percent: Optional[float] = None

class PowerDataResponse(PowerDataCreate):
    id: int
    timestamp: datetime

# Sensor schemas
class SensorBase(BaseModel):
    location_id: int
    sensor_type_id: int
    sensor_name: str
    sensor_id_code: Optional[str] = None
    status: Optional[str] = "active"

class SensorCreate(SensorBase):
    pass

class SensorResponse(SensorBase):
    id: int
    created_at: datetime
    last_data_received: Optional[datetime] = None

# Air Quality Data schemas
class AirQualityDataCreate(BaseModel):
    sensor_id: int
    temperature: Optional[float] = None
    humidity: Optional[float] = None
    co2_ppm: Optional[float] = None
    pm25: Optional[float] = None
    pm10: Optional[float] = None
    voc: Optional[float] = None

class AirQualityDataResponse(AirQualityDataCreate):
    id: int
    timestamp: datetime

# Water Tank Data schemas
class WaterTankDataCreate(BaseModel):
    sensor_id: int
    water_level_percent: Optional[float] = None
    water_level_liters: Optional[float] = None
    tank_capacity_liters: Optional[float] = None

class WaterTankDataResponse(WaterTankDataCreate):
    id: int
    timestamp: datetime

# Motion/Door Data schemas
class MotionDoorDataCreate(BaseModel):
    sensor_id: int
    event_type: str
    status: Optional[bool] = None

class MotionDoorDataResponse(MotionDoorDataCreate):
    id: int
    timestamp: datetime

# Fire/Smoke Data schemas
class FireSmokeDataCreate(BaseModel):
    sensor_id: int
    fire_detected: Optional[bool] = False
    smoke_detected: Optional[bool] = False
    smoke_level_ppm: Optional[float] = None
    temperature: Optional[float] = None
    alert_level: Optional[str] = "normal"

class FireSmokeDataResponse(FireSmokeDataCreate):
    id: int
    timestamp: datetime

# Power Meter Data schemas
class PowerMeterDataCreate(BaseModel):
    sensor_id: int
    meter_type: str = "output"  # 'solar_input', 'grid_input', 'output'
    voltage: Optional[float] = None
    current: Optional[float] = None
    power_kw: Optional[float] = None
    energy_kwh: Optional[float] = None
    power_factor: Optional[float] = None
    frequency: Optional[float] = None

class PowerMeterDataResponse(PowerMeterDataCreate):
    id: int
    timestamp: datetime
