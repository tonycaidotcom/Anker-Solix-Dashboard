import sys
import os
from pathlib import Path
from datetime import datetime, timedelta
from typing import Dict, List, Optional, Any
import asyncio
from cryptography.fernet import Fernet
import json

# Add Anker API to path
sys.path.append(str(Path(__file__).parent.parent.parent / "anker-solix-api"))

from api import api  # Import Anker Solix API
from aiohttp import ClientSession
from sqlalchemy.orm import Session
from app.models.models import User, Device, EnergyData, DailyStats
from app.database import get_db

class AnkerService:
    def __init__(self):
        self.fernet = Fernet(self._get_or_create_key())
        
    def _get_or_create_key(self) -> bytes:
        """Get or create encryption key for storing credentials"""
        key_file = Path("anker_key.key")
        if key_file.exists():
            return key_file.read_bytes()
        else:
            key = Fernet.generate_key()
            key_file.write_bytes(key)
            return key
    
    def encrypt_password(self, password: str) -> str:
        """Encrypt password for storage"""
        return self.fernet.encrypt(password.encode()).decode()
    
    def decrypt_password(self, encrypted_password: str) -> str:
        """Decrypt password for use"""
        return self.fernet.decrypt(encrypted_password.encode()).decode()
    
    async def authenticate_user(self, email: str, password: str, country: str) -> Dict[str, Any]:
        """Authenticate with Anker API and get user info"""
        print(f"AnkerService: Attempting to authenticate user {email} for country {country}")
        
        async with ClientSession() as session:
            anker_api = api.AnkerSolixApi(
                email=email,
                password=password,
                countryId=country,
                websession=session
            )
            
            try:
                # Authenticate
                print("AnkerService: Calling authenticate...")
                await anker_api.async_authenticate()
                print("AnkerService: Authentication successful")
                
                # Get user info and sites
                print("AnkerService: Updating sites...")
                await anker_api.update_sites()
                sites = anker_api.sites
                print(f"AnkerService: Found {len(sites)} sites")
                devices_info = []
                
                # Get device details for each site
                for site_id, site_info in sites.items():
                    print(f"AnkerService: Getting details for site {site_id}")
                    site_details = await anker_api.get_site_details(site_id)
                    print(f"AnkerService: Site details keys: {list(site_details.keys())}")
                    
                    # Also try getting scene info which might have more device data
                    try:
                        scene_info = await anker_api.get_scene_info(site_id)
                        print(f"AnkerService: Scene info keys: {list(scene_info.keys())}")
                        
                        # Check for pps_info in scene data
                        if "pps_info" in scene_info:
                            print(f"AnkerService: Found pps_info in scene: {scene_info['pps_info']}")
                    except Exception as e:
                        print(f"AnkerService: Could not get scene info: {e}")
                    
                    # Try to get user devices list
                    try:
                        user_devices = await anker_api.get_user_devices()
                        print(f"AnkerService: User devices: {user_devices}")
                    except Exception as e:
                        print(f"AnkerService: Could not get user devices: {e}")
                    
                    # Try to get charging devices (might include F3800)
                    try:
                        charging_devices = await anker_api.request("post", anker_api._API_ENDPOINTS["charging_devices"], json={"site_id": site_id})
                        print(f"AnkerService: Charging devices response: {charging_devices}")
                    except Exception as e:
                        print(f"AnkerService: Could not get charging devices: {e}")
                    
                    # Extract devices from all possible lists
                    device_lists = [
                        ("device_list", "device"),
                        ("pps_list", "pps"),  # F3800 units
                        ("powerpanel_list", "powerpanel"),  # Smart Home Panel
                        ("solarbank_list", "solarbank"),
                        ("smartplug_list", "smartplug"),
                        ("inverter_list", "inverter"),
                        ("smartmeter_list", "smartmeter")
                    ]
                    
                    # Check both site_details and scene_info
                    for source_name, source_data in [("site_details", site_details), ("scene_info", scene_info if 'scene_info' in locals() else {})]:
                        print(f"AnkerService: Checking {source_name} for devices...")
                        
                        for list_name, default_type in device_lists:
                            if list_name in source_data and source_data[list_name]:
                                print(f"AnkerService: Found {len(source_data[list_name])} devices in {source_name}.{list_name}")
                                for idx, device in enumerate(source_data[list_name]):
                                    print(f"AnkerService: {list_name}[{idx}] raw data: {device}")
                                    
                                    # Try different field names for device attributes
                                    device_type = device.get("type", "") or device.get("device_type", "") or default_type
                                    device_name = device.get("device_name", "") or device.get("name", "") or device.get("alias", "") or f"Unknown {default_type}"
                                    device_model = device.get("product_code", "") or device.get("model", "") or device.get("product_model", "")
                                    device_sn = device.get("device_sn", "") or device.get("sn", "") or device.get("serial_num", "") or device.get("id", "")
                                    
                                    # Skip if no serial number
                                    if not device_sn:
                                        print(f"AnkerService: Skipping device without serial number: {device}")
                                        continue
                                    
                                    # Skip duplicates
                                    if any(d["device_id"] == device_sn for d in devices_info):
                                        continue
                                    
                                    print(f"AnkerService: Processed - Name: {device_name}, Type: {device_type}, Model: {device_model}, SN: {device_sn}")
                                    
                                    devices_info.append({
                                        "device_id": device_sn,
                                        "device_name": device_name,
                                        "device_type": device_type,
                                        "device_model": device_model,
                                        "serial_number": device_sn,
                                        "site_id": site_id,
                                        "site_name": site_info.get("site_name", ""),
                                        "device_info": device
                                    })
                
                print(f"AnkerService: Found {len(devices_info)} devices")
                return {
                    "success": True,
                    "sites": sites,
                    "devices": devices_info
                }
                
            except Exception as e:
                print(f"AnkerService: Error during authentication: {type(e).__name__}: {str(e)}")
                import traceback
                traceback.print_exc()
                return {
                    "success": False,
                    "error": str(e)
                }
    
    async def collect_device_data(self, user: User, db: Session) -> bool:
        """Collect current data from all user devices"""
        async with ClientSession() as session:
            try:
                # Decrypt password
                password = self.decrypt_password(user.anker_password_encrypted)
                
                # Create API instance
                anker_api = api.AnkerSolixApi(
                    email=user.anker_email,
                    password=password,
                    countryId=user.anker_country,
                    websession=session
                )
                
                # Authenticate
                await anker_api.async_authenticate()
                
                # Get current time
                timestamp = datetime.utcnow()
                
                # Import API types
                from api.apitypes import API_CHARGING_ENDPOINTS
                
                # Get all sites
                await anker_api.update_sites()
                sites = anker_api.sites
                
                for site_id in sites:
                    # Get scene info for real-time power flow
                    scene_info = await anker_api.get_scene_info(site_id)
                    
                    # Debug print the scene_info to understand structure
                    print(f"Scene info structure: {json.dumps(scene_info, indent=2)}")
                    
                    # Get system running info for totals
                    try:
                        system_info = await anker_api.apisession.request(
                            "post",
                            API_CHARGING_ENDPOINTS["get_system_running_info"],
                            json={"siteId": site_id}
                        )
                        system_data = system_info.get("data", {})
                        print(f"System info data: {json.dumps(system_data, indent=2)}")
                    except Exception as e:
                        print(f"Could not get system info: {e}")
                        system_data = {}
                    
                    # Extract power flow data from scene_info
                    pps_info = scene_info.get("pps_info", {})
                    home_info = scene_info.get("home_info", {})
                    statistics = scene_info.get("statistics", [])
                    
                    # Find the Power Panel device
                    powerpanel = db.query(Device).filter(
                        Device.user_id == user.id,
                        Device.device_type == "powerpanel"
                    ).first()
                    
                    if powerpanel:
                        # Extract power values - PowerPanel reports values as strings with units
                        charging_power_str = home_info.get("charging_power", "0")
                        if isinstance(charging_power_str, str):
                            charging_power = float(charging_power_str.replace("W", "").replace(",", "").strip())
                        else:
                            charging_power = float(charging_power_str)
                        
                        # Battery power from pps_info
                        battery_power_str = pps_info.get("total_battery_power", "0")
                        if isinstance(battery_power_str, str):
                            battery_power = float(battery_power_str.replace("W", "").replace(",", "").strip())
                        else:
                            battery_power = float(battery_power_str)
                        
                        # Try to get battery SOC from pps_info
                        battery_soc = 0.0
                        if "battery_soc" in pps_info:
                            battery_soc = float(pps_info.get("battery_soc", "0").replace("%", "").strip())
                        
                        # Also check for F3800 specific battery info in statistics
                        for stat in statistics:
                            if stat.get("type") == "3":  # Battery statistics
                                battery_soc = float(stat.get("total", "0"))
                        
                        print(f"Extracted power values - Grid: {charging_power}W, Battery: {battery_power}W, SOC: {battery_soc}%")
                        
                        # Create energy data entry
                        energy_entry = EnergyData(
                            user_id=user.id,
                            device_id=powerpanel.id,
                            timestamp=timestamp,
                            
                            # Power flow data (real-time) - values in Watts
                            grid_power=charging_power,  # Positive = from grid, Negative = to grid
                            battery_power=battery_power,  # Positive = charging, Negative = discharging
                            solar_power=0.0,  # Solar not directly reported in PowerPanel
                            home_power=abs(charging_power) + abs(battery_power),  # Total home consumption
                            
                            # Battery status - F3800 has 3.84 kWh each, 2 units = 7.68 kWh total
                            battery_soc=battery_soc,
                            
                            # Energy totals from system info
                            grid_energy_imported=float(system_data.get("total_system_savings", 0)),
                            grid_energy_exported=0.0,
                            battery_energy_charged=0.0,
                            battery_energy_discharged=0.0,
                            solar_energy_generated=float(system_data.get("total_system_power_generation", 0)),
                            home_energy_consumed=float(system_data.get("total_system_savings", 0))
                        )
                        
                        db.add(energy_entry)
                        
                        # Update or create daily stats
                        today = timestamp.date()
                        daily_stats = db.query(DailyStats).filter(
                            DailyStats.user_id == user.id,
                            DailyStats.device_id == powerpanel.id,
                            DailyStats.date == today
                        ).first()
                        
                        if not daily_stats:
                            daily_stats = DailyStats(
                                user_id=user.id,
                                device_id=powerpanel.id,
                                date=today
                            )
                            db.add(daily_stats)
                        
                        # Update daily totals from statistics
                        for stat in statistics:
                            stat_type = stat.get("type", "")
                            total = float(stat.get("total", "0"))
                            if stat_type == "1":  # Energy in kWh
                                daily_stats.total_home_consumed = total
                            elif stat_type == "2":  # CO2 saved in kg
                                daily_stats.total_grid_exported = 0.0  # Use for CO2 tracking
                        
                        # Broadcast update via WebSocket
                        from app.services.websocket_service import ws_manager
                        await ws_manager.send_user_update(
                            user.id,
                            {
                                "type": "data_update",
                                "timestamp": timestamp.isoformat(),
                                "data": {
                                    "power_flow": {
                                        "grid": energy_entry.grid_power,
                                        "battery": energy_entry.battery_power,
                                        "solar": energy_entry.solar_power,
                                        "home": energy_entry.home_power,
                                        "battery_soc": energy_entry.battery_soc
                                    },
                                    "totals": {
                                        "system_savings": system_data.get("total_system_savings", 0),
                                        "carbon_saved": system_data.get("save_carbon_footprint", 0),
                                        "total_generation": system_data.get("total_system_power_generation", 0)
                                    }
                                }
                            }
                        )
                
                # Update last sync time
                user.last_sync = timestamp
                db.commit()
                
                return True
                
            except Exception as e:
                print(f"Error collecting data: {str(e)}")
                db.rollback()
                return False
    
    async def import_historical_data(self, user: User, db: Session, days_back: int = 30) -> bool:
        """Import historical energy data"""
        async with ClientSession() as session:
            try:
                # Decrypt password
                password = self.decrypt_password(user.anker_password_encrypted)
                
                # Create API instance
                anker_api = api.AnkerSolixApi(
                    email=user.anker_email,
                    password=password,
                    countryId=user.anker_country,
                    websession=session
                )
                
                # Authenticate
                await anker_api.async_authenticate()
                
                # Get sites
                await anker_api.update_sites()
                sites = anker_api.sites
                
                # Calculate date range
                end_date = datetime.utcnow().date()
                start_date = end_date - timedelta(days=days_back)
                
                for site_id in sites:
                    # Get historical data for site
                    current_date = start_date
                    
                    while current_date <= end_date:
                        try:
                            # Get energy statistics for the day
                            energy_stats = await anker_api.get_energy_statistics(
                                site_id=site_id,
                                start_date=current_date.strftime("%Y-%m-%d"),
                                end_date=current_date.strftime("%Y-%m-%d"),
                                device_type="all"
                            )
                            
                            # Process energy data
                            for device_data in energy_stats.get("data", []):
                                device_sn = device_data.get("device_sn")
                                
                                # Find device in database
                                device = db.query(Device).filter_by(
                                    device_id=device_sn,
                                    user_id=user.id
                                ).first()
                                
                                if not device:
                                    continue
                                
                                # Check if we already have data for this day
                                existing = db.query(DailyStats).filter_by(
                                    user_id=user.id,
                                    device_id=device.id,
                                    date=current_date
                                ).first()
                                
                                if not existing:
                                    # Create daily stats entry
                                    daily_stats = DailyStats(
                                        user_id=user.id,
                                        device_id=device.id,
                                        date=current_date,
                                        
                                        # Extract daily totals from API response
                                        total_grid_imported=self._extract_value(device_data, "grid_to_home_energy", 0),
                                        total_grid_exported=self._extract_value(device_data, "home_to_grid_energy", 0),
                                        total_battery_charged=self._extract_value(device_data, "charge_energy", 0),
                                        total_battery_discharged=self._extract_value(device_data, "discharge_energy", 0),
                                        total_solar_generated=self._extract_value(device_data, "solar_energy", 0),
                                        total_home_consumed=self._extract_value(device_data, "home_energy", 0)
                                    )
                                    
                                    db.add(daily_stats)
                            
                            # Add delay to avoid rate limiting
                            await asyncio.sleep(0.5)
                            
                        except Exception as e:
                            print(f"Error getting data for {current_date}: {str(e)}")
                        
                        current_date += timedelta(days=1)
                
                db.commit()
                return True
                
            except Exception as e:
                print(f"Error importing historical data: {str(e)}")
                db.rollback()
                return False
    
    def _extract_value(self, data: Dict, key: str, default: Any = None) -> Any:
        """Safely extract value from nested dictionary"""
        try:
            keys = key.split(".")
            value = data
            for k in keys:
                if isinstance(value, dict):
                    value = value.get(k)
                else:
                    return default
            return value if value is not None else default
        except:
            return default
