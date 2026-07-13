/**
 * BlueprintAI – Chat Page JavaScript
 * Handles: Message streaming, prompt cards, markdown rendering,
 *          conversation history, export, SSE, and all chat UI interactions.
 */

"use strict";

// ── CONFIGURATION ─────────────────────────────────────────────────
const MAX_HISTORY_TURNS = 20;
const STREAM_ENDPOINT = "/api/chat/stream";
const CHAT_ENDPOINT = "/api/chat";

// ── STATE ─────────────────────────────────────────────────────────
let conversationHistory = [];
let isStreaming = false;
let lastAssistantMessage = "";
let selectedTemplateKey = null;
let sidebarCollapsed = false;

// ── DOM REFS ──────────────────────────────────────────────────────
const chatMessages = document.getElementById("chatMessages");
const chatInput = document.getElementById("chatInput");
const sendBtn = document.getElementById("sendBtn");
const charCount = document.getElementById("charCount");
const chatWelcome = document.getElementById("chatWelcome");
const promptCardsSection = document.getElementById("promptCardsSection");
const typingTemplate = `
  <div class="typing-indicator" id="typingIndicator">
    <div class="message-avatar msg-avatar-ai"><i class="bi bi-lightning-charge-fill"></i></div>
    <div class="typing-dots">
      <span></span><span></span><span></span>
    </div>
  </div>`;

// ── MARKED.JS CONFIGURATION ───────────────────────────────────────
if (typeof marked !== "undefined") {
  // marked v9+ deprecated setOptions — use marked.use() for all configuration.
  // headerIds and mangle were removed in v9, so we never set them.
  marked.use({
    breaks: true,
    gfm: true,
    // Custom renderer extensions
    renderer: {
      // marked v9+: blockquote token is an object { type, raw, text, tokens }
      // We must return a string; extracting .text handles both v8 (string) and v9+ (object).
      blockquote(token) {
        const inner = typeof token === "string" ? token : (token.text || token.raw || "");
        // inner may itself contain HTML from child tokens — render it
        const body = typeof marked.parseInline === "function"
          ? marked.parseInline(inner)
          : inner;
        return `<blockquote class="blueprint-quote">${body}</blockquote>`;
      },
      // code token: { type, raw, text, lang, escaped }
      code(token) {
        const rawCode  = typeof token === "string" ? token : (token.text || token.raw || "");
        const rawLang  = typeof token === "string" ? "" : (token.lang || "");
        const language = rawLang && typeof hljs !== "undefined" && hljs.getLanguage(rawLang)
          ? rawLang
          : "plaintext";
        const highlighted =
          typeof hljs !== "undefined"
            ? hljs.highlight(rawCode, { language }).value
            : escapeHtml(rawCode);
        return (
          `<div class="code-block">` +
            `<div class="code-header">` +
              `<span class="code-lang">${escapeHtml(language)}</span>` +
              `<button class="msg-action-btn" onclick="copyToClipboard(this.closest('.code-block').querySelector('code').textContent)">` +
                `<i class="bi bi-clipboard me-1"></i>Copy` +
              `</button>` +
            `</div>` +
            `<pre><code class="hljs language-${escapeHtml(language)}">${highlighted}</code></pre>` +
          `</div>`
        );
      },
    },
  });
}

function escapeHtml(text) {
  const div = document.createElement("div");
  div.textContent = text;
  return div.innerHTML;
}

