"""
BlueprintAI – Flask Application
=================================
Main application entry point.
Defines all routes: Landing Page, Chat API, Dashboard, Export, Settings.
"""
import os
import json
import logging
import uuid
from datetime import datetime
from flask import (
    Flask, render_template, request, jsonify,
    Response, session, send_file, abort
)
import io

# ── Path setup: add blueprintai/ root so that
#    "from config import Config" and "from modules.X import Y"
#    both resolve correctly regardless of cwd. ──────────────────
import sys
_ROOT = os.path.dirname(os.path.abspath(__file__))
if _ROOT not in sys.path:
    sys.path.insert(0, _ROOT)

from config import Config
from modules.agent import agent, PROMPT_CARDS
from modules.watsonx_client import watsonx
from modules.export import export_to_pdf, export_to_docx, export_chat_to_txt

# ── Logging ────────────────────────────────────────────────────
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
)
logger = logging.getLogger(__name__)

# ── Flask App ──────────────────────────────────────────────────
app = Flask(__name__)
app.secret_key = Config.SECRET_KEY
app.config["SESSION_TYPE"] = "filesystem"


# ═══════════════════════════════════════════════════════════════
# PAGE ROUTES
# ═══════════════════════════════════════════════════════════════

@app.route("/")
def landing():
    """Landing page."""
    return render_template("index.html", config=Config.to_dict())


@app.route("/chat")
def chat():
    """AI Chat page."""
    if "session_id" not in session:
        session["session_id"] = str(uuid.uuid4())
    if "conversations" not in session:
        session["conversations"] = []
    return render_template(
        "chat.html",
        config=Config.to_dict(),
        prompt_cards=PROMPT_CARDS,
    )


@app.route("/dashboard")
def dashboard():
    """Startup Dashboard page."""
    return render_template("dashboard.html", config=Config.to_dict())


# ═══════════════════════════════════════════════════════════════
# API ROUTES
# ═══════════════════════════════════════════════════════════════

@app.route("/api/chat", methods=["POST"])
def api_chat():
    """
    Non-streaming chat endpoint.
    Returns complete AI response as JSON { "response": "...", "model": "...", "timestamp": "..." }.
    On failure returns { "error": "<human-readable message>" } with HTTP 4xx/5xx.
    """
    data = request.get_json(silent=True) or {}
    user_message = data.get("message", "").strip()
    conversation_history = data.get("history", [])

    if not user_message:
        return jsonify({"error": "Message is required"}), 400

    try:
        response_text = agent.process_message_sync(user_message, conversation_history)
        return jsonify({
            "response": response_text,
            "model": Config.GRANITE_MODEL_ID,
            "timestamp": datetime.now().isoformat(),
        })
    except RuntimeError as e:
        # Classified error from watsonx_client (auth failure, bad key, etc.)
        logger.error("Chat RuntimeError: %s", e)
        return jsonify({"error": str(e)}), 502
    except Exception as e:
        logger.error("Chat unexpected error: %s", e, exc_info=True)
        return jsonify({"error": f"Unexpected server error: {e}"}), 500


@app.route("/api/chat/stream", methods=["POST"])
def api_chat_stream():
    """
    Streaming chat endpoint using Server-Sent Events.
    Each yielded event is: data: {"chunk": "<text>"}\n\n
    Completion:          data: {"done": true}\n\n
    Error:               data: {"error": "<message>"}\n\n
    """
    data = request.get_json(silent=True) or {}
    user_message = data.get("message", "").strip()
    conversation_history = data.get("history", [])

    if not user_message:
        return jsonify({"error": "Message is required"}), 400

    def generate():
        try:
            for chunk in agent.process_message(user_message, conversation_history):
                if chunk:
                    yield f"data: {json.dumps({'chunk': chunk})}\n\n"
            yield f"data: {json.dumps({'done': True})}\n\n"
        except RuntimeError as e:
            # Classified error (auth failure, rate limit, network, etc.)
            logger.error("Stream RuntimeError: %s", e)
            yield f"data: {json.dumps({'error': str(e)})}\n\n"
        except Exception as e:
            logger.error("Stream unexpected error: %s", e, exc_info=True)
            yield f"data: {json.dumps({'error': f'Unexpected server error: {e}'})}\n\n"

    return Response(
        generate(),
        mimetype="text/event-stream",
        headers={
            "Cache-Control": "no-cache",
            "X-Accel-Buffering": "no",
            "Connection": "keep-alive",
        },
    )


@app.route("/api/dashboard/metadata", methods=["POST"])
def api_dashboard_metadata():
    """
    Extract structured JSON metadata from a startup idea for dashboard visualisation.
    Returns { "metadata": {...} } or { "error": "..." }.
    """
    data = request.get_json(silent=True) or {}
    idea = data.get("idea", "").strip()

    if not idea:
        return jsonify({"error": "Startup idea is required"}), 400

    try:
        metadata = agent.extract_startup_metadata(idea)
        return jsonify({"metadata": metadata})
    except RuntimeError as e:
        logger.error("Metadata RuntimeError: %s", e)
        return jsonify({"error": str(e)}), 502
    except Exception as e:
        logger.error("Metadata unexpected error: %s", e, exc_info=True)
        return jsonify({"error": f"Unexpected server error: {e}"}), 500


