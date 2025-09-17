from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from sqlalchemy import func, and_
from datetime import datetime, timedelta, date
from typing import List, Optional
from pydantic import BaseModel

from app.database import get_db
from app.models.models import User, Device, EnergyData, DailyStats
from app.api.auth import get_current_user

router = APIRouter(prefix="/api/energy", tags=["energy"])

# Pydantic models
class EnergyDataResponse(BaseModel):
    timestamp: datetime
    grid_power: Optional[float]
    battery_power: Optional[float]
    solar_power: Optional[float]
    home_power: Optional[float]
    battery_soc: Optional[float]
    grid_energy_imported: Optional[float]
    grid_energy_exported: Optional[float]
    battery_energy_charged: Optional[float]
    battery_energy_discharged: Optional[float]
    solar_energy_generated: Optional[float]
    home_energy_consumed: Optional[float]

class DailyStatsResponse(BaseModel):
    date: date
    total_grid_imported: Optional[float]
    total_grid_exported: Optional[float]
    total_battery_charged: Optional[float]
    total_battery_discharged: Optional[float]
    total_solar_generated: Optional[float]
    total_home_consumed: Optional[float]
    peak_grid_power: Optional[float]
    peak_battery_power: Optional[float]
    peak_solar_power: Optional[float]
    peak_home_power: Optional[float]
    min_battery_soc: Optional[float]
    max_battery_soc: Optional[float]
    avg_battery_soc: Optional[float]

class MonthlyStatsResponse(BaseModel):
    month: str
    year: int
    total_grid_imported: float
    total_grid_exported: float
    total_battery_charged: float
    total_battery_discharged: float
    total_solar_generated: float
    total_home_consumed: float
    net_grid_usage: float
    self_sufficiency_rate: float

