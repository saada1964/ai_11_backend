# app/crud/crud_message.py
from sqlalchemy.ext.asyncio import AsyncSession
from models.models import Message

async def create_message(
    db: AsyncSession, 
    conversation_id: int, 
    user_id: int, 
    role: str, 
    content: str
) -> Message:
    """
    ينشئ رسالة جديدة ويضيفها إلى الجلسة ليتم عمل commit لها لاحقًا.
    """
    db_message = Message(
        conversation_id=conversation_id,
        user_id=user_id,
        role=role,
        content=content
    )
    db.add(db_message)
    return db_message