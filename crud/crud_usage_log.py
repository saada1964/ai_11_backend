# app/crud/crud_usage_log.py
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func
from decimal import Decimal

from models.models import UsageLog

async def get_total_cost_for_conversation(db: AsyncSession, conversation_id: int) -> Decimal:
    """
    يحسب التكلفة الإجمالية لجميع الإجراءات المسجلة في محادثة معينة.
    """
    result = await db.execute(
        select(func.sum(UsageLog.cost_usd))
        .filter(UsageLog.conversation_id == conversation_id)
    )
    total_cost = result.scalar_one_or_none()
    return total_cost or Decimal("0.0")