# Routes
@router.get("/realtime")
async def get_realtime_data(
    device_id: Optional[int] = Query(None),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Get the most recent energy data"""
    query = db.query(EnergyData).filter(EnergyData.user_id == current_user.id)
    
    if device_id:
        query = query.filter(EnergyData.device_id == device_id)
    
    # Get the most recent data for each device
    if not device_id:
        # Subquery to get max timestamp per device
        subquery = db.query(
            EnergyData.device_id,
            func.max(EnergyData.timestamp).label('max_timestamp')
        ).filter(
            EnergyData.user_id == current_user.id
        ).group_by(EnergyData.device_id).subquery()
        
        # Join to get the actual records
        data = db.query(EnergyData).join(
            subquery,
            and_(
                EnergyData.device_id == subquery.c.device_id,
                EnergyData.timestamp == subquery.c.max_timestamp
            )
        ).all()
    else:
        data = query.order_by(EnergyData.timestamp.desc()).limit(1).all()
    
    return [
        EnergyDataResponse(
            timestamp=item.timestamp,
            grid_power=item.grid_power,
            battery_power=item.battery_power,
            solar_power=item.solar_power,
            home_power=item.home_power,
            battery_soc=item.battery_soc,
            grid_energy_imported=item.grid_energy_imported,
            grid_energy_exported=item.grid_energy_exported,
            battery_energy_charged=item.battery_energy_charged,
            battery_energy_discharged=item.battery_energy_discharged,
            solar_energy_generated=item.solar_energy_generated,
            home_energy_consumed=item.home_energy_consumed
        )
        for item in data
    ]

@router.get("/history")
async def get_historical_data(
    device_id: Optional[int] = Query(None),
    start_date: Optional[datetime] = Query(None),
    end_date: Optional[datetime] = Query(None),
    interval: str = Query("hour", regex="^(hour|day)$"),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Get historical energy data with aggregation"""
    # Default date range if not provided
    if not end_date:
        end_date = datetime.utcnow()
    if not start_date:
        start_date = end_date - timedelta(days=7)
    
    query = db.query(EnergyData).filter(
        EnergyData.user_id == current_user.id,
        EnergyData.timestamp >= start_date,
        EnergyData.timestamp <= end_date
    )
    
    if device_id:
        query = query.filter(EnergyData.device_id == device_id)
    
    data = query.order_by(EnergyData.timestamp).all()
    
    # If interval is day, aggregate by day
    if interval == "day":
        # Group by day and calculate averages/sums
        daily_data = {}
        for item in data:
            day = item.timestamp.date()
            if day not in daily_data:
                daily_data[day] = {
                    "count": 0,
                    "grid_power_sum": 0,
                    "battery_power_sum": 0,
                    "solar_power_sum": 0,
                    "home_power_sum": 0,
                    "battery_soc_sum": 0
                }
            
            daily_data[day]["count"] += 1
            daily_data[day]["grid_power_sum"] += item.grid_power or 0
            daily_data[day]["battery_power_sum"] += item.battery_power or 0
            daily_data[day]["solar_power_sum"] += item.solar_power or 0
            daily_data[day]["home_power_sum"] += item.home_power or 0
            daily_data[day]["battery_soc_sum"] += item.battery_soc or 0
        
        # Calculate averages
        result = []
        for day, values in sorted(daily_data.items()):
            count = values["count"]
            result.append({
                "timestamp": datetime.combine(day, datetime.min.time()),
                "grid_power": values["grid_power_sum"] / count,
                "battery_power": values["battery_power_sum"] / count,
                "solar_power": values["solar_power_sum"] / count,
                "home_power": values["home_power_sum"] / count,
                "battery_soc": values["battery_soc_sum"] / count
            })
        
        return result
    else:
        # Return hourly data
        return [
            {
                "timestamp": item.timestamp,
                "grid_power": item.grid_power,
                "battery_power": item.battery_power,
                "solar_power": item.solar_power,
                "home_power": item.home_power,
                "battery_soc": item.battery_soc
            }
            for item in data
        ]

@router.get("/daily", response_model=List[DailyStatsResponse])
async def get_daily_stats(
    device_id: Optional[int] = Query(None),
    start_date: Optional[date] = Query(None),
    end_date: Optional[date] = Query(None),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Get daily energy statistics"""
    # Default date range if not provided
    if not end_date:
        end_date = date.today()
    if not start_date:
        start_date = end_date - timedelta(days=30)
    
    query = db.query(DailyStats).filter(
        DailyStats.user_id == current_user.id,
        DailyStats.date >= start_date,
        DailyStats.date <= end_date
    )
    
    if device_id:
        query = query.filter(DailyStats.device_id == device_id)
    
    data = query.order_by(DailyStats.date).all()
    
    return [
        DailyStatsResponse(
            date=item.date,
            total_grid_imported=item.total_grid_imported,
            total_grid_exported=item.total_grid_exported,
            total_battery_charged=item.total_battery_charged,
            total_battery_discharged=item.total_battery_discharged,
            total_solar_generated=item.total_solar_generated,
            total_home_consumed=item.total_home_consumed,
            peak_grid_power=item.peak_grid_power,
            peak_battery_power=item.peak_battery_power,
            peak_solar_power=item.peak_solar_power,
            peak_home_power=item.peak_home_power,
            min_battery_soc=item.min_battery_soc,
            max_battery_soc=item.max_battery_soc,
            avg_battery_soc=item.avg_battery_soc
        )
        for item in data
    ]

@router.get("/monthly", response_model=List[MonthlyStatsResponse])
async def get_monthly_stats(
    device_id: Optional[int] = Query(None),
    year: Optional[int] = Query(None),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Get monthly energy statistics"""
    if not year:
        year = date.today().year
    
    # Query daily stats and aggregate by month
    query = db.query(
        func.extract('month', DailyStats.date).label('month'),
        func.sum(DailyStats.total_grid_imported).label('total_grid_imported'),
        func.sum(DailyStats.total_grid_exported).label('total_grid_exported'),
        func.sum(DailyStats.total_battery_charged).label('total_battery_charged'),
        func.sum(DailyStats.total_battery_discharged).label('total_battery_discharged'),
        func.sum(DailyStats.total_solar_generated).label('total_solar_generated'),
        func.sum(DailyStats.total_home_consumed).label('total_home_consumed')
    ).filter(
        DailyStats.user_id == current_user.id,
        func.extract('year', DailyStats.date) == year
    )
    
    if device_id:
        query = query.filter(DailyStats.device_id == device_id)
    
    data = query.group_by(func.extract('month', DailyStats.date)).all()
    
    result = []
    for item in data:
        total_grid_imported = item.total_grid_imported or 0
        total_grid_exported = item.total_grid_exported or 0
        total_solar_generated = item.total_solar_generated or 0
        total_home_consumed = item.total_home_consumed or 0
        
        net_grid_usage = total_grid_imported - total_grid_exported
        self_sufficiency_rate = 0
        
        if total_home_consumed > 0:
            self_sufficiency_rate = ((total_home_consumed - total_grid_imported) / total_home_consumed) * 100
            self_sufficiency_rate = max(0, min(100, self_sufficiency_rate))
        
        result.append(MonthlyStatsResponse(
            month=datetime(year, int(item.month), 1).strftime("%B"),
            year=year,
            total_grid_imported=total_grid_imported,
            total_grid_exported=total_grid_exported,
            total_battery_charged=item.total_battery_charged or 0,
            total_battery_discharged=item.total_battery_discharged or 0,
            total_solar_generated=total_solar_generated,
            total_home_consumed=total_home_consumed,
            net_grid_usage=net_grid_usage,
            self_sufficiency_rate=self_sufficiency_rate
        ))
    
    return result


@router.post("/sync-now")
async def sync_now(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """Manually trigger data sync from Anker API"""
    try:
        # Import the scheduler service
        from app.services.scheduler_service import scheduler_service
        
        # Trigger immediate collection for current user
        await scheduler_service.trigger_immediate_collection(current_user.id)
        
        return {"status": "success", "message": "Data sync initiated successfully"}
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to sync data: {str(e)}")
