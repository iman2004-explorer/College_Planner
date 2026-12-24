"""College Planner: Flask server with SQLite storage."""
import json
import sqlite3
from contextlib import closing
from pathlib import Path

from flask import Flask, jsonify, request, send_from_directory

BASE = Path(__file__).parent
DB = BASE / "planner.db"
app = Flask(__name__)


def query(sql, args=()):
    with closing(sqlite3.connect(DB)) as con, con:
        return con.execute(sql, args).fetchall()


query("CREATE TABLE IF NOT EXISTS docs (id TEXT PRIMARY KEY, body TEXT NOT NULL)")


@app.get("/")
def home():
    return send_from_directory(BASE / "static", "index.html")


@app.get("/api/docs")
def list_docs():
    return jsonify([{"id": i, "data": json.loads(b)} for i, b in query("SELECT id, body FROM docs")])


@app.put("/api/docs/<doc_id>")
def save_doc(doc_id):
    query("INSERT OR REPLACE INTO docs VALUES (?, ?)", (doc_id, json.dumps(request.get_json())))
    return "", 204


@app.delete("/api/docs/<doc_id>")
def delete_doc(doc_id):
    query("DELETE FROM docs WHERE id = ?", (doc_id,))
    return "", 204


@app.post("/api/generate")
def generate():
    import anthropic  # needs the ANTHROPIC_API_KEY environment variable

    prompt = request.get_json()["prompt"]
    reply = anthropic.Anthropic().messages.create(
        model="claude-sonnet-5-6",
        max_tokens=8000,
        messages=[{"role": "user", "content": prompt}],
    )
    text = "".join(b.text for b in reply.content if b.type == "text")
    return jsonify(json.loads(text[text.find("{"): text.rfind("}") + 1]))


if __name__ == "__main__":
    app.run(host="127.0.0.1", port=5000)
