from apscheduler.schedulers.asyncio import AsyncIOScheduler
from apscheduler.triggers.interval import IntervalTrigger
from datetime import datetime
import asyncio
from sqlalchemy.orm import Session
from app.database import SessionLocal
from app.models.models import User
from app.services.anker_service import AnkerService

class SchedulerService:
    def __init__(self):
        self.scheduler = AsyncIOScheduler()
        self.anker_service = AnkerService()
        self.running_tasks = set()
    
    def start(self):
        """Start the scheduler"""
        self.scheduler.add_job(
            self.collect_all_users_data,
            IntervalTrigger(minutes=30),
            id='collect_data',
            name='Collect Anker data every 30 minutes',
            replace_existing=True
        )
        self.scheduler.start()
        print("Scheduler started - collecting data every 30 minutes")
    
    def stop(self):
        """Stop the scheduler"""
        self.scheduler.shutdown()
    
    async def collect_all_users_data(self):
        """Collect data for all users"""
        print(f"Starting data collection at {datetime.utcnow()}")
        
        db = SessionLocal()
        try:
            # Get all users
            users = db.query(User).all()
            
            # Create tasks for each user
            tasks = []
            for user in users:
                if user.id not in self.running_tasks:
                    self.running_tasks.add(user.id)
                    task = asyncio.create_task(self._collect_user_data(user.id))
                    tasks.append(task)
            
            # Wait for all tasks to complete
            if tasks:
                await asyncio.gather(*tasks, return_exceptions=True)
            
            print(f"Data collection completed at {datetime.utcnow()}")
            
        finally:
            db.close()
    
    async def _collect_user_data(self, user_id: int):
        """Collect data for a specific user"""
        db = SessionLocal()
        try:
            user = db.query(User).filter_by(id=user_id).first()
            if user:
                success = await self.anker_service.collect_device_data(user, db)
                if success:
                    print(f"Successfully collected data for user {user.username}")
                else:
                    print(f"Failed to collect data for user {user.username}")
        except Exception as e:
            print(f"Error collecting data for user {user_id}: {str(e)}")
        finally:
            self.running_tasks.discard(user_id)
            db.close()
    
    async def trigger_immediate_collection(self, user_id: int):
        """Trigger immediate data collection for a specific user"""
        if user_id not in self.running_tasks:
            await self._collect_user_data(user_id)

# Global scheduler instance
scheduler_service = SchedulerService()
