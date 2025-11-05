# app/crud/crud_user.py
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, update
from typing import Dict, Any

from models.models import User

async def get_user_by_id(db: AsyncSession, user_id: int) -> User | None:
    """يجلب مستخدمًا عن طريق الـ ID."""
    return await db.get(User, user_id)

async def get_user_by_username(db: AsyncSession, username: str) -> User | None:
    """يجلب مستخدمًا عن طريق اسم المستخدم."""
    result = await db.execute(select(User).filter(User.username == username))
    return result.scalars().first()

async def get_user_profile(db: AsyncSession, user_id: int) -> dict:
    """يجلب ملف تعريف الذاكرة للمستخدم من قاعدة البيانات."""
    user = await db.get(User, user_id)
    # تأكد من إرجاع قاموس فارغ إذا كان المستخدم غير موجود أو الملف الشخصي فارغ
    return user.memory_profile if user and user.memory_profile else {}

async def update_user_profile(db: AsyncSession, user_id: int, new_profile_data: Dict[str, Any]):
    """
    يستبدل ملف تعريف ذاكرة المستخدم بالكامل.
    يضيف الكائن إلى الجلسة ليتم عمل commit له لاحقًا.
    """
    user = await db.get(User, user_id)
    if user:
        user.memory_profile = new_profile_data
        db.add(user)
        # لا يوجد commit هنا، سيتم التعامل معه في نهاية الطلب