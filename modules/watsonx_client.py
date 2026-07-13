"""
BlueprintAI – IBM watsonx.ai Client
=====================================
Production client for IBM watsonx.ai Granite model inference.

SDK version compatibility:
  ibm-watsonx-ai >= 1.5.x  →  uses ModelInference.chat() / chat_stream()
  ibm-watsonx-ai == 1.1.x  →  uses ModelInference.generate_text() / generate_text_stream()

The correct API is detected automatically at startup.
"""
import os
import sys
import time
import logging
from typing import Generator, Optional

# Ensure the project root (blueprintai/) is on sys.path so
# "from config import Config" resolves from any working directory.
_HERE = os.path.dirname(os.path.abspath(__file__))
_ROOT = os.path.dirname(_HERE)
if _ROOT not in sys.path:
    sys.path.insert(0, _ROOT)

from ibm_watsonx_ai import Credentials
from ibm_watsonx_ai.foundation_models import ModelInference
from ibm_watsonx_ai.metanames import GenTextParamsMetaNames as GenParams

# ── SDK version detection ─────────────────────────────────────────────
try:
    import ibm_watsonx_ai as _sdk
    _SDK_VERSION: str = getattr(_sdk, "__version__", "0.0.0")
except Exception:
    _SDK_VERSION = "0.0.0"

# Chat API exists in >= 1.3.x; text/generation API is available in all versions.
_HAS_CHAT_API: bool = hasattr(ModelInference, "chat")
_HAS_CHAT_STREAM: bool = hasattr(ModelInference, "chat_stream")

# Chat param names (only relevant when _HAS_CHAT_API is True)
try:
    from ibm_watsonx_ai.metanames import GenTextChatParamsMetaNames as _CP
    _CHAT_MAX_TOKENS  = _CP.MAX_TOKENS
    _CHAT_TEMPERATURE = _CP.TEMPERATURE
    _CHAT_TOP_P       = _CP.TOP_P
except (ImportError, AttributeError):
    _CHAT_MAX_TOKENS  = "max_tokens"
    _CHAT_TEMPERATURE = "temperature"
    _CHAT_TOP_P       = "top_p"

from config import Config

logger = logging.getLogger(__name__)
logger.info(
    "📦 ibm-watsonx-ai %s — chat_api=%s  chat_stream=%s",
    _SDK_VERSION, _HAS_CHAT_API, _HAS_CHAT_STREAM,
)


# ── Human-readable error classification ──────────────────────────────
def _classify_error(exc: Exception) -> str:
    """Convert an SDK exception into a clear, user-facing error message."""
    msg = str(exc).lower()
    if "401" in msg or "unauthorized" in msg or "invalid api key" in msg or "apikey" in msg:
        return (
            "IBM Authentication failed (401). "
            "Your IBM_API_KEY is invalid or has expired. "
            "Regenerate it at https://cloud.ibm.com/iam/apikeys"
        )
    if "403" in msg or "forbidden" in msg or "permission" in msg:
        return (
            "IBM Permission denied (403). "
            "Your API key does not have access to watsonx.ai or the project. "
            "Check IBM_PROJECT_ID and IAM permissions."
        )
    if "404" in msg or ("model" in msg and "not" in msg and "support" in msg):
        return (
            f"Granite model not found (404). "
            f"'{Config.GRANITE_MODEL_ID}' is not available for this project/region. "
            f"Check GRANITE_MODEL_ID in .env."
        )
    if "project" in msg and ("not found" in msg or "invalid" in msg):
        return (
            "IBM Project not found. "
            "IBM_PROJECT_ID is incorrect or you lack access."
        )
    if "timeout" in msg or "timed out" in msg:
        return (
            "Request timed out. IBM watsonx.ai did not respond in time. "
            "Try again or check your network."
        )
    if "connection" in msg or "network" in msg or "socket" in msg or "ssl" in msg:
        return (
            f"Network error connecting to IBM watsonx.ai ({Config.IBM_WATSONX_URL}). "
            "Check your internet connection."
        )
    if "503" in msg or "502" in msg or "service unavailable" in msg:
        return "IBM watsonx.ai is temporarily unavailable. Try again in a moment."
    if "429" in msg or "rate limit" in msg:
        return "IBM watsonx.ai rate limit exceeded. Wait a moment and try again."
    return f"IBM watsonx.ai error: {exc}"


