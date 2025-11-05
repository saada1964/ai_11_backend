from fastapi import APIRouter, Depends, HTTPException, BackgroundTasks, status
from fastapi.responses import StreamingResponse
from sqlalchemy.ext.asyncio import AsyncSession
from typing import Generator, Optional
import json
import asyncio
from datetime import datetime
from database.database import get_db
from core.orchestrator import orchestrator
from schemas.schemas import AgentRequest
from config.logger import logger
# استيراد الاعتماديات، Schemas، والمنسق
from api.dependencies import get_db, get_current_active_user
from models.models import User

router = APIRouter()


@router.post("/invoke")
async def invoke_agent(
    request: AgentRequest,
    background_tasks: BackgroundTasks,
    db: AsyncSession = Depends(get_db)
):
    """Standard non-streaming agent invocation"""
    try:
        logger.info(f"Processing agent request: {request.query[:100]}...")
        
        # Process the request
        result = await orchestrator.process_request(db, request)
        
        return {
            "response": result["response"],
            "conversation_id": result["conversation_id"],
            "intent": result["intent"],
            "tokens_used": result.get("tokens_used", 0),
            "cost_usd": result.get("cost_usd", 0.0),
            "plan_description": result.get("plan_description", "")
        }
        
    except Exception as e:
        logger.error(f"Agent invocation error: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/invoke-stream", response_class=StreamingResponse)
async def invoke_agent_stream(
    request: AgentRequest,
    current_user: User = Depends(get_current_active_user),
    db: AsyncSession = Depends(get_db)
):
    """
    نقطة النهاية الرئيسية لاستدعاء الوكيل مع بث مباشر للاستجابة.
    """
    try:
        # 1. إنشاء المولد من المنسق
        # المنسق الآن هو المسؤول عن كامل دورة حياة الطلب والبث
        stream_generator = orchestrator.stream_response(
            db=db,
            user_id=current_user.id,
            conversation_id=request.conversation_id, # يجب التأكد من أن هذا يتم إنشاؤه إذا كان None
            user_query=request.query
        )
        
        # 2. إرجاع استجابة متدفقة مباشرة
        # لا حاجة لـ BackgroundTasks أو دوال داخلية
        # يمكن إضافة الترويسات هنا إذا أردنا إرسال بيانات وصفية
        return StreamingResponse(stream_generator, media_type="text/event-stream")

    except Exception as e:
        # إذا حدث أي خطأ أثناء الإعداد (قبل بدء البث)، أثر استثناءً
        import traceback
        traceback.print_exc()
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"An unexpected error occurred: {e}"
        )

@router.get("/conversations/{conversation_id}")
async def get_conversation(
    conversation_id: int,
    limit: int = 50,
    offset: int = 0,
    db: AsyncSession = Depends(get_db)
):
    """Get conversation messages"""
    try:
        from sqlalchemy import text
        
        # Get conversation info
        conv_result = await db.execute(
            text("""
                SELECT c.*, u.username 
                FROM conversations c 
                JOIN users u ON c.user_id = u.id 
                WHERE c.id = :conversation_id
            """),
            {"conversation_id": conversation_id}
        )
        
        conversation = conv_result.fetchone()
        if not conversation:
            raise HTTPException(status_code=404, detail="Conversation not found")
        
        # Get messages
        msg_result = await db.execute(
            text("""
                SELECT role, content, tokens_used, cost_usd, created_at
                FROM messages 
                WHERE conversation_id = :conversation_id 
                ORDER BY created_at DESC 
                LIMIT :limit OFFSET :offset
            """),
            {"conversation_id": conversation_id, "limit": limit, "offset": offset}
        )
        
        messages = []
        for row in msg_result.fetchall():
            messages.append({
                "role": row[0],
                "content": row[1],
                "tokens_used": row[2],
                "cost_usd": float(row[3]) if row[3] else 0.0,
                "created_at": row[4].isoformat() if row[4] else None
            })
        
        # Reverse to get chronological order
        messages.reverse()
        
        return {
            "conversation": {
                "id": conversation[0],
                "user_id": conversation[1],
                "username": conversation[6],
                "title": conversation[2],
                "summary": conversation[3],
                "total_messages": conversation[4],
                "created_at": conversation[5].isoformat() if conversation[5] else None,
                "updated_at": conversation[7].isoformat() if conversation[7] else None
            },
            "messages": messages,
            "has_more": len(messages) == limit
        }
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Get conversation error: {e}")
        raise HTTPException(status_code=500, detail=str(e))