function renderMarkdown(text) {
  if (typeof marked !== "undefined") {
    try {
      return marked.parse(text);
    } catch {
      return `<p>${escapeHtml(text)}</p>`;
    }
  }
  // Fallback: basic markdown
  return text
    .replace(/&/g, "&amp;").replace(/</g, "&lt;").replace(/>/g, "&gt;")
    .replace(/\*\*(.*?)\*\*/g, "<strong>$1</strong>")
    .replace(/\*(.*?)\*/g, "<em>$1</em>")
    .replace(/`(.*?)`/g, "<code>$1</code>")
    .replace(/^## (.+)$/gm, "<h2>$1</h2>")
    .replace(/^### (.+)$/gm, "<h3>$1</h3>")
    .replace(/^- (.+)$/gm, "<li>$1</li>")
    .replace(/(<li>.*<\/li>)/gs, "<ul>$1</ul>")
    .replace(/\n\n/g, "</p><p>")
    .replace(/^(.+)$(?!<)/gm, "<p>$1</p>");
}

// ── MESSAGE RENDERING ─────────────────────────────────────────────
function createMessageEl(role, content, isStreaming = false) {
  const div = document.createElement("div");
  div.className = `chat-message ${role}`;
  div.dataset.role = role;

  const avatarHtml =
    role === "assistant"
      ? `<div class="message-avatar msg-avatar-ai"><i class="bi bi-lightning-charge-fill"></i></div>`
      : `<div class="message-avatar msg-avatar-user"><i class="bi bi-person-fill"></i></div>`;

  const contentHtml =
    role === "assistant"
      ? `<div class="message-content">${isStreaming ? "" : renderMarkdown(content)}</div>`
      : `<div class="message-content"><p>${escapeHtml(content)}</p></div>`;

  const actionsHtml =
    role === "assistant"
      ? `<div class="message-actions">
          <button class="msg-action-btn" onclick="copyMessageContent(this)">
            <i class="bi bi-clipboard me-1"></i>Copy
          </button>
          <button class="msg-action-btn" onclick="exportMessage(this)">
            <i class="bi bi-download me-1"></i>Export
          </button>
        </div>`
      : "";

  div.innerHTML = `
    ${avatarHtml}
    <div>
      <div class="message-bubble">${contentHtml}${actionsHtml}</div>
    </div>`;

  return div;
}

function appendMessage(role, content) {
  // Hide welcome on first message
  if (chatWelcome) chatWelcome.style.display = "none";

  const el = createMessageEl(role, content);
  chatMessages.appendChild(el);
  scrollToBottom();
  return el;
}

function scrollToBottom(smooth = true) {
  chatMessages.scrollTo({
    top: chatMessages.scrollHeight,
    behavior: smooth ? "smooth" : "auto",
  });
}

// ── STREAMING RESPONSE ────────────────────────────────────────────
async function streamResponse(userMessage) {
  if (isStreaming) return;
  isStreaming = true;
  setSendBtnState(false);
  document.getElementById("regenerateBtn").style.display = "flex";

  // Show typing indicator
  chatMessages.insertAdjacentHTML("beforeend", typingTemplate);
  scrollToBottom();

  let accumulatedText = "";
  let assistantMsgEl = null;
  let contentEl = null;

  try {
    const response = await fetch(STREAM_ENDPOINT, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({
        message: userMessage,
        history: conversationHistory.slice(-MAX_HISTORY_TURNS),
      }),
    });

    if (!response.ok) throw new Error(`HTTP ${response.status}`);

    // Remove typing indicator and create real message bubble
    const typing = document.getElementById("typingIndicator");
    if (typing) typing.remove();

    assistantMsgEl = createMessageEl("assistant", "", true);
    chatMessages.appendChild(assistantMsgEl);
    contentEl = assistantMsgEl.querySelector(".message-content");

    const reader = response.body.getReader();
    const decoder = new TextDecoder();
    let buffer = "";

    while (true) {
      const { done, value } = await reader.read();
      if (done) break;

      buffer += decoder.decode(value, { stream: true });
      const lines = buffer.split("\n");
      buffer = lines.pop(); // Keep incomplete line

      for (const line of lines) {
        if (!line.startsWith("data: ")) continue;
        const data = line.slice(6);
        if (!data.trim()) continue;

        try {
          const parsed = JSON.parse(data);
          if (parsed.error) {
            contentEl.innerHTML = `<p class="text-danger">⚠️ ${escapeHtml(parsed.error)}</p>`;
            break;
          }
          if (parsed.done) {
            // Finalize rendering
            contentEl.innerHTML = renderMarkdown(accumulatedText);
            // Add action buttons
            const actions = assistantMsgEl.querySelector(".message-actions");
            if (!actions) {
              assistantMsgEl.querySelector(".message-bubble").insertAdjacentHTML(
                "beforeend",
                `<div class="message-actions">
                  <button class="msg-action-btn" onclick="copyMessageContent(this)">
                    <i class="bi bi-clipboard me-1"></i>Copy
                  </button>
                  <button class="msg-action-btn" onclick="exportMessage(this)">
                    <i class="bi bi-download me-1"></i>Export
                  </button>
                </div>`
              );
            }
            break;
          }
          if (parsed.chunk) {
            accumulatedText += parsed.chunk;
            // Live update with streaming markdown
            contentEl.innerHTML = renderMarkdown(accumulatedText) + '<span class="cursor-blink">▍</span>';
            scrollToBottom(false);
          }
        } catch {
          // Skip malformed SSE data
        }
      }
    }
  } catch (err) {
    const typing = document.getElementById("typingIndicator");
    if (typing) typing.remove();

    if (!assistantMsgEl) {
      assistantMsgEl = createMessageEl("assistant", "", true);
      chatMessages.appendChild(assistantMsgEl);
      contentEl = assistantMsgEl.querySelector(".message-content");
    }
    contentEl.innerHTML = `<p class="text-danger"><i class="bi bi-exclamation-triangle me-2"></i>Connection error: ${escapeHtml(err.message)}</p>
      <p class="text-muted small">Please check your IBM watsonx.ai credentials in the .env file and restart the server.</p>`;
  } finally {
    isStreaming = false;
    setSendBtnState(chatInput.value.trim().length > 0);
    lastAssistantMessage = accumulatedText;
    scrollToBottom();

    // Add to conversation history
    conversationHistory.push({ role: "user", content: userMessage });
    conversationHistory.push({ role: "assistant", content: accumulatedText });

    // Update sidebar conversation list
    updateSidebarHistory(userMessage);
  }
}

// ── SEND MESSAGE ──────────────────────────────────────────────────
function sendMessage() {
  const message = chatInput.value.trim();
  if (!message || isStreaming) return;

  chatInput.value = "";
  updateCharCount();
  autoResizeTextarea();

  appendMessage("user", message);
  streamResponse(message);
}

function setSendBtnState(enabled) {
  sendBtn.disabled = !enabled;
}

function updateCharCount() {
  const len = chatInput.value.length;
  charCount.textContent = `${len}/4000`;
  setSendBtnState(len > 0 && !isStreaming);
}

function autoResizeTextarea() {
  chatInput.style.height = "auto";
  chatInput.style.height = Math.min(chatInput.scrollHeight, 180) + "px";
}

// ── PROMPT CARDS ─────────────────────────────────────────────────
function activatePromptCard(cardEl) {
  const templateKey = cardEl.dataset.template;
  const title = cardEl.dataset.title;

  // Find the corresponding template and build the prompt
  if (typeof PROMPT_CARDS_DATA !== "undefined") {
    const card = PROMPT_CARDS_DATA.find((c) => c.template_key === templateKey);
    if (card) {
      const idea = "my startup idea"; // placeholder — user will replace
      const placeholder = `I want to: ${title}\n\nMy startup idea is: [describe your startup idea here]\n\nPlease provide detailed analysis using the ${title} framework.`;
      chatInput.value = placeholder;
      chatInput.focus();
      chatInput.select();
      updateCharCount();
      autoResizeTextarea();

      // Scroll to input
      chatInput.scrollIntoView({ behavior: "smooth", block: "center" });
      return;
    }
  }

  chatInput.value = title + ": [describe your startup idea here]";
  chatInput.focus();
  updateCharCount();
}

// ── PROMPT MODAL ──────────────────────────────────────────────────
let selectedModalTemplate = null;

function selectModalTemplate(btn) {
  document.querySelectorAll(".modal-prompt-card").forEach((c) => c.classList.remove("selected"));
  btn.classList.add("selected");
  selectedModalTemplate = btn.dataset.template;
}

function sendModalPrompt() {
  const idea = document.getElementById("modalIdeaInput")?.value.trim();
  if (!idea) {
    showToast("Please enter your startup idea first.", "warning");
    return;
  }

  if (!selectedModalTemplate) {
    showToast("Please select a module.", "warning");
    return;
  }

  const templateKey = selectedModalTemplate;
  const prompt = `${templateKey.replace(/_/g, " ").toUpperCase()}: ${idea}`;
  chatInput.value = prompt;
  updateCharCount();
  autoResizeTextarea();

  bootstrap.Modal.getInstance(document.getElementById("promptModal"))?.hide();
  sendMessage();
}

// ── MESSAGE ACTIONS ───────────────────────────────────────────────
function copyMessageContent(btn) {
  const msgEl = btn.closest(".chat-message");
  const content = msgEl?.querySelector(".message-content")?.textContent || "";
  copyToClipboard(content);
}

function exportMessage(btn) {
  const msgEl = btn.closest(".chat-message");
  const content = msgEl?.querySelector(".message-content")?.textContent || "";
  if (!content) return;

  // Show export modal with last message pre-loaded
  lastAssistantMessage = content;
  const modal = new bootstrap.Modal(document.getElementById("exportModal"));
  modal.show();
}

// ── EXPORT ────────────────────────────────────────────────────────
async function exportAs(format) {
  const content = lastAssistantMessage || getFullConversationText();
  if (!content && format !== "txt") {
    showToast("No content to export.", "warning");
    return;
  }

  try {
    let endpoint, body, filename;

    if (format === "txt") {
      endpoint = "/api/export/chat";
      body = { messages: conversationHistory };
    } else {
      endpoint = `/api/export/${format}`;
      body = { content: content, title: "Startup Blueprint" };
    }

    showToast(`Exporting as ${format.toUpperCase()}...`, "info");

    const response = await fetch(endpoint, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(body),
    });

    if (!response.ok) {
      const err = await response.json().catch(() => ({ error: "Export failed" }));
      throw new Error(err.error || "Export failed");
    }

    const blob = await response.blob();
    const url = URL.createObjectURL(blob);
    const a = document.createElement("a");
    a.href = url;
    a.download = `blueprint_${Date.now()}.${format}`;
    document.body.appendChild(a);
    a.click();
    document.body.removeChild(a);
    URL.revokeObjectURL(url);

    showToast(`Exported successfully as ${format.toUpperCase()}!`, "success");
    bootstrap.Modal.getInstance(document.getElementById("exportModal"))?.hide();
  } catch (err) {
    showToast(`Export error: ${err.message}`, "error");
  }
}

