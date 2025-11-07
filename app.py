# backend/app.py (Definitive Final Verified Version)
from flask import Flask, jsonify, request
from flask_cors import CORS
from dotenv import load_dotenv
from virtual_sensor import VirtualSensor
from triage_engine import TriageEngine

load_dotenv()

app = Flask(__name__)
CORS(app)
sensor = VirtualSensor()
engine = TriageEngine()


@app.route('/api/vitals', methods=['GET'])
def get_vitals():
    """
    This endpoint now ONLY provides sensor and triage data.
    It is fast, efficient, and does NOT call the AI.
    """
    vitals_data = sensor.get_vitals()
    triage_class, reasons = engine.classify(vitals_data)

    response = {
        "vitals": vitals_data,
        "triage": {"class": triage_class, "reasons": reasons},
    }
    return jsonify(response)


@app.route('/api/get_summary', methods=['POST'])
def get_summary():
    """
    NEW ENDPOINT: Called only ONCE at the end of an assessment to get the AI summary.
    """
    data = request.json
    vitals = data.get('vitals')
    triage_class = data.get('triage_class')

    if not all([vitals, triage_class]):
        return jsonify({"status": "error", "message": "Missing data for summary"}), 400

    ai_summary = engine.get_llm_summary(vitals, triage_class)
    return jsonify({"status": "success", "ai_summary": ai_summary})


@app.route('/api/explain_vital', methods=['POST'])
def explain_vital():
    """Provides a detailed AI explanation for a specific vital sign on demand."""
    data = request.json
    vital_label = data.get('label')
    current_value = data.get('currentValue')
    history = data.get('history')

    if not all([vital_label, current_value is not None, history]):
        return jsonify({"status": "error", "message": "Missing data for explanation"}), 400

    explanation = engine.get_detailed_explanation(vital_label, current_value, history)
    return jsonify({"status": "success", "explanation": explanation})


@app.route('/api/set_mode', methods=['POST'])
def set_mode():
    mode = request.json.get('mode')
    if mode:
        sensor.set_mode(mode)
        return jsonify({"status": "success", "mode": mode})
    return jsonify({"status": "error", "message": "Mode not provided"}), 400


@app.route('/api/set_profile', methods=['POST'])
def set_profile():
    profile = request.json.get('profile')
    if profile:
        sensor.set_profile(profile)
        return jsonify({"status": "success", "profile": profile})
    return jsonify({"status": "error", "message": "Profile not provided"}), 400


if __name__ == '__main__':
    app.run(debug=True, port=5000)