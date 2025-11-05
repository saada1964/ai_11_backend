# app/services/llm_client_sync.py

import os
import json
import httpx
from typing import Dict, Any, List

from config.logger import logger
# استيراد القواميس العالمية مباشرة
from core.global_store import AVAILABLE_LLMS

# ======================================================================
# عميل HTTP متزامن (يتم إنشاؤه مرة واحدة)
# ======================================================================
sync_http_client = httpx.Client(timeout=120)

# ======================================================================
# المعالجات المتزامنة (Sync Handlers)
# ======================================================================

def _handle_openai_compatible_sync(model_config: Dict[str, Any], messages: List[Dict[str, str]]) -> Dict[str, Any]:
    """
    المعالج المتزامن للواجهات المتوافقة مع OpenAI.
    """
    full_url = model_config.get("api_endpoint")
    if not full_url:
        raise ValueError(f"Config Error: 'api_endpoint' is missing for model '{model_config.get('name')}'.")

    api_key = model_config.get("api_key")
    headers = {"Authorization": f"Bearer {api_key}", "Content-Type": "application/json"}
    
    payload = {
        "model": model_config.get("name"),
        "messages": messages,
        "stream": False
    }
    
    # إضافة المحددات من التكوين
    parameters = model_config.get("parameters", {})
    if parameters:
        payload.update(parameters)

    response = sync_http_client.post(full_url, json=payload, headers=headers)
    response.raise_for_status()
    data = response.json()
    
    # إرجاع قاموس متوافق مع llm_client غير المتزامن
    return {
        "content": data["choices"][0]["message"]["content"],
        "input_tokens": data.get("usage", {}).get("prompt_tokens", 0),
        "output_tokens": data.get("usage", {}).get("completion_tokens", 0),
        "model": data.get("model", model_config.get("name"))
    }

# يمكنك إضافة معالجات متزامنة أخرى هنا (e.g., _handle_anthropic_sync)

# ======================================================================
# سجل المعالجات المتزامنة
# ======================================================================
SYNC_HANDLER_REGISTRY = {
    "openai": _handle_openai_compatible_sync,
    # "anthropic": _handle_anthropic_sync,
}

# ======================================================================
# الدالة الرئيسية (الواجهة العامة المتزامنة)
# ======================================================================

def get_sync_llm_response(model_name: str, prompt: str) -> str:
    """
    النسخة المتزامنة الكاملة. تجلب التكوين من الذاكرة المؤقتة وتستدعي النموذج.
    تُرجع محتوى الاستجابة فقط.
    """
    # 1. جلب تكوين النموذج من ذاكرة التخزين المؤقت
    model_schema = AVAILABLE_LLMS.get(model_name)
    if not model_schema:
        raise ValueError(f"Model '{model_name}' not found in cache.")
    
    # تحويل نموذج Pydantic إلى قاموس
    model_config = model_schema.model_dump()

    # 2. ابحث عن المعالج المناسب
    api_standard = model_config.get("api_standard")
    handler = SYNC_HANDLER_REGISTRY.get(api_standard)
    if not handler:
        raise NotImplementedError(f"No sync handler implemented for API standard: '{api_standard}'")

    # 3. قم بتنفيذ المعالج
    logger.info(f"--- [SYNC] Using handler for '{api_standard}' for model '{model_name}' ---")
    messages = [{"role": "user", "content": prompt}]
    
    try:
        response_dict = handler(model_config, messages)
        return response_dict.get("content", "")
    except httpx.HTTPStatusError as e:
        error_body = e.response.text
        logger.error(f"HTTP Error in SYNC LLM call: {e.response.status_code} - {error_body}")
        raise # أعد إطلاق الاستثناء ليتم التعامل معه في المهمة
    except Exception as e:
        logger.error(f"Generic Error in SYNC LLM call: {e}")
        raise