function getFullConversationText() {
  return conversationHistory
    .map((m) => `${m.role === "user" ? "You" : "Blueprint AI"}: ${m.content}`)
    .join("\n\n");
}

// ── CLEAR CHAT ────────────────────────────────────────────────────
function clearChat() {
  if (conversationHistory.length === 0) return;
  if (!confirm("Clear conversation? This cannot be undone.")) return;

  conversationHistory = [];
  lastAssistantMessage = "";
  chatMessages.innerHTML = "";
  chatWelcome.style.display = "block";
  chatMessages.appendChild(chatWelcome);
  document.getElementById("regenerateBtn").style.display = "none";
  showToast("Conversation cleared.", "info");
}

// ── REGENERATE ────────────────────────────────────────────────────
function regenerateLastResponse() {
  if (conversationHistory.length < 2 || isStreaming) return;
  const lastUserMsg = conversationHistory
    .filter((m) => m.role === "user")
    .pop()?.content;
  if (!lastUserMsg) return;

  // Remove last assistant message from history
  conversationHistory = conversationHistory.slice(0, -1);

  // Remove last assistant message bubble
  const msgs = chatMessages.querySelectorAll(".chat-message.assistant");
  msgs[msgs.length - 1]?.remove();

  streamResponse(lastUserMsg);
}

