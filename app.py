"""College Planner Flask app."""
import json
import os
from pathlib import Path

from flask import Flask, jsonify, request, send_from_directory

BASE = Path(__file__).parent
app = Flask(__name__)
app.config["MAX_CONTENT_LENGTH"] = 64 * 1024


@app.get("/")
def home():
    return send_from_directory(BASE, "index.html")


@app.post("/api/generate")
def generate():
    data = request.get_json(silent=True)
    if not isinstance(data, dict) or not isinstance(data.get("prompt"), str):
        return jsonify(error="A prompt is required."), 400
    prompt = data["prompt"].strip()
    if not prompt:
        return jsonify(error="A prompt is required."), 400
    if len(prompt) > 12_000:
        return jsonify(error="The prompt is too long."), 413

    api_key = os.environ.get("ANTHROPIC_API_KEY")
    if not api_key:
        return jsonify(error="Timetable generation is not configured."), 503

    import anthropic

    try:
        reply = anthropic.Anthropic(api_key=api_key).messages.create(
            model="claude-sonnet-5-6",
            max_tokens=4000,
            messages=[{"role": "user", "content": prompt}],
        )
    except anthropic.APIError:
        app.logger.exception("Anthropic timetable generation failed")
        return jsonify(error="The timetable provider could not complete the request."), 502

    text = "".join(b.text for b in reply.content if b.type == "text")
    start, end = text.find("{"), text.rfind("}") + 1
    if start < 0 or end <= start:
        return jsonify(error="The timetable provider returned an invalid response."), 502
    try:
        result = json.loads(text[start:end])
    except json.JSONDecodeError:
        return jsonify(error="The timetable provider returned an invalid response."), 502
    if not isinstance(result, dict) or not isinstance(result.get("items"), list):
        return jsonify(error="The timetable provider returned an invalid response."), 502
    return jsonify(result)


if __name__ == "__main__":
    app.run(host="127.0.0.1", port=5000)
