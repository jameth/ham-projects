// ft710ctl frontend.
//
// Connects to /ws, mirrors the radio state, and dispatches user input back
// as `set` messages. Panels register render functions that read from
// `state` and update DOM nodes; render() is called after every state change.

const state = {
  scope: {},
  tuning: {},
  rx: {},
  meters: {},
};

const renderers = [];

function registerRenderer(fn) {
  renderers.push(fn);
}

function render() {
  for (const fn of renderers) {
    try {
      fn(state);
    } catch (err) {
      console.error("renderer threw:", err);
    }
  }
  const dump = document.getElementById("state-dump");
  if (dump) dump.textContent = JSON.stringify(state, null, 2);
}

// ---- WebSocket plumbing --------------------------------------------------

let ws = null;
let reconnectDelay = 500;
const RECONNECT_MAX = 5000;
const pendingRequests = new Map(); // request_id → {field, resolve, reject, timeout}

function setBanner(port_state) {
  const banner = document.getElementById("port-banner");
  if (!banner) return;
  banner.classList.remove(
    "banner--connected",
    "banner--disconnected",
    "banner--connecting",
  );
  banner.classList.add(`banner--${port_state}`);
  banner.dataset.state = port_state;
  const label = banner.querySelector(".banner__label");
  if (label) {
    label.textContent =
      port_state === "connected" ? "connected" :
      port_state === "disconnected" ? "disconnected (retrying…)" :
      "connecting…";
  }
}

function applySnapshot(snap) {
  Object.assign(state.scope, snap.scope || {});
  Object.assign(state.tuning, snap.tuning || {});
  Object.assign(state.rx, snap.rx || {});
  Object.assign(state.meters, snap.meters || {});
}

function applyPatch(field, value) {
  // Composite deltas that don't map 1:1 onto a state leaf:
  if (field === "tuning.clar") {
    state.tuning.clar_rx_enabled = value.rx;
    state.tuning.clar_tx_enabled = value.tx;
    return;
  }
  const [section, ...rest] = field.split(".");
  const path = rest.join(".");
  if (!state[section]) state[section] = {};
  state[section][path] = value;
}

function handleMessage(msg) {
  switch (msg.op) {
    case "snapshot":
      applySnapshot(msg.state);
      render();
      break;
    case "patch":
      applyPatch(msg.field, msg.value);
      render();
      break;
    case "port":
      setBanner(msg.state);
      break;
    case "ack": {
      const p = pendingRequests.get(msg.request_id);
      if (p) {
        clearTimeout(p.timeout);
        p.resolve();
        pendingRequests.delete(msg.request_id);
      }
      break;
    }
    case "error": {
      console.warn("set error:", msg);
      const p = pendingRequests.get(msg.request_id);
      if (p) {
        clearTimeout(p.timeout);
        p.reject(new Error(msg.reason || "unknown error"));
        pendingRequests.delete(msg.request_id);
      }
      break;
    }
    default:
      console.warn("unknown op:", msg);
  }
}

function connect() {
  setBanner("connecting");
  const proto = location.protocol === "https:" ? "wss" : "ws";
  ws = new WebSocket(`${proto}://${location.host}/ws`);
  ws.addEventListener("open", () => {
    reconnectDelay = 500;
  });
  ws.addEventListener("message", (ev) => {
    let msg;
    try {
      msg = JSON.parse(ev.data);
    } catch (err) {
      console.error("bad JSON from ws:", err);
      return;
    }
    handleMessage(msg);
  });
  ws.addEventListener("close", () => {
    setBanner("disconnected");
    for (const p of pendingRequests.values()) {
      clearTimeout(p.timeout);
      p.reject(new Error("socket closed"));
    }
    pendingRequests.clear();
    // Walk the banner through "connecting" before the next attempt opens,
    // so the user can see the retry sequence visually.
    setTimeout(() => {
      setBanner("connecting");
      connect();
    }, reconnectDelay);
    reconnectDelay = Math.min(RECONNECT_MAX, reconnectDelay * 2);
  });
  ws.addEventListener("error", (ev) => {
    console.warn("ws error:", ev);
  });
}

let nextRequestId = 1;

