# app/core/llm_client.py (أو services/llm_client.py)

import json
import os
from typing import Dict, Any, List
from openai import AsyncOpenAI
# from anthropic import AsyncAnthropic # يمكنك إضافتها لاحقًا
import groq
import httpx

from config.logger import logger
# لا حاجة لاستيراد settings هنا بعد الآن

# ======================================================================
# تعريف كلاسات المعالجات (Handlers)
# ======================================================================
class BaseLLMHandler:
    async def generate(self, model_name: str, messages: List[Dict[str, str]], **kwargs) -> Dict[str, Any]:
        raise NotImplementedError
    
    async def stream(self, model_name: str, messages: List[Dict[str, str]], **kwargs):
        raise NotImplementedError

class OpenAICompatibleHandler(BaseLLMHandler):
    """
    معالج عام للواجهات المتوافقة مع OpenAI (OpenAI, Groq, DeepSeek, etc.).
    يتم إنشاء العميل لكل طلب لضمان استخدام base_url الصحيح.
    """
    async def _get_client(self, api_key: str, base_url: str | None):
        return AsyncOpenAI(api_key=api_key, base_url=base_url)

    async def generate(self, model_name: str, messages: List[Dict[str, str]], api_key: str, base_url: str | None, **kwargs) -> Dict[str, Any]:
        client = await self._get_client(api_key, base_url)
        response = await client.chat.completions.create(
            model=model_name,
            messages=messages,
            **kwargs
        )
        return {
            "content": response.choices[0].message.content,
            "input_tokens": response.usage.prompt_tokens,
            "output_tokens": response.usage.completion_tokens,
            "model": response.model
        }

    async def stream(self, model_name: str, messages: List[Dict[str, str]], api_key: str, base_url: str | None, **kwargs):
        client = await self._get_client(api_key, base_url)
        stream = await client.chat.completions.create(
            model=model_name,
            messages=messages,
            stream=True,
            **kwargs
        )
        async for chunk in stream:
            content = chunk.choices[0].delta.content
            if content:
                yield content

# يمكنك إضافة AnthropicHandler هنا بنفس الطريقة

# ======================================================================
# العميل الرئيسي (LLMClient)
# ======================================================================
class LLMClient:
    def __init__(self):
        # نقوم بتخزين نسخ من كلاسات المعالجات، وليس نسخًا مهيأة
        self.handler_classes = {
            "openai": OpenAICompatibleHandler,
            # "anthropic": AnthropicHandler,
        }
        # نقوم بتخزين نسخ مهيأة للمعاودة استخدامها إذا لم يتغير المفتاح
        self._handler_instances = {}
        logger.info("LLMClient initialized with handler classes.")

    def _get_handler(self, api_standard: str) -> BaseLLMHandler:
        """
        يجلب أو ينشئ نسخة من المعالج المطلوب.
        """
        handler_class = self.handler_classes.get(api_standard)
        if not handler_class:
            raise ValueError(f"No handler class available for API standard: {api_standard}")
        
        # تحقق مما إذا كان لدينا نسخة مخزنة مؤقتًا
        if api_standard not in self._handler_instances:
            self._handler_instances[api_standard] = handler_class()
        
        return self._handler_instances[api_standard]

    async def call_model(self, model_config: Dict[str, Any], messages: List[Dict[str, str]]) -> Dict[str, Any]:
        """
        يستدعي النموذج باستخدام التكوين الديناميكي.
        """
        api_standard = model_config.get("api_standard")
        handler = self._get_handler(api_standard)
        
        # استخراج المحددات من التكوين
        kwargs = {
            "api_key": model_config.get("api_key"),
            "base_url": model_config.get("api_endpoint"),
            "temperature": model_config.get("parameters", {}).get("temperature"),
            "max_tokens": model_config.get("parameters", {}).get("max_tokens"),
        }
        
        return await handler.generate(model_config["name"], messages, **kwargs)

    async def stream_model(self, model_config: Dict[str, Any], messages: List[Dict[str, str]]):
        """
        يبث الاستجابة من النموذج.
        """
        api_standard = model_config.get("api_standard")
        handler = self._get_handler(api_standard)
        
        kwargs = {
            "api_key": model_config.get("api_key"),
            "base_url": model_config.get("api_endpoint"),
            "temperature": model_config.get("parameters", {}).get("temperature"),
            "max_tokens": model_config.get("parameters", {}).get("max_tokens"),
        }
        
        async for chunk in handler.stream(model_config["name"], messages, **kwargs):
            yield chunk

# إنشاء نسخة عالمية واحدة
llm_client = LLMClient()