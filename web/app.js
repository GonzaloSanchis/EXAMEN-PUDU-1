const NODE_LABELS = {
  ini_01: "ini_01 (Inicio)",
  est_01_cog: "est_01_cog (Est. 1 Coger)",
  est_01_dej: "est_01_dej (Est. 1 Dejar)",
  est_02_cog: "est_02_cog (Est. 2 Coger)",
  est_02_dej: "est_02_dej (Est. 2 Dejar)",
  des_01: "des_01 (Destino 1)",
  des_02: "des_02 (Destino 2)",
  des_03: "des_03 (Destino 3)",
  des_04: "des_04 (Destino 4)",
};

const KNOWN_COORDS = {
  ini_01: { x: 0.05, y: 0.05 },
  des_01: { x: 1.57, y: -0.05 },
  des_02: { x: 4.24, y: 0.01 },
  des_03: { x: 4.45, y: 2.12 },
  des_04: { x: 2.71, y: 2.2 },
  est_01_cog: { x: 4.2, y: 1.1 },
  est_01_dej: { x: 4.2, y: 1.1 },
  est_02_cog: { x: 0.9, y: 1.51 },
  est_02_dej: { x: 0.9, y: 1.51 },
};

const MAP_META = { resolution: 0.05, originX: -3.15, originY: -5.75 };
const mapImage = new Image();
let mapImageLoaded = false;
mapImage.onload = () => {
  mapImageLoaded = true;
  drawAllMaps();
};
mapImage.src = "/static/optemap.png";

let robotPose = { x: 0, y: 0, theta: 0 };
let currentMode = "HOME"; // HOME | CASUAL | EXPERT
let isManualMode = false;

function showScreen(mode) {
  currentMode = mode;
  document.getElementById("screen-home").classList.toggle("hidden", mode !== "HOME");
  document.getElementById("screen-casual").classList.toggle("hidden", mode !== "CASUAL");
  document.getElementById("screen-expert").classList.toggle("hidden", mode !== "EXPERT");
  document.getElementById("btn-home").classList.toggle("hidden", mode === "HOME");
  document.getElementById("safe-toggle-wrap").classList.toggle("hidden", mode !== "EXPERT");
  drawAllMaps();
}

function confirmIfSafe(message) {
  if (currentMode !== "EXPERT") return true;
  const safe = document.getElementById("safe-mode").checked;
  return !safe || window.confirm(`[Modo Seguro] ${message}`);
}

function appendLog(kind, topic, payload) {
  const box = document.getElementById("mqtt-console");
  const entry = document.createElement("div");
  entry.className = "log-entry";
  const time = new Date().toLocaleTimeString();
  const cls = kind === "TX" ? "log-tx" : kind === "ERR" ? "log-err" : "log-rx";
  const text = typeof payload === "string" ? payload : JSON.stringify(payload);
  entry.innerHTML = `<span class="${cls}">[${time}] ${kind} ${topic}</span><br>${text}`;
  box.prepend(entry);
  while (box.children.length > 80) box.removeChild(box.lastChild);
}

async function postJson(url, body) {
  const res = await fetch(url, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(body),
  });
  const data = await res.json();
  if (!res.ok) throw new Error(data.detail || "Error en petición");
  return data;
}

async function sendOrder(nodeId) {
  if (!confirmIfSafe(`¿Enviar orden de movimiento al nodo "${nodeId}"?`)) return;
  try {
    await postJson("/api/order", { node_id: nodeId });
  } catch (err) {
    appendLog("ERR", "order", err.message);
  }
}

async function sendAction(actionType, parameters = []) {
  if (!confirmIfSafe(`¿Ejecutar acción instantánea "${actionType}"?`)) return;
  try {
    await postJson("/api/action", { action_type: actionType, parameters });
  } catch (err) {
    appendLog("ERR", "instantActions", err.message);
  }
}

function updateCasualManualState(modeStr) {
  isManualMode = modeStr === "MANUAL";
  document.getElementById("casual-manual-banner").classList.toggle("hidden", !isManualMode);
  document.querySelectorAll(".casual-cmd").forEach((btn) => {
    if (!btn.dataset.label) {
      btn.dataset.label = btn.textContent;
    }
    btn.classList.toggle("waiting-auto", isManualMode);
    if (isManualMode) {
      btn.textContent = "Esperando a modo automático";
      btn.title = "Esperando a modo automático";
    } else {
      btn.textContent = btn.dataset.label;
      btn.removeAttribute("title");
    }
  });
}

