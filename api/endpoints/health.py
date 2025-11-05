# app/api/endpoints/health.py
from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import text

from database.database import get_db
from config.settings import settings
from config.logger import logger
# ## جديد: استيراد القواميس العالمية
from core.global_store import AVAILABLE_LLMS, AVAILABLE_TOOLS, MODELS_BY_ROLE

router = APIRouter()

@router.get("/")
async def health_check():
    """Simple health check"""
    return {"status": "healthy"}

@router.get("/detailed")
async def detailed_health_check(db: AsyncSession = Depends(get_db)):
    """Detailed health check reading from in-memory cache and DB for status."""
    
    db_status = "disconnected"
    db_info = {}
    
    # --- 1. تحقق من اتصال قاعدة البيانات (هذا هو الاستعلام الوحيد الذي نحتاجه) ---
    try:
        db_result = await db.execute(text("SELECT version()"))
        db_version = db_result.scalar()
        db_status = "connected"
        db_info = {"version": db_version}
    except Exception as e:
        logger.error(f"Database health check failed: {e}")
        db_info = {"error": str(e)}

    # --- 2. قراءة باقي المعلومات من ذاكرة التخزين المؤقت ---
    try:
        active_models = len(AVAILABLE_LLMS)
        active_tools = len(AVAILABLE_TOOLS)
        
        return {
            "status": "healthy" if db_status == "connected" else "unhealthy",
            "service": "AI Agent Kernel",
            "version": "1.0.0",
            "environment": settings.environment,
            "debug": settings.debug,
            "components": {
                "database": {
                    "status": db_status,
                    **db_info
                },
                "cache": {
                    "status": "loaded",
                    "active_models_count": active_models,
                    "active_tools_count": active_tools,
                    "roles_configured": list(MODELS_BY_ROLE.keys())
                },
                "redis": {
                    "status": "configured",
                    "url": settings.redis_url
                },
                "celery": {
                    "status": "configured",
                    "broker": settings.celery_broker_url
                }
            }
        }
        
    except Exception as e:
        logger.error(f"Detailed health check failed while reading cache: {e}")
        return {
            "status": "unhealthy",
            "error": str(e),
            "components": {
                "database": {"status": db_status, **db_info},
                "cache": {"status": "failed_to_read"},
            }
        }