@app.route("/api/blueprint/generate", methods=["POST"])
def api_generate_blueprint():
    """
    Streaming SSE endpoint for full 22-module startup blueprint generation.
    """
    data = request.get_json(silent=True) or {}
    idea = data.get("idea", "").strip()

    if not idea:
        return jsonify({"error": "Startup idea is required"}), 400

    def generate():
        try:
            for chunk in agent.generate_full_blueprint(idea):
                if chunk:
                    yield f"data: {json.dumps({'chunk': chunk})}\n\n"
            yield f"data: {json.dumps({'done': True})}\n\n"
        except RuntimeError as e:
            logger.error("Blueprint RuntimeError: %s", e)
            yield f"data: {json.dumps({'error': str(e)})}\n\n"
        except Exception as e:
            logger.error("Blueprint unexpected error: %s", e, exc_info=True)
            yield f"data: {json.dumps({'error': f'Unexpected server error: {e}'})}\n\n"

    return Response(
        generate(),
        mimetype="text/event-stream",
        headers={"Cache-Control": "no-cache", "X-Accel-Buffering": "no", "Connection": "keep-alive"},
    )


@app.route("/api/prompt-cards", methods=["GET"])
def api_prompt_cards():
    """Return all prompt cards for the chat UI."""
    return jsonify({"prompt_cards": PROMPT_CARDS})


@app.route("/api/status", methods=["GET"])
def api_status():
    """
    Health check — returns connection status and config.
    Does NOT perform a live model ping (use /api/health for that).
    """
    model_info = watsonx.get_model_info()
    config_errors = Config.validate()
    return jsonify({
        "status": "ok",
        "watsonx_connected": watsonx.is_connected(),
        "credentials_valid": len(config_errors) == 0,
        "credentials_errors": config_errors,
        "model_info": model_info,
        "app_config": Config.to_dict(),
        "timestamp": datetime.now().isoformat(),
    })


@app.route("/api/health", methods=["GET"])
def api_health():
    """
    Live health check — performs a minimal 1-token ping to IBM watsonx.ai.
    Use this to verify credentials are working end-to-end.
    May take 1-3 seconds.
    """
    result = watsonx.health_check()
    status_code = 200 if result["connected"] else 503
    return jsonify(result), status_code


# ═══════════════════════════════════════════════════════════════
# EXPORT ROUTES
# ═══════════════════════════════════════════════════════════════

@app.route("/api/export/pdf", methods=["POST"])
def export_pdf():
    """Export content to PDF."""
    data = request.get_json(silent=True) or {}
    content = data.get("content", "")
    title = data.get("title", "Startup Blueprint")

    if not content:
        return jsonify({"error": "Content is required"}), 400

    pdf_bytes = export_to_pdf(content, title)
    if pdf_bytes is None:
        return jsonify({
            "error": "PDF export requires reportlab. Run: pip install reportlab"
        }), 500

    return send_file(
        io.BytesIO(pdf_bytes),
        mimetype="application/pdf",
        as_attachment=True,
        download_name=f"blueprint_{datetime.now().strftime('%Y%m%d_%H%M%S')}.pdf",
    )


@app.route("/api/export/docx", methods=["POST"])
def export_docx():
    """Export content to DOCX."""
    data = request.get_json(silent=True) or {}
    content = data.get("content", "")
    title = data.get("title", "Startup Blueprint")

    if not content:
        return jsonify({"error": "Content is required"}), 400

    docx_bytes = export_to_docx(content, title)
    if docx_bytes is None:
        return jsonify({
            "error": "DOCX export requires python-docx. Run: pip install python-docx"
        }), 500

    return send_file(
        io.BytesIO(docx_bytes),
        mimetype="application/vnd.openxmlformats-officedocument.wordprocessingml.document",
        as_attachment=True,
        download_name=f"blueprint_{datetime.now().strftime('%Y%m%d_%H%M%S')}.docx",
    )


@app.route("/api/export/chat", methods=["POST"])
def export_chat():
    """Export chat history to TXT."""
    data = request.get_json(silent=True) or {}
    messages = data.get("messages", [])

    txt_bytes = export_chat_to_txt(messages)
    return send_file(
        io.BytesIO(txt_bytes),
        mimetype="text/plain",
        as_attachment=True,
        download_name=f"chat_history_{datetime.now().strftime('%Y%m%d_%H%M%S')}.txt",
    )


# ═══════════════════════════════════════════════════════════════
# ERROR HANDLERS
# ═══════════════════════════════════════════════════════════════

@app.errorhandler(404)
def not_found(e):
    return render_template("index.html", config=Config.to_dict()), 404


@app.errorhandler(500)
def server_error(e):
    return jsonify({"error": "Internal server error"}), 500


# ═══════════════════════════════════════════════════════════════
# ENTRYPOINT
# ═══════════════════════════════════════════════════════════════

if __name__ == "__main__":
    os.makedirs(Config.EXPORT_DIR, exist_ok=True)

    # ── Startup diagnostics ────────────────────────────────────
    logger.info("=" * 60)
    logger.info("🚀 BlueprintAI starting on port %d", Config.PORT)
    logger.info("🤖 Model  : %s", Config.GRANITE_MODEL_ID)
    logger.info("🌐 URL    : %s", Config.IBM_WATSONX_URL)

    config_errors = Config.validate()
    if config_errors:
        for err in config_errors:
            logger.warning("⚠️  CONFIG: %s", err)
        logger.warning(
            "⚠️  IBM credentials incomplete — "
            "requests will fail until .env is configured correctly."
        )
    else:
        logger.info(
            "✅ IBM credentials loaded — project %s…",
            Config.IBM_PROJECT_ID[:8] if Config.IBM_PROJECT_ID else "(none)",
        )

    logger.info("🔗 watsonx connected : %s", watsonx.is_connected())
    if not watsonx.is_connected() and watsonx._credentials_error:
        logger.error("   Reason: %s", watsonx._credentials_error)
    logger.info("=" * 60)

    app.run(
        host="0.0.0.0",
        port=Config.PORT,
        debug=Config.DEBUG,
        threaded=True,
    )
