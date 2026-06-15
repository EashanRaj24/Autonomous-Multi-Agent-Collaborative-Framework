(() => {
  const statusDot = document.getElementById("status-dot");
  const statusText = document.getElementById("status-text");
  const topicInput = document.getElementById("topic-input");
  const apiInput = document.getElementById("api-input");
  const createBtn = document.getElementById("create-btn");
  const agentGrid = document.getElementById("agent-grid");
  const agentSelect = document.getElementById("agent-select");
  const chatLog = document.getElementById("chat-log");
  const chatMessage = document.getElementById("chat-message");
  const chatSend = document.getElementById("chat-send");
  const playgroundInput = document.getElementById("playground-input");
  const playgroundStream = document.getElementById("playground-stream");
  const playgroundRun = document.getElementById("playground-run");
  const waPlaygroundPhone = document.getElementById("wa-playground-phone");
  const waPlaygroundSend = document.getElementById("wa-playground-send");
  const tgPlaygroundSend = document.getElementById("tg-playground-send");
  const waAgentPhone = document.getElementById("wa-agent-phone");
  const waAgentSend = document.getElementById("wa-agent-send");
  const tgAgentSend = document.getElementById("tg-agent-send");
  const tabs = document.querySelectorAll(".tab");
  const panels = document.querySelectorAll(".tab-panel");

  let API_BASE = localStorage.getItem("agent_api_base") || "http://localhost:8000";
  apiInput.value = API_BASE;

  const state = {
    agents: [],
    chatHistory: {},
    lastPlayground: "",
    lastChatByAgent: {},
  };

  function setStatus(connected) {
    statusDot.style.background = connected ? "#55ffb8" : "#ff7a7a";
    statusDot.style.boxShadow = connected
      ? "0 0 10px rgba(85,255,184,0.7)"
      : "0 0 10px rgba(255,122,122,0.7)";
    statusText.textContent = connected ? "Backend reachable" : "Disconnected";
  }

  async function ping() {
    try {
      const res = await fetch(`${API_BASE}/status`);
      setStatus(res.ok);
      return res.ok;
    } catch (e) {
      setStatus(false);
      return false;
    }
  }

  function renderAgents() {
    agentGrid.innerHTML = "";
    if (!state.agents.length) {
      agentGrid.classList.add("empty-state");
      agentGrid.innerHTML = `<div class="empty"><p class="muted">No agents yet. Create a squad to see personalities and thinking traces.</p></div>`;
      agentSelect.innerHTML = "";
      return;
    }
    agentGrid.classList.remove("empty-state");
    state.agents.forEach((agent) => {
      const card = document.createElement("div");
      card.className = "agent-card";
      card.innerHTML = `
        <div class="badge"><span class="ping"></span>${agent.name}</div>
        <div class="agent-desc">${escapeHtml(agent.description || "No description available.")}</div>
      `;
      agentGrid.appendChild(card);
    });
    agentSelect.innerHTML = state.agents
      .map((a) => `<option value="${a.name}">${a.name}</option>`)
      .join("");
  }

  function appendChat(agentName, role, content) {
    if (!state.chatHistory[agentName]) state.chatHistory[agentName] = [];
    state.chatHistory[agentName].push({ role, content });
    const bubble = document.createElement("div");
    bubble.className = `msg ${role}`;
    bubble.textContent = content;
    chatLog.appendChild(bubble);
    chatLog.scrollTop = chatLog.scrollHeight;
  }

  async function createAgents() {
    const topic = topicInput.value.trim() || "General Business";
    setLoading(createBtn, true, "Creating...");
    try {
      const res = await fetch(`${API_BASE}/create_agents`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ topic }),
      });
      if (!res.ok) throw new Error(await res.text());
      const data = await res.json();
      state.agents = data.agents || [];
      renderAgents();
      await refreshStatus();
    } catch (e) {
      alert(`Create failed: ${e.message || e}`);
    } finally {
      setLoading(createBtn, false, "Create agents");
    }
  }

  async function sendChat() {
    const agentName = agentSelect.value;
    const message = chatMessage.value.trim();
    if (!agentName || !message) return;
    appendChat(agentName, "user", message);
    chatMessage.value = "";
    setLoading(chatSend, true, "...");
    try {
      const res = await fetch(`${API_BASE}/chat`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ agent_name: agentName, message }),
      });
      if (!res.ok) throw new Error(await res.text());
      const data = await res.json();
      const reply = data.response || "No response";
      appendChat(agentName, "agent", reply);
      state.lastChatByAgent[agentName] = reply;
    } catch (e) {
      appendChat(agentName, "agent", `Error: ${e.message || e}`);
    } finally {
      setLoading(chatSend, false, "Send");
    }
  }

  async function runPlayground() {
    const query = playgroundInput.value.trim();
    if (!query) return;
    playgroundStream.innerHTML = `<div class="stream-block"><p class="stream-body">Running...</p></div>`;
    setLoading(playgroundRun, true, "...");
    try {
      const res = await fetch(`${API_BASE}/playground`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ query }),
      });
      if (!res.ok) throw new Error(await res.text());
      const data = await res.json();
      const { synthesis, responses } = data;
      playgroundStream.innerHTML = "";
      if (Array.isArray(responses)) {
        responses.forEach((r) => {
          const block = document.createElement("div");
          block.className = "stream-block";
          block.innerHTML = `
            <p class="stream-title">${escapeHtml(r.agent || "Agent")}</p>
            <p class="stream-body">${escapeHtml(r.text || r)}</p>
          `;
          playgroundStream.appendChild(block);
        });
      }
      const synthBlock = document.createElement("div");
      synthBlock.className = "stream-block";
      synthBlock.innerHTML = `
        <p class="stream-title">Synthesis</p>
        <p class="stream-body">${escapeHtml(synthesis || data.response || "No synthesis available")}</p>
      `;
      playgroundStream.appendChild(synthBlock);
      state.lastPlayground = synthesis || data.response || "";
    } catch (e) {
      playgroundStream.innerHTML = `<div class="stream-block"><p class="stream-body">Error: ${e.message || e}</p></div>`;
    } finally {
      setLoading(playgroundRun, false, "Run");
    }
  }

  async function sendWhatsApp(message, phoneInput) {
    const phone = phoneInput.value.trim();
    if (!message) {
      alert("Nothing to send yet.");
      return;
    }
    if (!phone) {
      alert("Add a WhatsApp phone number starting with +");
      return;
    }
    const btn = phoneInput === waPlaygroundPhone ? waPlaygroundSend : waAgentSend;
    setLoading(btn, true, "Sending...");
    try {
      const res = await fetch(`${API_BASE}/send_whatsapp`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ message, phone_number: phone }),
      });
      if (!res.ok) throw new Error(await res.text());
      alert("WhatsApp send initiated.");
    } catch (e) {
      alert(`WhatsApp error: ${e.message || e}`);
    } finally {
      setLoading(btn, false, btn === waPlaygroundSend ? "Send WhatsApp" : "Send WhatsApp");
    }
  }

  async function sendTelegram(message, btn) {
    if (!message) {
      alert("Nothing to send yet.");
      return;
    }
    setLoading(btn, true, "Sending...");
    try {
      const res = await fetch(`${API_BASE}/send_telegram`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ message }),
      });
      if (!res.ok) throw new Error(await res.text());
      alert("Telegram send complete.");
    } catch (e) {
      alert(`Telegram error: ${e.message || e}`);
    } finally {
      setLoading(btn, false, btn === tgPlaygroundSend ? "Send Telegram" : "Send Telegram");
    }
  }

  function setLoading(btn, isLoading, label) {
    btn.disabled = isLoading;
    btn.textContent = label;
  }

  function escapeHtml(str) {
    return (str || "")
      .replace(/&/g, "&amp;")
      .replace(/</g, "&lt;")
      .replace(/>/g, "&gt;")
      .replace(/"/g, "&quot;");
  }

  async function refreshStatus() {
    await ping();
    try {
      const res = await fetch(`${API_BASE}/status`);
      if (!res.ok) return;
      const data = await res.json();
      const active = data.active_agents || [];
      if (!state.agents.length && active.length) {
        state.agents = active.map((name) => ({ name, description: "Personality loading..." }));
        renderAgents();
      }
      agentSelect.innerHTML = active.map((a) => `<option value="${a}">${a}</option>`).join("");
    } catch (e) {
      // ignore
    }
  }

  tabs.forEach((tab) => {
    tab.addEventListener("click", () => {
      tabs.forEach((t) => t.classList.remove("active"));
      panels.forEach((p) => p.classList.remove("active"));
      tab.classList.add("active");
      document.getElementById(tab.dataset.tab).classList.add("active");
    });
  });

  createBtn.addEventListener("click", createAgents);
  chatSend.addEventListener("click", sendChat);
  chatMessage.addEventListener("keydown", (e) => e.key === "Enter" && sendChat());
  playgroundRun.addEventListener("click", runPlayground);
  waPlaygroundSend.addEventListener("click", () => sendWhatsApp(state.lastPlayground, waPlaygroundPhone));
  tgPlaygroundSend.addEventListener("click", () => sendTelegram(state.lastPlayground, tgPlaygroundSend));
  waAgentSend.addEventListener("click", () => {
    const agent = agentSelect.value;
    const last = state.lastChatByAgent[agent];
    if (!agent) return alert("Select an agent first.");
    sendWhatsApp(last, waAgentPhone);
  });
  tgAgentSend.addEventListener("click", () => {
    const agent = agentSelect.value;
    if (!agent) return alert("Select an agent first.");
    const last = state.lastChatByAgent[agent];
    sendTelegram(last, tgAgentSend);
  });

  apiInput.addEventListener("change", () => {
    API_BASE = apiInput.value.trim() || API_BASE;
    localStorage.setItem("agent_api_base", API_BASE);
    refreshStatus();
  });

  // init
  refreshStatus();
})();