function updateConnection(conn) {
  if (!conn) return;
  const online = conn.connectionState === "ONLINE";
  document.getElementById("conn-dot").classList.toggle("online", online);
  const badge = document.getElementById("robot-conn-badge");
  badge.textContent = conn.connectionState || "UNKNOWN";
  badge.classList.toggle("online", online);
}

function updatePose(pos) {
  if (!pos) return;
  robotPose = { x: pos.x ?? 0, y: pos.y ?? 0, theta: pos.theta ?? 0 };
  const mapStr = pos.mapId || "--";
  const xStr = Number(robotPose.x).toFixed(2);
  const yStr = Number(robotPose.y).toFixed(2);

  document.getElementById("val-map").textContent = mapStr;
  document.getElementById("val-x").textContent = Number(robotPose.x).toFixed(3);
  document.getElementById("val-y").textContent = Number(robotPose.y).toFixed(3);
  document.getElementById("val-theta").textContent = Number(robotPose.theta).toFixed(3);

  document.getElementById("c-xy").textContent = `(${xStr}, ${yStr})`;
  document.getElementById("c-map").textContent = `Mapa: ${mapStr}`;
  drawAllMaps();
}

function updateState(st) {
  if (!st) return;
  const bat = st.batteryState || {};
  const batText = `${bat.batteryCharge ?? "--"} %`;
  const chgText = `Cargando: ${bat.charging ? "Sí" : "No"}`;
  const modeStr = st.operatingMode || "--";
  const orderText = st.orderId || "(sin orden)";
  const lastNodeText = `Último nodo: ${st.lastNodeId || "--"}`;

  // Casual
  document.getElementById("c-battery").textContent = batText;
  document.getElementById("c-charging").textContent = chgText;
  document.getElementById("c-mode").textContent = modeStr;
  document.getElementById("c-driving").textContent = `En movimiento: ${st.driving ? "Sí" : "No"}`;
  document.getElementById("c-order").textContent = orderText;
  document.getElementById("c-last-node").textContent = lastNodeText;
  updateCasualManualState(modeStr);

  // Experto
  document.getElementById("val-battery").textContent = batText;
  document.getElementById("val-charging").textContent = chgText;
  document.getElementById("val-mode").textContent = modeStr;
  document.getElementById("val-driving").textContent = `Conduciendo: ${st.driving ? "Sí" : "No"} | Pausa: ${st.paused ? "Sí" : "No"}`;
  const safety = st.safetyState || {};
  document.getElementById("val-estop").textContent = safety.eStop || "--";
  document.getElementById("val-field").textContent = `Campo: ${safety.fieldViolation ? "Violación" : "OK"}`;
  document.getElementById("val-order").textContent = orderText;
  document.getElementById("val-last-node").textContent = lastNodeText;

  if (st.agvPosition) updatePose(st.agvPosition);

  const actBox = document.getElementById("val-actions");
  if (st.actionStates && st.actionStates.length) {
    actBox.classList.remove("empty");
    actBox.textContent = st.actionStates
      .map((a) => `${a.actionType} [${a.actionStatus}] ${a.resultDescription || ""}`)
      .join("\n");
  } else {
    actBox.classList.add("empty");
    actBox.textContent = "Sin acciones activas";
  }

  const errBox = document.getElementById("val-errors");
  if (st.errors && st.errors.length) {
    errBox.classList.remove("empty");
    errBox.textContent = st.errors
      .map((e) => `[${e.errorLevel || "err"} ${e.errorType || ""}] ${e.errorDescription || ""}`)
      .join("\n");
  } else {
    errBox.classList.add("empty");
    errBox.textContent = "Sin errores";
  }
}

function drawMapOnCanvas(canvasId) {
  const canvas = document.getElementById(canvasId);
  if (!canvas) return;
  const ctx = canvas.getContext("2d");
  const w = canvas.width;
  const h = canvas.height;
  ctx.clearRect(0, 0, w, h);

  let toPx;
  if (mapImageLoaded && mapImage.width > 0 && mapImage.height > 0) {
    const scale = Math.min(w / mapImage.width, h / mapImage.height);
    const drawW = mapImage.width * scale;
    const drawH = mapImage.height * scale;
    const offX = (w - drawW) / 2;
    const offY = (h - drawH) / 2;
    ctx.drawImage(mapImage, offX, offY, drawW, drawH);

    toPx = (x, y) => {
      const imgX = (x - MAP_META.originX) / MAP_META.resolution;
      const imgY = mapImage.height - (y - MAP_META.originY) / MAP_META.resolution;
      return [offX + imgX * scale, offY + imgY * scale];
    };
  } else {
    const scale = 55;
    const ox = 70;
    const oy = h - 70;
    toPx = (x, y) => [ox + x * scale, oy - y * scale];
  }

  for (const [name, c] of Object.entries(KNOWN_COORDS)) {
    const [px, py] = toPx(c.x, c.y);
    ctx.fillStyle = "#58a6ff";
    ctx.beginPath();
    ctx.arc(px, py, 5, 0, Math.PI * 2);
    ctx.fill();
    ctx.fillStyle = "#c9d1d9";
    ctx.font = "11px Consolas";
    ctx.fillText(name, px + 8, py + 4);
  }

  const [rx, ry] = toPx(robotPose.x, robotPose.y);
  ctx.save();
  ctx.translate(rx, ry);
  ctx.rotate(-robotPose.theta);
  ctx.fillStyle = "#2ea043";
  ctx.beginPath();
  ctx.moveTo(14, 0);
  ctx.lineTo(-10, -8);
  ctx.lineTo(-10, 8);
  ctx.closePath();
  ctx.fill();
  ctx.restore();
}

