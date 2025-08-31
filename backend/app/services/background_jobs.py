"""
Background job system for periodic data processing and maintenance.

This module provides background tasks for:
- Periodic score recalculation
- Cache warming
- Data cleanup and maintenance
"""

import asyncio
import logging
from datetime import datetime, timedelta
from typing import Dict, List
import schedule
import time
from threading import Thread

from sqlalchemy.orm import Session
from app.core.database import SessionLocal
from app.services.heatmap import HeatmapService
from app.services.cache import cache_service
from app.models.geo import HexScore
from app.core.config import settings

logger = logging.getLogger(__name__)


class BackgroundJobManager:
    """Manager for background jobs and scheduled tasks."""
    
    def __init__(self):
        self.running = False
        self.job_thread = None
    
    def start(self):
        """Start the background job scheduler."""
        if self.running:
            logger.warning("Background job manager is already running")
            return
        
        self.running = True
        
        # Schedule jobs
        self._schedule_jobs()
        
        # Start scheduler in a separate thread
        self.job_thread = Thread(target=self._run_scheduler, daemon=True)
        self.job_thread.start()
        
        logger.info("Background job manager started")
    
    def stop(self):
        """Stop the background job scheduler."""
        self.running = False
        if self.job_thread:
            self.job_thread.join(timeout=5)
        logger.info("Background job manager stopped")
    
    def _schedule_jobs(self):
        """Schedule all background jobs."""
        
        # Daily score recalculation at 2 AM
        schedule.every().day.at("02:00").do(self._run_daily_score_recalculation)
        
        # Cache warming every 4 hours
        schedule.every(4).hours.do(self._run_cache_warming)
        
        # Cleanup old scores weekly on Sunday at 3 AM
        schedule.every().sunday.at("03:00").do(self._run_weekly_cleanup)
        
        # Health check every 30 minutes
        schedule.every(30).minutes.do(self._run_health_check)
        
        logger.info("Background jobs scheduled")
    
    def _run_scheduler(self):
        """Run the job scheduler loop."""
        logger.info("Background job scheduler started")
        
        while self.running:
            try:
                schedule.run_pending()
                time.sleep(60)  # Check every minute
            except Exception as e:
                logger.error(f"Error in background job scheduler: {str(e)}")
                time.sleep(60)
        
        logger.info("Background job scheduler stopped")
    
    def _run_daily_score_recalculation(self):
        """Daily job to recalculate scores for all hexagons."""
        logger.info("Starting daily score recalculation")
        
        try:
            db = SessionLocal()
            
            # Recalculate scores for all cities
            cities = ["surabaya"]  # Add more cities as needed
            total_stats = {"processed": 0, "created": 0, "updated": 0, "errors": 0}
            
            for city in cities:
                logger.info(f"Recalculating scores for {city}")
                
                # Force refresh of all scores
                stats = HeatmapService.precompute_all_scores(
                    db=db, 
                    city=city, 
                    force_refresh=True
                )
                
                # Accumulate statistics
                for key in total_stats:
                    total_stats[key] += stats.get(key, 0)
                
                logger.info(f"Completed recalculation for {city}: {stats}")
                
                # Invalidate cache for this city
                for category in settings.SUPPORTED_BUSINESS_CATEGORIES:
                    cache_service.invalidate_heatmap_cache(city, category)
            
            db.close()
            
            logger.info(f"Daily score recalculation completed. Total stats: {total_stats}")
            
        except Exception as e:
            logger.error(f"Daily score recalculation failed: {str(e)}")
    
    def _run_cache_warming(self):
        """Warm up cache with frequently accessed data."""
        logger.info("Starting cache warming")
        
        try:
            db = SessionLocal()
            
            # Warm cache for popular city-category combinations
            popular_combinations = [
                ("surabaya", "coffee_shop"),
                ("surabaya", "restaurant"),
                ("surabaya", "laundry"),
                ("surabaya", "barbershop"),
                ("surabaya", "fried_chicken")
            ]
            
            warmed_count = 0
            
            for city, category in popular_combinations:
                try:
                    # Check if already cached
                    if cache_service.get_heatmap_data(city, category):
                        logger.debug(f"Cache already warm for {city}:{category}")
                        continue
                    
                    # Generate and cache heatmap data
                    hex_data = HeatmapService.get_heatmap_data(
                        db=db,
                        city=city,
                        category=category,
                        limit=1000  # Limit for cache warming
                    )
                    
                    if hex_data:
                        cache_service.set_heatmap_data(city, category, hex_data, ttl_minutes=30)
                        
                        # Also cache top areas and stats
                        top_areas = HeatmapService.get_top_areas(db, city, category)
                        stats = HeatmapService.get_heatmap_statistics(db, city, category)
                        
                        cache_service.set_top_areas(city, category, top_areas, ttl_minutes=30)
                        cache_service.set_heatmap_stats(city, category, stats, ttl_minutes=60)
                        
                        warmed_count += 1
                        logger.debug(f"Warmed cache for {city}:{category}")
                
                except Exception as e:
                    logger.error(f"Error warming cache for {city}:{category}: {str(e)}")
                    continue
            
            db.close()
            
            logger.info(f"Cache warming completed. Warmed {warmed_count} combinations")
            
        except Exception as e:
            logger.error(f"Cache warming failed: {str(e)}")
    
    def _run_weekly_cleanup(self):
        """Weekly cleanup of old data and maintenance tasks."""
        logger.info("Starting weekly cleanup")
        
        try:
            db = SessionLocal()
            
            # Clean up old hex scores (older than 30 days)
            cutoff_date = datetime.utcnow() - timedelta(days=30)
            
            old_scores = db.query(HexScore).filter(
                HexScore.created_at < cutoff_date
            ).count()
            
            if old_scores > 0:
                db.query(HexScore).filter(
                    HexScore.created_at < cutoff_date
                ).delete()
                
                db.commit()
                logger.info(f"Cleaned up {old_scores} old hex scores")
            else:
                logger.info("No old hex scores to clean up")
            
            # Database maintenance (analyze tables for better query performance)
            try:
                from sqlalchemy import text
                db.execute(text("ANALYZE geo_hex_features"))
                db.execute(text("ANALYZE hex_scores"))
                db.commit()
                logger.info("Database analysis completed")
            except Exception as e:
                logger.warning(f"Database analysis failed: {str(e)}")
            
            db.close()
            
            logger.info("Weekly cleanup completed")
            
        except Exception as e:
            logger.error(f"Weekly cleanup failed: {str(e)}")
    
    def _run_health_check(self):
        """Periodic health check of system components."""
        try:
            # Check database connectivity
            db = SessionLocal()
            from sqlalchemy import text
            db.execute(text("SELECT 1")).scalar()
            db.close()
            
            # Check cache service
            cache_info = cache_service.get_cache_info()
            
            # Log health status
            if cache_info.get("status") == "available":
                logger.debug("Health check passed: Database and cache are healthy")
            else:
                logger.warning(f"Health check warning: Cache status: {cache_info.get('status')}")
            
        except Exception as e:
            logger.error(f"Health check failed: {str(e)}")


