from sqlalchemy import Column, Integer, String, Float, DateTime, Boolean, JSON, ForeignKey
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import relationship
from datetime import datetime

Base = declarative_base()

class User(Base):
    __tablename__ = "users"
    
    id = Column(Integer, primary_key=True, index=True)
    username = Column(String, unique=True, index=True, nullable=False)
    anker_email = Column(String, nullable=False)
    anker_password_encrypted = Column(String, nullable=False)
    anker_country = Column(String, nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow)
    last_sync = Column(DateTime)
    
    # Relationships
    devices = relationship("Device", back_populates="user")
    energy_data = relationship("EnergyData", back_populates="user")

class Device(Base):
    __tablename__ = "devices"
    
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"))
    device_id = Column(String, unique=True, index=True)
    device_name = Column(String)
    device_type = Column(String)  # F3800, Smart Home Panel, etc.
    device_model = Column(String)
    serial_number = Column(String)
    site_id = Column(String)
    site_name = Column(String)
    device_info = Column(JSON)  # Store full device details
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Relationships
    user = relationship("User", back_populates="devices")
    energy_data = relationship("EnergyData", back_populates="device")

class EnergyData(Base):
    __tablename__ = "energy_data"
    
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"))
    device_id = Column(Integer, ForeignKey("devices.id"))
    timestamp = Column(DateTime, index=True)
    
    # Power metrics (in watts)
    grid_power = Column(Float)  # Positive = drawing from grid, Negative = feeding to grid
    battery_power = Column(Float)  # Positive = discharging, Negative = charging
    solar_power = Column(Float)  # Solar generation
    home_power = Column(Float)  # Home consumption
    
    # Energy metrics (in kWh)
    grid_energy_imported = Column(Float)  # Total energy imported from grid
    grid_energy_exported = Column(Float)  # Total energy exported to grid
    battery_energy_charged = Column(Float)  # Total energy charged to battery
    battery_energy_discharged = Column(Float)  # Total energy discharged from battery
    solar_energy_generated = Column(Float)  # Total solar energy generated
    home_energy_consumed = Column(Float)  # Total home energy consumed
    
    # Battery status
    battery_soc = Column(Float)  # State of charge percentage
    battery_capacity = Column(Float)  # Total capacity in kWh
    battery_temperature = Column(Float)
    
    # Additional metrics
    raw_data = Column(JSON)  # Store complete API response
    
    # Relationships
    user = relationship("User", back_populates="energy_data")
    device = relationship("Device", back_populates="energy_data")

class DailyStats(Base):
    __tablename__ = "daily_stats"
    
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"))
    device_id = Column(Integer, ForeignKey("devices.id"))
    date = Column(DateTime, index=True)
    
    # Daily totals (in kWh)
    total_grid_imported = Column(Float)
    total_grid_exported = Column(Float)
    total_battery_charged = Column(Float)
    total_battery_discharged = Column(Float)
    total_solar_generated = Column(Float)
    total_home_consumed = Column(Float)
    
    # Peak values
    peak_grid_power = Column(Float)
    peak_battery_power = Column(Float)
    peak_solar_power = Column(Float)
    peak_home_power = Column(Float)
    
    # Battery stats
    min_battery_soc = Column(Float)
    max_battery_soc = Column(Float)
    avg_battery_soc = Column(Float)
    
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
