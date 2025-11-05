# app/services/cache_manager.py
import os
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

# استيراد القواميس العالمية
from core.global_store import AVAILABLE_LLMS, MODELS_BY_ROLE, AVAILABLE_TOOLS

# استيراد نماذج SQLAlchemy الفعلية
from models import models as orm

# استيراد نماذج Pydantic الفعلية
from schemas import schemas

# استيراد مدير جلسة قاعدة البيانات
from database.database import get_db_sync, AsyncSessionLocal

# ======================================================================
# المنطق المشترك (يعمل مع أي نوع من الجلسات)
# ======================================================================
def _populate_cache_from_orm_objects(all_llms_orm, all_tools_orm):
    """
    دالة مساعدة تقوم بملء قواميس settings من كائنات ORM.
    """
    # مسح القواميس القديمة
    AVAILABLE_LLMS.clear()
    MODELS_BY_ROLE.clear()
    AVAILABLE_TOOLS.clear()

    # --- ملء نماذج اللغة ---
    for llm_orm in all_llms_orm:
        # ## تغيير: استخدام schemas.LLMModel بدلاً من LLMSettings
        llm_schema = schemas.LLMModel.model_validate(llm_orm)
        
        # جلب وتخزين المفتاح في كائن Pydantic
        if llm_orm.api_key_name:
            # ## جديد: إضافة حقل api_key ديناميكيًا إلى كائن Pydantic
            # بما أن النموذج الأصلي لا يحتوي عليه
            setattr(llm_schema, 'api_key', os.getenv(llm_orm.api_key_name))
            if not getattr(llm_schema, 'api_key', None):
                print(f"--- WARNING: API key '{llm_orm.api_key_name}' not found for model '{llm_schema.name}'. ---")
        
        AVAILABLE_LLMS[llm_schema.name] = llm_schema
        if llm_orm.role:
            MODELS_BY_ROLE[llm_orm.role] = llm_schema.name
    
    print(f"--- Cache populated with {len(AVAILABLE_LLMS)} active LLM models.")

    # --- ملء الأدوات ---
    for tool_orm in all_tools_orm:
        # ## تغيير: استخدام schemas.Tool بدلاً من ToolSettings
        tool_schema = schemas.Tool.model_validate(tool_orm)
        
        if tool_orm.api_key_name:
            setattr(tool_schema, 'api_key', os.getenv(tool_orm.api_key_name))
            if not getattr(tool_schema, 'api_key', None):
                print(f"--- WARNING: API key '{tool_orm.api_key_name}' not found for tool '{tool_schema.name}'. ---")
        
        AVAILABLE_TOOLS[tool_schema.name] = tool_schema
    
    print(f"--- Cache populated with {len(AVAILABLE_TOOLS)} active tools.")

# ======================================================================
# الأغلفة (Wrappers)
# ======================================================================

async def load_app_cache():
    """
    الغلاف غير المتزامن (لـ FastAPI).
    يجلب البيانات من قاعدة البيانات ثم يستدعي المنطق المشترك.
    """
    print("--- [Async] Reloading in-memory cache from database... ---")
    db = AsyncSessionLocal()
    try:
        llm_result = await db.execute(select(orm.LLMModel).where(orm.LLMModel.is_active == True))
        all_llms_orm = llm_result.scalars().all()
        
        tool_result = await db.execute(select(orm.Tool).where(orm.Tool.is_active == True))
        all_tools_orm = tool_result.scalars().all()
        
        _populate_cache_from_orm_objects(all_llms_orm, all_tools_orm)
    finally:
        await db.close()

def load_data_into_cache_sync():
    """
    الغلاف المتزامن (لـ Celery).
    يجلب البيانات من قاعدة البيانات ثم يستدعي المنطق المشترك.
    """
    print("--- [Sync] Initializing cache from database... ---")
    with get_db_sync() as db:
        all_llms_orm = db.query(orm.LLMModel).filter(orm.LLMModel.is_active == True).all()
        all_tools_orm = db.query(orm.Tool).filter(orm.Tool.is_active == True).all()
        
        _populate_cache_from_orm_objects(all_llms_orm, all_tools_orm)