# ═══════════════════════════════════════════════════════════════════════
class WatsonxClient:
    """
    IBM watsonx.ai client — works with ibm-watsonx-ai 1.1.x AND 1.5.x.

    API selection (automatic):
      SDK >= 1.3  →  ModelInference.chat() / chat_stream()       ← preferred
      SDK 1.1.x   →  ModelInference.generate_text() / generate_text_stream()
    """

    def __init__(self):
        self._model: Optional[ModelInference] = None
        self._credentials_error: Optional[str] = None
        # Per-instance capability flags (instance may differ from class if
        # the SDK is patched or mocked in tests)
        self._has_chat: bool = _HAS_CHAT_API
        self._has_chat_stream: bool = _HAS_CHAT_STREAM
        self._connect()

    # ── Connection ───────────────────────────────────────────────────

    def _connect(self):
        """
        Initialise ModelInference. Stores any error in _credentials_error
        so callers receive a real message instead of a silent failure.
        """
        config_errors = Config.validate()
        if config_errors:
            self._credentials_error = " | ".join(config_errors)
            logger.error(
                "❌ Credential validation failed:\n  %s",
                "\n  ".join(config_errors),
            )
            return

        try:
            logger.info(
                "🔌 Connecting to watsonx.ai  model=%s  project=%s",
                Config.GRANITE_MODEL_ID,
                Config.IBM_PROJECT_ID[:8] + "…",
            )
            credentials = Credentials(
                url=Config.IBM_WATSONX_URL,
                api_key=Config.IBM_API_KEY,
            )
            # Do NOT pass params in the constructor — param keys differ
            # between the text/generation and text/chat APIs.
            self._model = ModelInference(
                model_id=Config.GRANITE_MODEL_ID,
                credentials=credentials,
                project_id=Config.IBM_PROJECT_ID,
            )
            logger.info(
                "✅ watsonx.ai ready — model=%s  api=%s",
                Config.GRANITE_MODEL_ID,
                "chat" if self._has_chat else "generate_text",
            )
        except Exception as exc:
            self._credentials_error = _classify_error(exc)
            logger.error("❌ Connection failed: %s", exc, exc_info=True)
            self._model = None

    def reconnect(self):
        """Force a fresh connection (call after updating .env credentials)."""
        self._model = None
        self._credentials_error = None
        self._connect()

    def is_connected(self) -> bool:
        return self._model is not None

    # ── Health check ─────────────────────────────────────────────────

    def health_check(self) -> dict:
        """Perform a live 1-token ping. Returns latency and connection status."""
        if not self.is_connected():
            return {
                "connected": False,
                "model_id": Config.GRANITE_MODEL_ID,
                "sdk_version": _SDK_VERSION,
                "latency_ms": None,
                "error": self._credentials_error or "Not initialised",
            }
        start = time.time()
        try:
            if self._has_chat:
                self._model.chat(
                    messages=[{"role": "user", "content": "ping"}],
                    params={_CHAT_MAX_TOKENS: 1},
                )
            else:
                self._model.generate_text(
                    prompt=self._build_prompt("ping"),
                    params={GenParams.MAX_NEW_TOKENS: 1},
                )
            latency = round((time.time() - start) * 1000)
            logger.info("✅ Health check OK — %d ms", latency)
            return {
                "connected": True,
                "model_id": Config.GRANITE_MODEL_ID,
                "sdk_version": _SDK_VERSION,
                "latency_ms": latency,
                "error": None,
            }
        except Exception as exc:
            latency = round((time.time() - start) * 1000)
            err = _classify_error(exc)
            logger.error("❌ Health check failed: %s", exc)
            return {
                "connected": False,
                "model_id": Config.GRANITE_MODEL_ID,
                "sdk_version": _SDK_VERSION,
                "latency_ms": latency,
                "error": err,
            }

    # ── Prompt / message builders ─────────────────────────────────────

    def _build_messages(self, user_message: str, system_prompt: str = "") -> list:
        """Messages list for the Chat API (/ml/v1/text/chat)."""
        msgs = []
        if system_prompt:
            msgs.append({"role": "system", "content": system_prompt.strip()})
        msgs.append({"role": "user", "content": user_message.strip()})
        return msgs

    def _build_prompt(self, user_message: str, system_prompt: str = "") -> str:
        """
        Prompt string for the Text Generation API (/ml/v1/text/generation).
        Uses Granite 3.x / 4.x instruct token format.
        """
        parts = []
        if system_prompt:
            parts.append(
                f"<|start_of_role|>system<|end_of_role|>"
                f"{system_prompt.strip()}"
                f"<|end_of_text|>"
            )
        parts.append(
            f"<|start_of_role|>user<|end_of_role|>"
            f"{user_message.strip()}"
            f"<|end_of_text|>"
        )
        parts.append("<|start_of_role|>assistant<|end_of_role|>")
        return "\n".join(parts)

    # ── Response / chunk extractors ───────────────────────────────────

    @staticmethod
    def _extract_chat_response(raw) -> str:
        """Extract text from a chat() response dict."""
        if isinstance(raw, str):
            return raw
        if isinstance(raw, dict):
            choices = raw.get("choices", [])
            if choices:
                return choices[0].get("message", {}).get("content", "")
            # Fallback: some SDK versions still return the generate_text shape
            results = raw.get("results", [])
            if results:
                return results[0].get("generated_text", "")
        return str(raw) if raw else ""

    @staticmethod
    def _extract_chat_stream_chunk(chunk) -> str:
        """Extract text fragment from a chat_stream() chunk."""
        if isinstance(chunk, str):
            return chunk
        if isinstance(chunk, dict):
            choices = chunk.get("choices", [])
            if choices:
                return choices[0].get("delta", {}).get("content", "")
            # Fallback to generate_text_stream shape
            results = chunk.get("results", [])
            if results:
                return results[0].get("generated_text", "")
        return ""

    @staticmethod
    def _extract_text(raw) -> str:
        """Extract text from a generate_text() response."""
        if isinstance(raw, str):
            return raw
        if isinstance(raw, dict):
            results = raw.get("results", [])
            if results:
                return results[0].get("generated_text", "")
            return raw.get("generated_text", str(raw))
        return str(raw) if raw else ""

    @staticmethod
    def _extract_stream_chunk(chunk) -> str:
        """Extract text from a generate_text_stream() chunk."""
        if isinstance(chunk, str):
            return chunk
        if isinstance(chunk, dict):
            results = chunk.get("results", [])
            if results:
                return results[0].get("generated_text", "")
            return chunk.get("generated_text", "")
        return str(chunk) if chunk else ""

    # ── Core: non-streaming ──────────────────────────────────────────

    def generate(self, prompt: str, system_prompt: str = "") -> str:
        """
        Generate a complete response from Granite (non-streaming, with retry).
        Auto-selects Chat API or Text Generation API based on SDK version.
        Raises RuntimeError with a human-readable message on failure.
        """
        if not self.is_connected():
            raise RuntimeError(
                self._credentials_error
                or "IBM watsonx.ai is not connected. "
                   "Check IBM credentials in .env and restart the server."
            )

        last_exc: Optional[Exception] = None

        for attempt in range(1, Config.MAX_RETRIES + 2):
            try:
                t0 = time.time()

                if self._has_chat:
                    # ── Chat API (SDK >= 1.3.x) ─────────────────────
                    messages = self._build_messages(prompt, system_prompt)
                    logger.info(
                        "🤖 chat() attempt=%d  messages=%d", attempt, len(messages)
                    )
                    raw = self._model.chat(
                        messages=messages,
                        params={
                            _CHAT_MAX_TOKENS:  Config.MAX_NEW_TOKENS,
                            _CHAT_TEMPERATURE: Config.TEMPERATURE,
                            _CHAT_TOP_P:       Config.TOP_P,
                        },
                    )
                    text = self._extract_chat_response(raw)
                else:
                    # ── Text Generation API (SDK 1.1.x) ─────────────
                    full_prompt = self._build_prompt(prompt, system_prompt)
                    logger.info(
                        "🤖 generate_text() attempt=%d  prompt_len=%d",
                        attempt, len(full_prompt),
                    )
                    raw = self._model.generate_text(
                        prompt=full_prompt,
                        params={
                            GenParams.MAX_NEW_TOKENS:     Config.MAX_NEW_TOKENS,
                            GenParams.TEMPERATURE:        Config.TEMPERATURE,
                            GenParams.TOP_P:              Config.TOP_P,
                            GenParams.REPETITION_PENALTY: Config.REPETITION_PENALTY,
                        },
                    )
                    text = self._extract_text(raw)

                latency = round((time.time() - t0) * 1000)
                logger.info("✅ Response  len=%d  latency=%d ms", len(text), latency)
                return text

            except Exception as exc:
                last_exc = exc
                logger.error(
                    "❌ generate error attempt=%d/%d: %s",
                    attempt, Config.MAX_RETRIES + 1, exc,
                    exc_info=(attempt == Config.MAX_RETRIES + 1),
                )
                msg = str(exc).lower()
                if any(c in msg for c in ("401", "403", "404", "unauthorized", "forbidden")):
                    raise RuntimeError(_classify_error(exc)) from exc
                if attempt <= Config.MAX_RETRIES:
                    wait = 2 ** (attempt - 1)
                    logger.info("⏳ Retrying in %ds …", wait)
                    time.sleep(wait)

        raise RuntimeError(_classify_error(last_exc)) from last_exc

    # ── Core: streaming ──────────────────────────────────────────────

    def generate_stream(
        self, prompt: str, system_prompt: str = ""
    ) -> Generator[str, None, None]:
        """
        Stream a Granite response token-by-token (SSE).
        Auto-selects Chat stream API or Text Generation stream API.
        Raises RuntimeError on failure — never yields placeholder content.
        """
        if not self.is_connected():
            raise RuntimeError(
                self._credentials_error
                or "IBM watsonx.ai is not connected. "
                   "Check IBM credentials in .env and restart the server."
            )

        t0 = time.time()
        total_chars = 0

        try:
            if self._has_chat_stream:
                # ── Chat stream API (SDK >= 1.3.x) ───────────────────
                messages = self._build_messages(prompt, system_prompt)
                logger.info("🤖 chat_stream()  messages=%d", len(messages))
                for raw_chunk in self._model.chat_stream(
                    messages=messages,
                    params={
                        _CHAT_MAX_TOKENS:  Config.MAX_NEW_TOKENS,
                        _CHAT_TEMPERATURE: Config.TEMPERATURE,
                        _CHAT_TOP_P:       Config.TOP_P,
                    },
                ):
                    frag = self._extract_chat_stream_chunk(raw_chunk)
                    if frag:
                        total_chars += len(frag)
                        yield frag

            elif self._has_chat:
                # ── Chat API exists but no stream — yield full response ──
                logger.info("🤖 chat() (no stream)  falling back to single yield")
                messages = self._build_messages(prompt, system_prompt)
                raw = self._model.chat(
                    messages=messages,
                    params={
                        _CHAT_MAX_TOKENS:  Config.MAX_NEW_TOKENS,
                        _CHAT_TEMPERATURE: Config.TEMPERATURE,
                        _CHAT_TOP_P:       Config.TOP_P,
                    },
                )
                text = self._extract_chat_response(raw)
                if text:
                    total_chars += len(text)
                    yield text

            else:
                # ── Text Generation stream API (SDK 1.1.x) ───────────
                full_prompt = self._build_prompt(prompt, system_prompt)
                logger.info(
                    "🤖 generate_text_stream()  prompt_len=%d", len(full_prompt)
                )
                for raw_chunk in self._model.generate_text_stream(
                    prompt=full_prompt,
                    params={
                        GenParams.MAX_NEW_TOKENS:     Config.MAX_NEW_TOKENS,
                        GenParams.TEMPERATURE:        Config.TEMPERATURE,
                        GenParams.TOP_P:              Config.TOP_P,
                        GenParams.REPETITION_PENALTY: Config.REPETITION_PENALTY,
                    },
                ):
                    frag = self._extract_stream_chunk(raw_chunk)
                    if frag:
                        total_chars += len(frag)
                        yield frag

        except Exception as exc:
            latency = round((time.time() - t0) * 1000)
            logger.error(
                "❌ Stream error  elapsed=%d ms: %s", latency, exc, exc_info=True
            )
            raise RuntimeError(_classify_error(exc)) from exc

        latency = round((time.time() - t0) * 1000)
        logger.info(
            "✅ Stream complete  chars=%d  latency=%d ms", total_chars, latency
        )

    # ── Model info ────────────────────────────────────────────────────

    def get_model_info(self) -> dict:
        """Return safe (non-secret) model configuration."""
        return {
            "model_id": Config.GRANITE_MODEL_ID,
            "url": Config.IBM_WATSONX_URL,
            "connected": self.is_connected(),
            "sdk_version": _SDK_VERSION,
            "api_mode": "chat" if self._has_chat else "generate_text",
            "credentials_error": self._credentials_error,
            "max_tokens": Config.MAX_NEW_TOKENS,
            "temperature": Config.TEMPERATURE,
        }


# ── Module-level instance ─────────────────────────────────────────────
# Created fresh on every server restart (no singleton persistence).
watsonx = WatsonxClient()
