
from flask import Blueprint, render_template, request, jsonify
import os
from . import services
from . import ml # استيراد ملف الذكاء الاصطناعي الجديد

bp = Blueprint('main', __name__)
def get_analyzer():
    try:
        return ml.AdvancedSentimentAnalyzer()
    except Exception:
        class Fallback:
            def analyze(self, text, context=None):
                return "أنا هنا لأدعمك. فلنحدد شعورك ونقترح خطوة عملية مناسبة."
        return Fallback()

@bp.route('/')
def index():
    return render_template('index.html')

@bp.route('/health', methods=['GET'])
def health():
    return jsonify({"status": "ok"})

@bp.route('/status', methods=['GET'])
def status():
    try:
        gh = ml.GeminiHandler()
        return jsonify({"status": "ok", "gemini": gh.status()})
    except Exception:
        return jsonify({"status": "ok", "gemini": {"has_key": False, "model_ready": False}})

@bp.route('/chat', methods=['POST'])
def chat():
    data = request.get_json(silent=True) or {}
    user_text = data.get('message', '')
    context = data.get('context', [])

    if not user_text:
        return jsonify({"status": "error", "message": "الرسالة فارغة"}), 400

    try:
        response_text = get_analyzer().analyze(user_text, context)
        
        entry = services.save_interaction(user_text, response_text, None)
        
        return jsonify({
            "status": "success",
            "response": response_text,
            "interaction_id": entry.get("id")
        })
    except Exception as e:
        print(f"Error during chat processing: {e}")
        return jsonify({
            "status": "error", 
            "message": "عذراً، حدث خطأ في معالجة طلبك"
        }), 500

@bp.route('/rate_interaction', methods=['POST'])
def rate_interaction():
    data = request.get_json() or {}
    interaction_id = data.get('interaction_id')
    rating = data.get('rating')
    user_id = data.get('user_id')
    if not interaction_id or rating is None:
        return jsonify({"status": "error", "message": "بيانات ناقصة"}), 400
    ok = services.rate_interaction(interaction_id, int(rating), user_id)
    if not ok:
        return jsonify({"status": "error", "message": "تعذر تقييم المحادثة"}), 404
    return jsonify({"status": "ok"})

@bp.route('/user/data', methods=['GET'])
def user_data():
    user_id = request.args.get('user_id') or 'guest'
    users = services.load_users()
    user = users.get(user_id) or {
        "id": user_id,
        "username": "ضيف",
        "streak": 0,
        "badges": [],
        "achievements": [],
        "progress": {}
    }
    user, _ = services.daily_checkin(user)
    user = services.award_badges_for_user(user)
    users[user_id] = user
    services.save_users(users)
    return jsonify({"status": "ok", "user": user})

@bp.route('/progress', methods=['GET'])
def progress():
    records = services.load_json_file(services.PROGRESS_PATH, [])
    return jsonify({"records": records})

@bp.route('/exercises', methods=['GET'])
def exercises():
    items = services.load_exercises_file()
    return jsonify({"exercises": items})

@bp.route('/resources', methods=['GET'])
def resources():
    return jsonify({})

@bp.route('/transmute', methods=['POST'])
def transmute():
    data = request.get_json() or {}
    worry = data.get('worry', '')
    insight = "كل نهاية هي بداية جديدة. أنت أقوى مما تظن." if not worry else "أدركت الفكرة وأعدت تشكيلها بما يخدمك."
    return jsonify({"insight": insight})
