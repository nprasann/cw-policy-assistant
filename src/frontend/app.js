// CW Policy Assistant - POC frontend.
// Vanilla JS, no build step.

const API_BASE = "http://localhost:8000";

let currentRole = "internal";

const $ = (id) => document.getElementById(id);
const messagesEl = $("messages");
const composerEl = $("composer");
const queryEl = $("query");
const sendBtn = $("send");
const scopeEl = $("scope");
const lastAgentEl = $("last-agent");
const citationsEl = $("citations");
const backendStatusEl = $("backend-status");

// ---- Role switch -----------------------------------------------------------
document.querySelectorAll(".role-btn").forEach((btn) => {
  btn.addEventListener("click", () => {
    document.querySelectorAll(".role-btn").forEach((b) => b.classList.remove("active"));
    btn.classList.add("active");
    currentRole = btn.dataset.role;
    scopeEl.textContent = currentRole;
    pushSystem(`Switched to **${currentRole}** mode. Access scope updated.`);
  });
});

// ---- Backend health --------------------------------------------------------
fetch(`${API_BASE}/health`)
  .then((r) => r.json())
  .then((d) => {
    backendStatusEl.textContent = d.status === "ok" ? "✅ online" : "⚠ degraded";
  })
  .catch(() => {
    backendStatusEl.textContent = "❌ offline";
  });

// ---- Submit ----------------------------------------------------------------
composerEl.addEventListener("submit", async (e) => {
  e.preventDefault();
  const query = queryEl.value.trim();
  if (!query) return;

  pushUser(query);
  queryEl.value = "";
  sendBtn.disabled = true;

  const loadingId = pushAssistant("…thinking…", "PolicyAgent");

  try {
    const resp = await fetch(`${API_BASE}/chat`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ userType: currentRole, query }),
    });
    if (!resp.ok) throw new Error(`HTTP ${resp.status}`);
    const data = await resp.json();

    replaceAssistant(loadingId, data.answer, data.agent, data.refused);
    lastAgentEl.textContent = data.agent + (data.refused ? "  (refused)" : "");
    renderCitations(data.citations || []);
  } catch (err) {
    replaceAssistant(loadingId, `**Error:** ${err.message}. Is the backend running on ${API_BASE}?`, "system", true);
  } finally {
    sendBtn.disabled = false;
  }
});

// ---- Render helpers --------------------------------------------------------
function escapeHtml(text) {
  return text
    .replace(/&/g, "&amp;")
    .replace(/</g, "&lt;")
    .replace(/>/g, "&gt;")
    .replace(/"/g, "&quot;")
    .replace(/'/g, "&#039;");
}

function sanitizeHtml(html) {
  const template = document.createElement("template");
  template.innerHTML = html;

  const allowedTags = new Set([
    "A", "BR", "BLOCKQUOTE", "CODE", "DIV", "EM", "H1", "H2", "H3", "H4",
    "LI", "OL", "P", "PRE", "SPAN", "STRONG", "TABLE", "TBODY", "TD",
    "TH", "THEAD", "TR", "UL",
  ]);

  const allowedAttrs = {
    A: new Set(["href", "title"]),
    CODE: new Set(["class"]),
    SPAN: new Set(["class"]),
    DIV: new Set(["class"]),
  };

  template.content.querySelectorAll("*").forEach((node) => {
    if (!allowedTags.has(node.tagName)) {
      node.replaceWith(document.createTextNode(node.textContent || ""));
      return;
    }

    [...node.attributes].forEach((attr) => {
      const allowed = allowedAttrs[node.tagName]?.has(attr.name);
      const href = node.tagName === "A" && attr.name === "href";
      const unsafeHref = href && !/^(https?:|mailto:|#)/i.test(attr.value);
      if (!allowed || attr.name.startsWith("on") || unsafeHref) {
        node.removeAttribute(attr.name);
      }
    });

    if (node.tagName === "A") {
      node.setAttribute("target", "_blank");
      node.setAttribute("rel", "noopener noreferrer");
    }
  });

  return template.innerHTML;
}

function md(text) {
  if (window.marked) return sanitizeHtml(marked.parse(text));
  // Graceful fallback if the CDN is blocked.
  return escapeHtml(text).replace(/\n/g, "<br>");
}

function highlightPII(html) {
  // wrap [PII:type] markers so they stand out in case-worker view
  return html.replace(/\[PII:([a-z]+)\]/gi, '<span class="pii">[PII:$1]</span>');
}

function pushSystem(text) {
  const el = document.createElement("div");
  el.className = "message system";
  const bubble = document.createElement("div");
  bubble.className = "bubble";
  bubble.innerHTML = md(text);
  el.appendChild(bubble);
  messagesEl.appendChild(el);
  messagesEl.scrollTop = messagesEl.scrollHeight;
}

function pushUser(text) {
  const el = document.createElement("div");
  el.className = "message user";
  const bubble = document.createElement("div");
  bubble.className = "bubble";
  bubble.textContent = text;
  el.appendChild(bubble);
  messagesEl.appendChild(el);
  messagesEl.scrollTop = messagesEl.scrollHeight;
}

let assistantCounter = 0;
function pushAssistant(text, agent) {
  assistantCounter += 1;
  const id = `assistant-${assistantCounter}`;
  const el = document.createElement("div");
  el.className = "message assistant";
  el.id = id;
  renderAssistantBubble(el, text, agent, false);
  messagesEl.appendChild(el);
  messagesEl.scrollTop = messagesEl.scrollHeight;
  return id;
}

function replaceAssistant(id, text, agent, refused) {
  const el = document.getElementById(id);
  if (!el) return pushAssistant(text, agent);
  el.classList.toggle("refused", !!refused);
  renderAssistantBubble(el, text, agent, refused);
  messagesEl.scrollTop = messagesEl.scrollHeight;
}

function renderAssistantBubble(el, text, agent, refused) {
  el.replaceChildren();

  const bubble = document.createElement("div");
  bubble.className = "bubble";

  const tag = document.createElement("div");
  tag.className = "agent-tag";
  tag.textContent = `${agent}${refused ? " - refused" : ""}`;

  const content = document.createElement("div");
  content.className = "content";
  content.innerHTML = highlightPII(md(text));

  bubble.append(tag, content);
  el.appendChild(bubble);
}

function renderCitations(cites) {
  citationsEl.innerHTML = "";
  if (cites.length === 0) {
    const li = document.createElement("li");
    li.textContent = "— no citations —";
    citationsEl.appendChild(li);
    return;
  }
  cites.forEach((c) => {
    const li = document.createElement("li");
    const source = document.createElement("div");
    source.className = "src";
    source.textContent = c.source;
    li.appendChild(source);

    if (c.heading) {
      const heading = document.createElement("div");
      heading.className = "hdg";
      heading.textContent = c.heading;
      li.appendChild(heading);
    }

    citationsEl.appendChild(li);
  });
}
