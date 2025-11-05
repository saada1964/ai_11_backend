# app/core/global_store.py

# هذا الملف يحتوي على القواميس التي يتم تحميلها عند بدء التشغيل
# وتعمل كذاكرة تخزين مؤقت سريعة للبيانات التي لا تتغير كثيرًا.

# قاموس لتخزين تكوينات النماذج المتاحة
# المفتاح: model_name (str), القيمة: نموذج Pydantic (LLMSettings)
AVAILABLE_LLMS = {}

# قاموس لتخزين النماذج حسب الدور
# المفتاح: role (str), القيمة: model_name (str)
MODELS_BY_ROLE = {}

# قاموس لتخزين تكوينات الأدوات المتاحة
# المفتاح: tool_name (str), القيمة: نموذج Pydantic (ToolSettings)
AVAILABLE_TOOLS = {}

### 2. `services/cache_manager.py` (ملف جديد)