function drawAllMaps() {
  drawMapOnCanvas("map-canvas");
  drawMapOnCanvas("c-map-canvas");
}

async function init() {
  document.getElementById("choose-casual").onclick = () => showScreen("CASUAL");
  document.getElementById("choose-expert").onclick = () => showScreen("EXPERT");
  document.getElementById("btn-home").onclick = () => showScreen("HOME");

  const cfg = await (await fetch("/api/config")).json();
  document.getElementById("broker-info").textContent =
    `Broker: ${cfg.mqtt_host}:${cfg.mqtt_port} | Topic: ${cfg.base_topic}` +
    (cfg.mock_mode ? " [MODO SIMULACIÓN]" : "");
  document.getElementById("map-id-input").value = cfg.default_map_id || "";

  const expertNodes = document.getElementById("node-buttons");
  const casualNodes = document.getElementById("c-node-buttons");
  (cfg.known_nodes || []).forEach((node) => {
    const b1 = document.createElement("button");
    b1.className = "btn";
    b1.textContent = node;
    b1.onclick = () => sendOrder(node);
    expertNodes.appendChild(b1);

    const b2 = document.createElement("button");
    b2.className = "btn casual-cmd";
    b2.textContent = NODE_LABELS[node] || node;
    b2.onclick = () => sendOrder(node);
    casualNodes.appendChild(b2);
  });

  // Botones Experto
  document.getElementById("btn-pick").onclick = () => sendAction("pick");
  document.getElementById("btn-drop").onclick = () => sendAction("drop");
  document.getElementById("btn-pause").onclick = () => sendAction("startPause");
  document.getElementById("btn-resume").onclick = () => sendAction("stopPause");
  document.getElementById("btn-cancel").onclick = () => sendAction("cancelOrder");
  document.getElementById("btn-clear-log").onclick = () => {
    document.getElementById("mqtt-console").innerHTML = "";
  };

  // Botones Casual
  document.getElementById("c-btn-pick").onclick = () => sendAction("pick");
  document.getElementById("c-btn-drop").onclick = () => sendAction("drop");
  document.getElementById("c-btn-pause").onclick = () => sendAction("startPause");
  document.getElementById("c-btn-resume").onclick = () => sendAction("stopPause");
  document.getElementById("c-btn-cancel").onclick = () => sendAction("cancelOrder");

  document.getElementById("custom-order-form").onsubmit = (e) => {
    e.preventDefault();
    const val = document.getElementById("custom-node").value.trim();
    if (val) sendOrder(val);
  };

  document.getElementById("switch-map-form").onsubmit = (e) => {
    e.preventDefault();
    const mapId = document.getElementById("map-id-input").value.trim();
    if (mapId) sendAction("switchMap", [{ key: "mapId", value: mapId }]);
  };

  const proto = location.protocol === "https:" ? "wss" : "ws";
  const ws = new WebSocket(`${proto}://${location.host}/ws`);
  ws.onmessage = (ev) => {
    const msg = JSON.parse(ev.data);
    if (msg.type === "snapshot") {
      updateConnection(msg.latest.connection);
      updatePose(msg.latest.visualization?.agvPosition);
      updateState(msg.latest.state);
      return;
    }
    if (msg.type === "mqtt_rx") {
      appendLog("RX", msg.topic, msg.payload);
      if (msg.topic.endsWith("/connection")) updateConnection(msg.payload);
      if (msg.topic.endsWith("/visualization")) updatePose(msg.payload?.agvPosition);
      if (msg.topic.endsWith("/state")) updateState(msg.payload);
    }
    if (msg.type === "mqtt_tx") {
      appendLog("TX", msg.topic, msg.payload);
    }
  };

  showScreen("HOME");
}

init();