function sendSet(field, value) {
  if (!ws || ws.readyState !== WebSocket.OPEN) {
    return Promise.reject(new Error("socket not open"));
  }
  const request_id = `r${nextRequestId++}`;
  const msg = { op: "set", field, request_id };
  if (value !== undefined) msg.value = value;
  return new Promise((resolve, reject) => {
    const timeout = setTimeout(() => {
      pendingRequests.delete(request_id);
      reject(new Error("set timed out"));
    }, 5000);
    pendingRequests.set(request_id, { field, resolve, reject, timeout });
    ws.send(JSON.stringify(msg));
  });
}

// ---- Field binding helpers ----------------------------------------------
//
// Each data-field element binds bidirectionally:
//   * State patches push into the DOM via render().
//   * User input fires sendSet(field, coerced_value).

function getFieldValue(field) {
  let cur = state;
  for (const part of field.split(".")) {
    if (cur === null || cur === undefined || typeof cur !== "object") return undefined;
    cur = cur[part];
  }
  return cur;
}

function coerceFromInput(el) {
  if (el.type === "checkbox") return el.checked;
  // MHz → Hz on the way out for frequency inputs.
  if (el.dataset.coerce === "mhz") {
    const mhz = Number(el.value);
    return Number.isFinite(mhz) ? Math.round(mhz * 1_000_000) : el.value;
  }
  if (el.type === "number" || el.type === "range") {
    const n = Number(el.value);
    return Number.isFinite(n) ? n : el.value;
  }
  // <select> with numeric option values: keep numeric.
  if (el.tagName === "SELECT") {
    const v = el.value;
    const n = Number(v);
    return /^[+-]?\d+(\.\d+)?$/.test(v) && Number.isFinite(n) ? n : v;
  }
  return el.value;
}

function pushIntoElement(el, value) {
  if (value === null || value === undefined) return;
  if (el.type === "checkbox") {
    el.checked = Boolean(value);
    return;
  }
  if (document.activeElement === el) {
    return;  // don't clobber while the user is interacting
  }
  if (el.dataset.coerce === "mhz") {
    el.value = (Number(value) / 1_000_000).toFixed(6);
    return;
  }
  el.value = String(value);
}

// Trailing throttle for range sliders: a drag fires dozens of input events;
// each set becomes two serial frames, so unthrottled drags queue seconds of
// traffic behind a moving target. The final value always gets sent.
const SLIDER_SEND_INTERVAL_MS = 125;

function makeThrottledSender(field) {
  let timer = null;
  let lastSent = 0;
  let pendingValue;
  const fire = () => {
    timer = null;
    lastSent = Date.now();
    sendSet(field, pendingValue).catch((err) => {
      console.warn(`set ${field}=${pendingValue} failed:`, err.message);
    });
  };
  return (value) => {
    pendingValue = value;
    if (timer !== null) return;
    const wait = Math.max(0, SLIDER_SEND_INTERVAL_MS - (Date.now() - lastSent));
    timer = setTimeout(fire, wait);
  };
}

function bindDataFieldElements() {
  document.querySelectorAll("[data-field]").forEach((el) => {
    if (el.classList.contains("radio-group")) return;  // handled below
    const field = el.dataset.field;
    if (el.type === "range") {
      const send = makeThrottledSender(field);
      el.addEventListener("input", () => send(coerceFromInput(el)));
      return;
    }
    // Everything else (selects, checkboxes, number/text inputs) commits on
    // "change" — number inputs must not retune per keystroke while typing.
    el.addEventListener("change", () => {
      const value = coerceFromInput(el);
      sendSet(field, value).catch((err) => {
        console.warn(`set ${field}=${value} failed:`, err.message);
      });
    });
  });

  // Radio-group button widgets: clicking a button sends its data-value.
  document.querySelectorAll(".radio-group[data-field]").forEach((group) => {
    const field = group.dataset.field;
    group.querySelectorAll("button[data-value]").forEach((btn) => {
      btn.addEventListener("click", () => {
        const value = btn.dataset.value;
        sendSet(field, value).catch((err) => {
          console.warn(`set ${field}=${value} failed:`, err.message);
        });
      });
    });
  });

  // Action buttons send a fire-and-forget set with no value (e.g. swap_vfo).
  document.querySelectorAll("[data-action]").forEach((btn) => {
    btn.addEventListener("click", () => {
      const field = btn.dataset.action;
      sendSet(field, undefined).catch((err) => {
        console.warn(`action ${field} failed:`, err.message);
      });
    });
  });
}

