# app/crud/crud_conversation.py
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, update
from typing import List

from models.models import Conversation, Message

async def get_conversation_summary(db: AsyncSession, conversation_id: int) -> str | None:
    """يجلب ملخص محادثة معينة."""
    conv = await db.get(Conversation, conversation_id)
    return conv.summary if conv else None

async def get_recent_messages(db: AsyncSession, conversation_id: int, limit: int = 5) -> List[Message]:
    """يجلب آخر الرسائل من محادثة معينة."""
    result = await db.execute(
        select(Message)
        .filter(Message.conversation_id == conversation_id)
        .order_by(Message.id.desc())
        .limit(limit)
    )
    # عكس الترتيب للحصول على الترتيب الزمني الصحيح (الأقدم أولاً)
    return list(reversed(result.scalars().all()))


async def increment_message_count(db: AsyncSession, conversation_id: int) -> int:
    """
    يزيد عداد الرسائل الإجمالي لمحادثة ويعيد العدد الجديد.
    """
    stmt = (
        update(Conversation)
        .where(Conversation.id == conversation_id)
        .values(total_messages=Conversation.total_messages + 1)
        .returning(Conversation.total_messages) # إرجاع القيمة المحدثة
    )
    result = await db.execute(stmt)
    new_count = result.scalar()
    return new_count

async def create_conversation(db: AsyncSession, user_id: int, title: str) -> Conversation:
    """ينشئ محادثة جديدة للمستخدم."""
    new_conversation = Conversation(
        user_id=user_id,
        title=title,
        summary="",
        total_messages=0
    )
    db.add(new_conversation)
    await db.commit()
    await db.refresh(new_conversation)
    return new_conversation