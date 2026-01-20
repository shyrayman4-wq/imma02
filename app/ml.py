
import os
from google import genai
from google.genai.types import HttpOptions
from dotenv import load_dotenv
BASE_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))
# تحميل .env بشكل صريح من جذر المشروع
load_dotenv(os.path.join(BASE_DIR, '.env'))

#

class GeminiHandler:
    def __init__(self):
        api_key = os.getenv("GEMINI_API_KEY")
        self.last_error = None
        self.can_generate = False
        if not api_key:
            print("خطأ: لم يتم العثور على المفتاح في ملف .env")
        try:
            # إنشاء عميل SDK بالإصدار v1
            if api_key:
                self.client = genai.Client(api_key=api_key, http_options=HttpOptions(api_version="v1"))
                self.model_name = "gemini-2.5-flash"
            else:
                print("Error: API Key is missing or empty!")
                self.client = None
                self.model_name = None
        except Exception as e:
            print(f"Error configuring Gemini client: {e}")
            self.client = None
            self.last_error = str(e)

    def get_response(self, user_input, history=""):
        prompt = f"""
        أنتِ 'إيما'، رفيقة ذكية ودافئة تدعم الصحة النفسية.
        استخدمي أسلوب الاستماع النشط وقدمي حلولاً عملية وشمولية.
        تاريخ المحادثة: {history}
        المستخدم يقول: {user_input}
        إيما:"""
        try:
            if not self.client or not self.model_name:
                return "أنا هنا معك. أخبرني أكثر عمّا تشعر به لنجد خطوة عملية الآن."
            response = self.client.models.generate_content(
                model=self.model_name,
                contents=prompt
            )
            self.can_generate = True
            return getattr(response, "text", None) or "أنا هنا لأساعدك، فلنبدأ بخطوة بسيطة تناسب وضعك."
        except Exception as e:
            self.last_error = str(e)
            self.can_generate = False
            return "أنا هنا لأساعدك الآن. لنفهم شعورك ونضع خطوة بسيطة تناسبك."
    
    def status(self):
        return {
            "has_key": bool(os.getenv("GEMINI_API_KEY")),
            "model_ready": self.client is not None,
            "can_generate": self.can_generate,
            "last_error": self.last_error
        }

class AdvancedSentimentAnalyzer:
    def __init__(self):
        self.gemini = GeminiHandler()

    def analyze(self, text, context=None):
        history_lines = []
        if isinstance(context, list):
            for item in context:
                role = ""
                content = ""
                try:
                    role = str(item.get("role", "")).strip()
                    content = str(item.get("content", "")).strip()
                except Exception:
                    pass
                if content:
                    if role:
                        history_lines.append(f"{role}: {content}")
                    else:
                        history_lines.append(content)
        history = "\n".join(history_lines)
        r = self.gemini.get_response(text, history=history)
        return r
# Initialize