function renderDataFieldElements() {
  document.querySelectorAll("[data-field]").forEach((el) => {
    if (el.dataset.setOnly === "true") return;
    if (el.classList.contains("radio-group")) return;
    const value = getFieldValue(el.dataset.field);
    pushIntoElement(el, value);
  });
}

// AGC's Set form has 5 options, the Answer maps AUTO → AUTO_FAST/MID/SLOW.
// When state holds an AUTO_* value, highlight the AUTO button.
const AGC_AUTO_REPORTS = new Set(["AUTO_FAST", "AUTO_MID", "AUTO_SLOW"]);

function renderRadioGroups() {
  document.querySelectorAll(".radio-group[data-field]").forEach((group) => {
    const field = group.dataset.field;
    let value = getFieldValue(field);
    if (group.dataset.setAs === "AgcSet" && AGC_AUTO_REPORTS.has(value)) {
      value = "AUTO";
    }
    group.querySelectorAll("button[data-value]").forEach((btn) => {
      btn.classList.toggle("active", btn.dataset.value === value);
    });
  });
}

registerRenderer(renderRadioGroups);

// Scope: keep the ref-level display label in sync with the slider.
function renderScopeRefDisplay() {
  const slider = document.getElementById("scope-ref");
  const display = document.getElementById("scope-ref-display");
  if (slider && display) {
    const v = Number(slider.value);
    display.textContent = `${v >= 0 ? "+" : ""}${v.toFixed(1)} dB`;
  }
}

// Meters: render bar meters from raw 0..255 readings.
const METER_BARS = [
  ["meters-smeter-fill", "meters-smeter-display", "smeter_raw"],
  ["meters-swr-fill", "meters-swr-display", "swr_raw"],
  ["meters-po-fill", "meters-po-display", "po_raw"],
  ["meters-alc-fill", "meters-alc-display", "alc_raw"],
];

function renderMeterBars() {
  for (const [fillId, displayId, key] of METER_BARS) {
    const fill = document.getElementById(fillId);
    const display = document.getElementById(displayId);
    const raw = state.meters[key];
    if (fill) {
      const pct = raw == null ? 0 : Math.min(100, Math.max(0, (raw / 255) * 100));
      fill.style.width = `${pct.toFixed(1)}%`;
    }
    if (display) {
      display.textContent = raw == null ? "—" : String(raw);
    }
  }
}

registerRenderer(renderMeterBars);

// Filter width: SH P3 is an index whose bandwidth depends on the mode group
// (CAT manual Table 3). Label the options in Hz where the table defines one.
const SH_BANDWIDTH_HZ = {
  ssb: [null, 300, 400, 600, 850, 1100, 1200, 1500, 1650, 1800, 1950, 2100,
        2250, 2400, 2450, 2500, 2600, 2700, 2800, 2900, 3000, 3200, 3500, 4000],
  cw:  [null, 50, 100, 150, 200, 250, 300, 350, 400, 450, 500, 600,
        800, 1200, 1400, 1700, 2000, 2400, 3000, 3200, 3500, 4000, null, null],
};
const SH_MODE_GROUP = {
  LSB: "ssb", USB: "ssb",
  CW_U: "cw", CW_L: "cw", DATA_L: "cw", DATA_U: "cw", PSK: "cw",
};

function renderFilterWidthLabels() {
  const sel = document.getElementById("rx-filter-width");
  if (!sel) return;
  const table = SH_BANDWIDTH_HZ[SH_MODE_GROUP[state.tuning.mode]] || null;
  sel.querySelectorAll("option").forEach((opt) => {
    const idx = Number(opt.value);
    const hz = table ? table[idx] : null;
    opt.textContent =
      idx === 0 ? "0 (default)" : hz != null ? `${hz} Hz` : String(idx);
  });
}

registerRenderer(renderFilterWidthLabels);

registerRenderer(renderDataFieldElements);
registerRenderer(renderScopeRefDisplay);

// ---- Boot ----------------------------------------------------------------

window.addEventListener("DOMContentLoaded", () => {
  bindDataFieldElements();
  connect();
});

// Expose hooks for panel modules (Task 37+).
window.ft710 = { state, registerRenderer, sendSet };