// ── SIDEBAR ───────────────────────────────────────────────────────
function updateSidebarHistory(message) {
  const container = document.getElementById("sidebarConversations");
  if (!container) return;

  const truncated = message.length > 35 ? message.slice(0, 35) + "..." : message;
  const item = document.createElement("div");
  item.className = "sidebar-conv-item";
  item.innerHTML = `<i class="bi bi-chat-dots me-2"></i><span class="conv-title">${escapeHtml(truncated)}</span>`;
  container.insertBefore(item, container.firstChild);

  // Limit to 15 items
  while (container.children.length > 15) {
    container.removeChild(container.lastChild);
  }
}

function toggleSidebar() {
  const sidebar = document.getElementById("chatSidebar");
  if (!sidebar) return;

  if (window.innerWidth <= 768) {
    sidebar.classList.toggle("mobile-open");
  } else {
    sidebarCollapsed = !sidebarCollapsed;
    sidebar.classList.toggle("collapsed", sidebarCollapsed);
  }
}

// ── CHECK WATSONX STATUS ──────────────────────────────────────────
async function checkWatsonxStatus() {
  try {
    const res = await fetch("/api/status");
    const data = await res.json();
    const dot        = document.getElementById("connectionDot");
    const modelName  = document.getElementById("modelName");
    const topbarModel = document.getElementById("topbarModel");
    const shortModel = data.model_info?.model_id?.split("/").pop() || "IBM Granite";

    if (dot) dot.className = `model-dot ${data.watsonx_connected ? "connected" : ""}`;
    if (modelName)  modelName.textContent  = shortModel;
    if (topbarModel) topbarModel.textContent = shortModel;

    // Surface credential errors in the sidebar so the user knows why chat fails
    if (!data.watsonx_connected && data.model_info?.credentials_error) {
      const errEl = document.getElementById("credentialError");
      if (!errEl) {
        const info = document.getElementById("modelInfoBadge");
        if (info) {
          const div = document.createElement("div");
          div.id = "credentialError";
          div.style.cssText =
            "margin:6px 8px;padding:8px 10px;background:rgba(239,68,68,0.1);" +
            "border:1px solid rgba(239,68,68,0.3);border-radius:8px;" +
            "font-size:0.72rem;color:#f87171;line-height:1.45;word-break:break-word;";
          div.textContent = "⚠️ " + data.model_info.credentials_error;
          info.insertAdjacentElement("afterend", div);
        }
      }
    }
  } catch {
    // Server not reachable — silently ignore
  }
}