# Global background job manager instance
job_manager = BackgroundJobManager()


def start_background_jobs():
    """Start background job processing."""
    job_manager.start()


def stop_background_jobs():
    """Stop background job processing."""
    job_manager.stop()


# Manual job execution functions for testing and admin use
def manual_score_recalculation(city: str = "surabaya", force_refresh: bool = True) -> Dict:
    """
    Manually trigger score recalculation for a specific city.
    
    Args:
        city: City to recalculate scores for
        force_refresh: Whether to recalculate existing scores
        
    Returns:
        Dictionary with operation statistics
    """
    logger.info(f"Manual score recalculation triggered for {city}")
    
    try:
        db = SessionLocal()
        
        stats = HeatmapService.precompute_all_scores(
            db=db,
            city=city,
            force_refresh=force_refresh
        )
        
        # Invalidate cache
        for category in settings.SUPPORTED_BUSINESS_CATEGORIES:
            cache_service.invalidate_heatmap_cache(city, category)
        
        db.close()
        
        logger.info(f"Manual score recalculation completed for {city}: {stats}")
        return stats
        
    except Exception as e:
        logger.error(f"Manual score recalculation failed for {city}: {str(e)}")
        return {"error": str(e)}


def manual_cache_warming(city: str = "surabaya") -> Dict:
    """
    Manually trigger cache warming for a specific city.
    
    Args:
        city: City to warm cache for
        
    Returns:
        Dictionary with operation statistics
    """
    logger.info(f"Manual cache warming triggered for {city}")
    
    try:
        db = SessionLocal()
        
        warmed_count = 0
        errors = 0
        
        for category in settings.SUPPORTED_BUSINESS_CATEGORIES:
            try:
                # Generate and cache data
                hex_data = HeatmapService.get_heatmap_data(db, city, category, limit=1000)
                top_areas = HeatmapService.get_top_areas(db, city, category)
                stats = HeatmapService.get_heatmap_statistics(db, city, category)
                
                if hex_data:
                    cache_service.set_heatmap_data(city, category, hex_data, ttl_minutes=30)
                    cache_service.set_top_areas(city, category, top_areas, ttl_minutes=30)
                    cache_service.set_heatmap_stats(city, category, stats, ttl_minutes=60)
                    warmed_count += 1
                
            except Exception as e:
                logger.error(f"Error warming cache for {city}:{category}: {str(e)}")
                errors += 1
        
        db.close()
        
        result = {"warmed_count": warmed_count, "errors": errors}
        logger.info(f"Manual cache warming completed for {city}: {result}")
        return result
        
    except Exception as e:
        logger.error(f"Manual cache warming failed for {city}: {str(e)}")
        return {"error": str(e)}