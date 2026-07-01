from flask import Flask, jsonify, request
from flask_limiter import Limiter
from flask_limiter.util import get_remote_address

from config import RATE_LIMIT_SUBMIT
from detection.llm_signal import analyze_llm_signal
from detection.stylometric_signal import analyze_stylometric_signal
from labels.transparency import generate_transparency_label
from scoring.confidence import compute_confidence
from storage.audit_log import get_log_entries, init_db, save_submission, submit_appeal

app = Flask(__name__)

limiter = Limiter(
    get_remote_address,
    app=app,
    default_limits=[],
    storage_uri="memory://",
)

init_db()


@app.route("/submit", methods=["POST"])
@limiter.limit(RATE_LIMIT_SUBMIT)
def submit():
    data = request.get_json(silent=True)
    if not data or "text" not in data or "creator_id" not in data:
        return jsonify({"error": "Request must include 'text' and 'creator_id' fields"}), 400

    text = data["text"].strip()
    creator_id = data["creator_id"]

    if not text:
        return jsonify({"error": "Text field cannot be empty"}), 400

    llm_result = analyze_llm_signal(text)
    stylo_result = analyze_stylometric_signal(text)

    llm_score = llm_result["ai_likelihood"]
    stylometric_score = stylo_result["ai_likelihood"]

    scoring = compute_confidence(llm_score, stylometric_score)
    label = generate_transparency_label(scoring["confidence"], scoring["attribution"])

    content_id = save_submission(
        creator_id=creator_id,
        text=text,
        attribution=scoring["attribution"],
        confidence=scoring["confidence"],
        llm_score=scoring["llm_score"],
        stylometric_score=scoring["stylometric_score"],
    )

    return jsonify(
        {
            "content_id": content_id,
            "attribution": scoring["attribution"],
            "confidence": scoring["confidence"],
            "label": label,
            "signals": {
                "llm_score": scoring["llm_score"],
                "stylometric_score": scoring["stylometric_score"],
                "llm_reasoning": llm_result.get("reasoning", ""),
                "stylometric_metrics": stylo_result.get("metrics", {}),
            },
            "status": "classified",
        }
    )


@app.route("/appeal", methods=["POST"])
def appeal():
    data = request.get_json(silent=True)
    if not data or "content_id" not in data or "creator_reasoning" not in data:
        return jsonify(
            {"error": "Request must include 'content_id' and 'creator_reasoning' fields"}
        ), 400

    result = submit_appeal(data["content_id"], data["creator_reasoning"])
    if not result:
        return jsonify({"error": "Content ID not found"}), 404

    return jsonify(
        {
            "message": "Appeal received and is under review.",
            "content_id": result["content_id"],
            "status": result["status"],
            "original_attribution": result["original_attribution"],
            "original_confidence": result["original_confidence"],
        }
    )


@app.route("/log", methods=["GET"])
def log():
    entries = get_log_entries()
    return jsonify({"entries": entries})


@app.route("/health", methods=["GET"])
def health():
    return jsonify({"status": "ok"})


if __name__ == "__main__":
    app.run(debug=True, port=5000)