// ── URL PARAMETER HANDLING ────────────────────────────────────────
function handleUrlParams() {
  const params = new URLSearchParams(window.location.search);
  const idea = params.get("idea");
  if (idea) {
    chatInput.value = idea;
    updateCharCount();
    autoResizeTextarea();
    // Auto-send after a short delay
    setTimeout(() => sendMessage(), 500);
    // Clean URL
    window.history.replaceState({}, document.title, "/chat");
  }
}

// ── INIT ──────────────────────────────────────────────────────────
document.addEventListener("DOMContentLoaded", () => {
  // Input events
  chatInput.addEventListener("input", () => {
    updateCharCount();
    autoResizeTextarea();
  });

  chatInput.addEventListener("keydown", (e) => {
    if (e.key === "Enter") {
      if (e.ctrlKey || e.metaKey) {
        e.preventDefault();
        sendMessage();
      }
      // Shift+Enter = new line (default textarea behavior)
    }
  });

  // Button events
  sendBtn?.addEventListener("click", sendMessage);
  document.getElementById("clearChatBtn")?.addEventListener("click", clearChat);
  document.getElementById("regenerateBtn")?.addEventListener("click", regenerateLastResponse);
  document.getElementById("newChatBtn")?.addEventListener("click", () => {
    clearChat();
    conversationHistory = [];
  });
  document.getElementById("sidebarToggle")?.addEventListener("click", toggleSidebar);
  document.getElementById("sidebarOpenBtn")?.addEventListener("click", toggleSidebar);
  document.getElementById("clearInputBtn")?.addEventListener("click", () => {
    chatInput.value = "";
    updateCharCount();
    autoResizeTextarea();
    chatInput.focus();
  });

  document.getElementById("attachPromptBtn")?.addEventListener("click", () => {
    new bootstrap.Modal(document.getElementById("promptModal")).show();
  });

  document.getElementById("exportChatBtn")?.addEventListener("click", () => {
    new bootstrap.Modal(document.getElementById("exportModal")).show();
  });

  // Check backend connection
  checkWatsonxStatus();

  // Handle URL params (e.g., ?idea=...)
  handleUrlParams();

  // Focus input
  chatInput.focus();
});

// Add cursor blink CSS dynamically
const style = document.createElement("style");
style.textContent = `
  .cursor-blink { display: inline-block; animation: cursorBlink 0.8s step-end infinite; color: #3b82f6; }
  @keyframes cursorBlink { 0%, 100% { opacity: 1; } 50% { opacity: 0; } }
  .code-block { background: #0d1117; border: 1px solid rgba(255,255,255,0.08); border-radius: 12px; margin: 0.75rem 0; overflow: hidden; }
  .code-header { display: flex; justify-content: space-between; align-items: center; padding: 0.5rem 1rem; background: rgba(255,255,255,0.04); border-bottom: 1px solid rgba(255,255,255,0.06); }
  .code-lang { font-size: 0.75rem; color: #8b949e; font-weight: 600; text-transform: uppercase; }
  .code-block pre { margin: 0; padding: 1rem; }
`;
document.head.appendChild(style);
