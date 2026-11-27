"use strict";
// SonoGuide research workstation front-end (no build step, no external dependencies).
const $ = (id) => document.getElementById(id);
const api = async (url, opts = {}) => {
  const r = await fetch(url, opts.body && !(opts.body instanceof FormData)
    ? { ...opts, headers: { "Content-Type": "application/json" }, body: JSON.stringify(opts.body) } : opts);
  if (!r.ok) throw new Error((await r.text()) || r.statusText);
  return r.json();
};
const fmt = (v, d = 2) => (v === null || v === undefined || Number.isNaN(v)) ? "–" : (typeof v === "number" ? v.toFixed(d) : String(v));
const pct = (v, d = 1) => (v === null || v === undefined) ? "–" : (100 * v).toFixed(d) + "%";
const ci = (c, f = pct) => c ? `${f(c[0])}–${f(c[1])}` : "";
const esc = (s) => String(s ?? "").replace(/[&<>"]/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" }[c]));
const chip = (s, t) => `<span class="chip ${s}">${esc(t || s.replace("_", " "))}</span>`;
const loadImg = (b64) => new Promise((res) => { const i = new Image(); i.onload = () => res(i); i.src = "data:image/png;base64," + b64; });

// ------------------------------------------------------------------ tabs & mode badge
function setMode(m) { const b = $("modeBadge"); b.className = "mode " + m; b.textContent = m.toUpperCase(); }
const tabLoaders = {};
document.querySelectorAll("nav a").forEach((a) => a.addEventListener("click", () => {
  document.querySelectorAll("nav a").forEach((x) => x.classList.remove("active"));
  document.querySelectorAll(".tab").forEach((x) => x.classList.remove("active"));
  a.classList.add("active"); $("tab-" + a.dataset.tab).classList.add("active");
  setMode(a.dataset.tab === "sim" || a.dataset.tab === "train" ? "simulation" : "recorded");
  if (tabLoaders[a.dataset.tab]) tabLoaders[a.dataset.tab]();
}));

// ------------------------------------------------------------------ small chart helpers
function lineChart(cv, series, opts = {}) {
  const c = cv.getContext("2d"), W = cv.width, H = cv.height, P = 28;
  c.fillStyle = "#0a0e13"; c.fillRect(0, 0, W, H);
  const n = Math.max(...series.map((s) => s.data.length), 2);
  const ymin = opts.ymin ?? 0, ymax = opts.ymax ?? 1;
  const X = (i) => P + (W - P - 8) * i / Math.max(1, (opts.n || n) - 1), Y = (v) => H - 16 - (H - 26) * (v - ymin) / (ymax - ymin);
  c.strokeStyle = "#243041"; c.lineWidth = 1; c.fillStyle = "#7d8ea3"; c.font = "10px sans-serif";
  for (const t of opts.ticks || [ymin, (ymin + ymax) / 2, ymax]) { c.beginPath(); c.moveTo(P, Y(t)); c.lineTo(W - 8, Y(t)); c.stroke(); c.fillText(fmt(t, opts.dec ?? 1), 2, Y(t) + 3); }
  (opts.bands || []).forEach((b) => { c.fillStyle = b.color; b.data.forEach((v, i) => { if (v) c.fillRect(X(i) - 1, 10, Math.max(2, X(1) - X(0)), H - 26); }); });
  series.forEach((s) => {
    c.strokeStyle = s.color; c.lineWidth = s.width || 1.5; c.setLineDash(s.dash || []); c.beginPath();
    let started = false;
    s.data.forEach((v, i) => { if (v === null || v === undefined) { started = false; return; } if (!started) { c.moveTo(X(i), Y(v)); started = true; } else c.lineTo(X(i), Y(v)); });
    c.stroke(); c.setLineDash([]);
  });
  (opts.marks || []).forEach((m) => { c.fillStyle = m.color; m.data.forEach((v, i) => { if (v) c.fillRect(X(i) - 1, H - 14, 3, 4); }); });
  if (opts.cursor !== undefined) { c.strokeStyle = "#fff"; c.beginPath(); c.moveTo(X(opts.cursor), 8); c.lineTo(X(opts.cursor), H - 16); c.stroke(); }
  let lx = P + 4; (opts.legend || series).forEach((s) => { c.fillStyle = s.color; c.fillRect(lx, 2, 10, 3); c.fillStyle = "#a9b8c9"; c.fillText(s.label || "", lx + 13, 7); lx += 14 + c.measureText(s.label || "").width + 10; });
}
const bars = (obj, opts = {}) => Object.entries(obj).sort((a, b) => opts.sort ? b[1] - a[1] : 0).map(([k, v]) =>
  `<div class="bar"><span class="lbl">${esc(k)}</span><span class="trk"><span class="fill" style="width:${Math.max(0, Math.min(1, v)) * 100}%;background:${opts.color || "var(--acc)"}"></span></span><span class="val">${fmt(v)}</span></div>`).join("");
const table = (rows, cols) => `<table><thead><tr>${cols.map((c) => `<th>${esc(c[1])}</th>`).join("")}</tr></thead><tbody>${rows.map((r) => `<tr>${cols.map((c) => `<td>${c[2] ? c[2](r[c[0]], r) : esc(r[c[0]])}</td>`).join("")}</tr>`).join("")}</tbody></table>`;

// ------------------------------------------------------------------ status
api("/api/status").then((s) => { $("ver").textContent = "v" + s.version + " · research prototype"; }).catch(() => {});

// ================================================================== ACQUISITION
const A = { sid: null, n: 0, i: 0, playing: false, timer: null, fps: 10 };
async function loadSources() {
  const src = await api("/api/sources");
  $("srcSel").innerHTML = src.map((s) => `<option value="${esc(s.uri)}" title="${esc(s.description)}">${s.kind === "demo" ? "Demo: " : "Upload: "}${esc(s.name)}</option>`).join("") || "<option value=''>(no sources — run scripts/make_demo_data.py)</option>";
}
$("upFile").addEventListener("change", async (e) => {
  const f = e.target.files[0]; if (!f) return;
  const fd = new FormData(); fd.append("file", f);
  const r = await api("/api/upload", { method: "POST", body: fd });
  await loadSources(); $("srcSel").value = r.uri;
});
$("openSrc").addEventListener("click", async () => {
  const uri = $("srcSel").value; if (!uri) return;
  stopPlay();
  try {
    const r = await api("/api/session", { method: "POST", body: { source: uri } });
    A.sid = r.id; A.n = r.n_frames; A.i = 0;
    const fr = r.describe.metadata.frame_rate; A.fps = (fr && fr.value) ? Math.min(30, fr.value) : 10;
    $("frameSlider").max = A.n - 1; ["playBtn", "prevBtn", "nextBtn", "frameSlider", "exportBtn", "reportBtn"].forEach((k) => $(k).disabled = false);
    $("srcInfo").textContent = `${r.describe.name} · ${A.n} frames · ${r.describe.type}`;
    renderMeta(r.describe.metadata);
    await showFrame(0);
  } catch (err) { alert(err.message); }
});
function renderMeta(md) {
  const rows = Object.entries(md).filter(([k]) => k !== "extra").map(([k, v]) =>
    `<div>${esc(k)}</div><div>${chip(v.provenance === "known" ? "pass" : v.provenance === "estimated" ? "uncertain" : "not_assessed", v.provenance)} ${v.value !== null ? esc(JSON.stringify(v.value)).slice(0, 60) + " " + esc(v.unit) : ""} <span class="muted small">${esc(v.source)}</span></div>`).join("");
  $("meta").innerHTML = `<div class="kv">${rows}</div>`;
}
async function showFrame(i) {
  if (!A.sid) return;
  A.i = Math.max(0, Math.min(A.n - 1, i));
  const r = await api(`/api/session/${A.sid}/frame/${A.i}`);
  $("frameSlider").value = A.i; $("frameLbl").textContent = `${A.i + 1}/${A.n}`;
  await drawAcq(r); renderAnalysis(r); drawTimeline();
}
async function drawAcq(r) {
  const cv = $("acqCanvas"), c = cv.getContext("2d"); const img = await loadImg(r.image_png);
  const s = Math.min(cv.width / img.width, cv.height / img.height), w = img.width * s, h = img.height * s, ox = (cv.width - w) / 2, oy = (cv.height - h) / 2;
  c.fillStyle = "#000"; c.fillRect(0, 0, cv.width, cv.height); c.drawImage(img, ox, oy, w, h);
  if ($("ovSeg").checked && r.segmentation && r.segmentation.ellipse && r.segmentation.ellipse.ok) {
    const e = r.segmentation.ellipse, L = r.segmentation.landmarks;
    c.save(); c.translate(ox + e.cx * s, oy + e.cy * s); c.rotate(e.angle_deg * Math.PI / 180);
    c.strokeStyle = "rgba(79,179,255,.9)"; c.lineWidth = 2; c.beginPath(); c.ellipse(0, 0, e.major / 2 * s, e.minor / 2 * s, 0, 0, 2 * Math.PI); c.stroke(); c.restore();
    const ln = (a, b, col) => { c.strokeStyle = col; c.setLineDash([5, 4]); c.beginPath(); c.moveTo(ox + L[a][0] * s, oy + L[a][1] * s); c.lineTo(ox + L[b][0] * s, oy + L[b][1] * s); c.stroke(); c.setLineDash([]); };
    ln("ofd_1", "ofd_2", "#f5b942"); ln("bpd_1", "bpd_2", "#3ecf8e");
    c.fillStyle = "rgba(0,0,0,.6)"; c.fillRect(6, cv.height - 44, 300, 38); c.fillStyle = "#cfe3f5"; c.font = "11px sans-serif";
    const bio = r.segmentation.biometry_mm;
    c.fillText(`Skull ellipse (U-Net, HC18-trained) · conf ${fmt(r.segmentation.mean_confidence)}`, 12, cv.height - 30);
    c.fillText(bio ? `HC ${fmt(bio.hc, 1)} mm · BPD(o-o) ${fmt(bio.bpd_outer_outer, 1)} mm — research estimate` : "Pixel spacing unknown: no mm measurements", 12, cv.height - 15);
  }
  if (r.reliability && r.reliability.abstain) { c.strokeStyle = "#8a96a8"; c.lineWidth = 4; c.strokeRect(2, 2, cv.width - 4, cv.height - 4); c.fillStyle = "#c3ccd6"; c.font = "bold 12px sans-serif"; c.fillText("ABSTAINING — see reliability panel", 12, 20); }
}
function renderGuidance(el, g) {
  el.innerHTML = g.messages.map((m) => `<div class="msg ${m.abstained ? "abstained" : ""}"><div class="lv">Level ${m.level}${m.abstained ? " · abstained" : ""}</div>${esc(m.text)}${m.reason ? `<div class="why">${esc(m.reason)}</div>` : ""}</div>`).join("");
}
function renderAnalysis(r) {
  renderGuidance($("guidance"), r.guidance);
  if (r.view) { $("viewBars").innerHTML = bars(r.view.plane_probs, { sort: true }) + `<div class="muted small" style="margin-top:6px">Brain sub-plane (if brain view):</div>` + bars(r.view.brain_probs, { color: "#8a7dff" }); $("modelVer").textContent = r.view.model_version; }
  else $("viewBars").innerHTML = `<span class="muted">No view prediction (unsupported input or model missing).</span>`;
  const rl = r.reliability;
  $("reliab").innerHTML = `<div class="kv"><div>Decision</div><div>${rl.abstain ? chip("abst", "ABSTAIN") : chip("pass", "assessable")}</div>
    <div>Calibrated confidence</div><div>${fmt(rl.confidence)}</div>
    <div>OOD (energy)</div><div>${rl.ood ? (rl.ood.energy ? chip("fail", "flagged") : chip("pass", "ok")) : "–"} <span class="muted small">${r.view ? fmt(r.view.ood_scores.energy) : ""}</span></div>
    <div>OOD (Mahalanobis)</div><div>${rl.ood ? (rl.ood.mahalanobis ? chip("fail", "flagged") : chip("pass", "ok")) : "–"} <span class="muted small">${r.view ? fmt(r.view.ood_scores.mahalanobis, 0) : ""}</span></div>
    <div>FOV estimate</div><div>${r.fov.reliable ? "reliable" : chip("uncertain", "unreliable")} <span class="muted small">${esc(r.fov.method)}</span></div></div>
    ${rl.reasons.length ? `<div class="why small">${rl.reasons.map(esc).join("<br>")}</div>` : ""}`;
  const ad = r.adequacy;
  $("adequacy").innerHTML = ad ? `<div style="margin-bottom:6px">Overall (assessed criteria): ${ad.adequate === true ? chip("pass", "met") : ad.adequate === false ? chip("fail", "not met") : chip("uncertain", "uncertain")}</div>
    <table>${ad.criteria.map((c) => `<tr><td>${chip(c.status)}</td><td>${esc(c.description)}<div class="muted small">${esc(c.evidence)}</div></td></tr>`).join("")}</table>` : "–";
  const t = r.technical;
  $("tech").innerHTML = `<div class="kv">${["echo_fill", "median_level", "saturation", "contrast", "sharpness", "noise", "penetration", "shadow_fraction", "motion"].map((k) => `<div>${k}</div><div class="mono">${fmt(t[k], k === "sharpness" ? 4 : 2)}</div>`).join("")}</div>
    <div style="margin-top:4px">${t.flags.length ? t.flags.map((f) => `<span class="flag">⚑ ${esc(f)}</span>`).join(" ") : '<span class="muted small">no technical flags</span>'}</div>`;
  const tp = r.temporal;
  $("temporal").innerHTML = `<div class="kv"><div>Target prob (raw / smoothed)</div><div class="mono">${fmt(tp.target_prob)} / ${fmt(tp.smoothed_target_prob)}</div>
    <div>Target acquired (hysteresis)</div><div>${tp.acquired ? chip("pass", tp.persistent ? "persistent" : "transient") : chip("not_assessed", "no")}</div>
    <div>Current run</div><div>${tp.current_run_frames} frames ${tp.current_run_s !== null ? "(" + fmt(tp.current_run_s, 1) + " s)" : ""}</div>
    <div>Fraction adequate</div><div>${pct(tp.fraction_adequate)}</div><div>Stability</div><div>${fmt(tp.stability)}</div>
    <div>Level-2 trend</div><div>${esc(r.trend.trend)} ${r.trend.delta_logodds !== null ? "(Δ " + fmt(r.trend.delta_logodds) + ")" : ""}</div></div>`;
}
async function drawTimeline() {
  if (!A.sid) return;
  const t = await api(`/api/session/${A.sid}/timeline`);
  lineChart($("timeline"), [{ data: t.target_prob, color: "#4fb3ff", label: "raw P(TT)", width: 1 }, { data: t.smoothed, color: "#3ecf8e", label: "smoothed", width: 2 }],
    { n: t.n_frames, bands: [{ data: t.acquired, color: "rgba(62,207,142,.12)" }], marks: [{ data: t.abstain, color: "#8a96a8" }], cursor: A.i });
}
function stopPlay() { A.playing = false; clearTimeout(A.timer); $("playBtn").textContent = "▶ Play"; }
async function playLoop() { if (!A.playing) return; if (A.i >= A.n - 1) { stopPlay(); return; } await showFrame(A.i + 1); A.timer = setTimeout(playLoop, 1000 / (A.fps * +$("speedSel").value)); }
$("playBtn").addEventListener("click", () => { if (A.playing) stopPlay(); else { A.playing = true; $("playBtn").textContent = "❚❚ Pause"; playLoop(); } });
$("prevBtn").addEventListener("click", () => showFrame(A.i - 1)); $("nextBtn").addEventListener("click", () => showFrame(A.i + 1));
$("frameSlider").addEventListener("change", (e) => showFrame(+e.target.value));
$("ovSeg").addEventListener("change", () => showFrame(A.i));
$("exportBtn").addEventListener("click", () => window.open(`/api/session/${A.sid}/export`));
$("reportBtn").addEventListener("click", () => window.open(`/api/session/${A.sid}/report`));
loadSources();

// ================================================================== SIMULATOR (shared renderer)
const KEYMAP = { a: 1, d: 0, w: 2, s: 3, e: 4, q: 5, r: 6, f: 7, c: 8, z: 9 };
async function drawSim(cv, p, showContours, showGT = true) {
  const c = cv.getContext("2d"); const img = await loadImg(p.image_png);
  c.drawImage(img, 0, 0, cv.width, cv.height);
  if (showContours && p.contours) {
    const sc = cv.width / img.width;
    const col = { skull: "#4fb3ff", thalamus: "#3ecf8e", csp: "#f5b942", cerebellum: "#ff6b6b", lateral_ventricle: "#c78bff", choroid_plexus: "#ff9ff3", orbit: "#ffa94d" };
    Object.entries(p.contours).forEach(([k, polys]) => { c.strokeStyle = col[k] || "#fff"; c.lineWidth = 1.2; polys.forEach((pl) => { c.beginPath(); pl.forEach(([x, y], j) => j ? c.lineTo(x * sc, y * sc) : c.moveTo(x * sc, y * sc)); c.closePath(); c.stroke(); }); });
    let y = 14; c.font = "10px sans-serif"; Object.keys(p.contours).forEach((k) => { c.fillStyle = col[k]; c.fillText(k, 6, y); y += 12; });
  }
  c.fillStyle = "rgba(0,0,0,.55)"; c.fillRect(cv.width - 150, cv.height - 22, 146, 18); c.fillStyle = "#d3b8ff"; c.font = "10px sans-serif"; c.fillText("SIMULATED — synthetic phantom", cv.width - 146, cv.height - 9);
}
function drawProbe(cv, p) {
  const c = cv.getContext("2d"), W = cv.width, H = cv.height, S = W / 200; // 200 mm field
  const X = (x) => W / 2 + x * S, Y = (y) => H / 2 + y * S;
  c.fillStyle = "#0a0e13"; c.fillRect(0, 0, W, H); c.strokeStyle = "#1b2633";
  for (let g = -100; g <= 100; g += 20) { c.beginPath(); c.moveTo(X(g), 0); c.lineTo(X(g), H); c.stroke(); c.beginPath(); c.moveTo(0, Y(g)); c.lineTo(W, Y(g)); c.stroke(); }
  // fetal head (projection) and its superior axis
  const hc = p.head_center, ax = p.head_axes;
  c.fillStyle = "rgba(245,185,66,.18)"; c.beginPath(); c.arc(X(hc[0]), Y(hc[1]), (p.bpd_mm / 2) * S, 0, 2 * Math.PI); c.fill();
  c.strokeStyle = "#f5b942"; c.beginPath(); c.moveTo(X(hc[0]), Y(hc[1])); c.lineTo(X(hc[0] + 25 * ax[2][0]), Y(hc[1] + 25 * ax[2][1])); c.stroke();
  c.fillStyle = "#f5b942"; c.font = "10px sans-serif"; c.fillText(`fetal head (depth ${hc[2].toFixed(0)} mm)`, X(hc[0]) + 8, Y(hc[1]) - 8);
  const footprint = (pose, col, dashed) => {
    const a = pose.psi * Math.PI / 180, ux = Math.cos(a), uy = Math.sin(a), ex = -Math.sin(a), ey = Math.cos(a), L = 22, Wd = 6;
    c.strokeStyle = col; c.lineWidth = 2; c.setLineDash(dashed ? [4, 3] : []);
    c.beginPath(); [[-L, -Wd], [L, -Wd], [L, Wd], [-L, Wd]].forEach(([u, e], k) => { const x = pose.x + u * ux + e * ex, y = pose.y + u * uy + e * ey; k ? c.lineTo(X(x), Y(y)) : c.moveTo(X(x), Y(y)); }); c.closePath(); c.stroke();
    c.fillStyle = col; c.beginPath(); c.arc(X(pose.x + L * ux), Y(pose.y + L * uy), 3, 0, 2 * Math.PI); c.fill(); // marker end
    // tilt indicator: beam direction projected
    const t = Math.sin(pose.phi * Math.PI / 180) * 40;
    c.beginPath(); c.moveTo(X(pose.x), Y(pose.y)); c.lineTo(X(pose.x - t * ex), Y(pose.y - t * ey)); c.stroke(); c.setLineDash([]);
  };
  footprint(p.target_pose, "rgba(62,207,142,.8)", true);
  footprint(p.pose, "#4fb3ff", false);
  c.fillStyle = "#a9b8c9"; c.fillText("solid: probe (dot = marker end, line = tilt) · dashed: TT target pose", 6, H - 6);
}
function renderSimPanels(p, gEl, gtEl, showGT = true) {
  renderGuidance(gEl, p.guidance);
  if (!gtEl) return;
  if (!showGT) { gtEl.innerHTML = '<span class="muted">Hidden during exercise.</span>'; return; }
  gtEl.innerHTML = `<div class="kv"><div>Plane angle error</div><div class="mono">${fmt(p.errors.plane_angle_deg, 1)}°</div><div>Out-of-plane offset</div><div class="mono">${fmt(p.errors.plane_offset_mm, 1)} mm</div>
    <div>Adequate (GT)</div><div>${p.adequate ? chip("pass", "yes") : chip("fail", "no")}</div><div>Step</div><div>${p.step}</div></div>
    <table style="margin-top:6px">${p.guidance.messages.length && Object.entries(p.criteria).map(([k, v]) => `<tr><td>${chip(v ? "pass" : "fail")}</td><td>${esc(({plane_angle_ok: "Plane within 8° of TT", plane_offset_ok: "Offset within 3 mm", head_fully_in_fov: "Whole skull in view", thalami_visible: "Thalami visible", csp_visible: "CSP visible", cerebellum_absent: "Cerebellum not visible"})[k] || k.replace(/_/g, " "))}</td></tr>`).join("")}</table>
    ${p.policy && p.policy.estimate ? `<div class="muted small" style="margin-top:6px">Policy (${esc(p.policy_name)}) estimate: ${esc(JSON.stringify(p.policy.estimate, (k, v) => typeof v === "number" ? +v.toFixed(2) : v)).slice(0, 260)}</div>` : ""}`;
}
function actionButtons(el, p, cb) {
  if (el.dataset.ready) return; el.dataset.ready = 1;
  el.innerHTML = p.actions.map((a) => `<button data-a="${a.id}" title="${esc(a.name)}">${esc(a.text)}</button>`).join("");
  el.querySelectorAll("button").forEach((b) => b.addEventListener("click", () => cb(+b.dataset.a)));
}
const S = { sid: null, p: null };
async function simUpdate(p) {
  S.p = p; S.sid = p.id;
  await drawSim($("simCanvas"), p, $("simOv").checked); drawProbe($("probeCanvas"), p); renderSimPanels(p, $("simGuidance"), $("simGT"));
  actionButtons($("simActions"), p, simAct);
  lineChart($("simChart"), [{ data: p.trail.map((h) => Math.min(60, h.angle)), color: "#4fb3ff", label: "angle (°)" }, { data: p.trail.map((h) => Math.min(60, h.dist)), color: "#f5b942", label: "offset (mm)" }], { ymin: 0, ymax: 60, ticks: [0, 8, 30, 60], dec: 0 });
}
async function simAct(a) { if (!S.sid) return; simUpdate(await api(`/api/sim/${S.sid}/action`, { method: "POST", body: { action: a } })); }
$("simNew").addEventListener("click", async () => simUpdate(await api("/api/sim/new", { method: "POST", body: { policy: $("simPolicy").value } })));
$("simAuto1").addEventListener("click", async () => S.sid && simUpdate(await api(`/api/sim/${S.sid}/auto?steps=1`, { method: "POST" })));
$("simAuto10").addEventListener("click", async () => S.sid && simUpdate(await api(`/api/sim/${S.sid}/auto?steps=10`, { method: "POST" })));
$("simOv").addEventListener("change", () => S.p && drawSim($("simCanvas"), S.p, $("simOv").checked));
document.addEventListener("keydown", (e) => {
  if (e.target.tagName === "INPUT") return;
  const k = KEYMAP[e.key.toLowerCase()]; if (k === undefined) return;
  if ($("tab-sim").classList.contains("active")) simAct(k);
  else if ($("tab-train").classList.contains("active")) trMove(k);
});
tabLoaders.sim = async () => { if (!S.sid) simUpdate(await api("/api/sim/new", { method: "POST", body: { policy: $("simPolicy").value } })); };

// ================================================================== TRAINING
const T = { aid: null, ex: null };
api("/api/training/exercises").then((ex) => { $("exSel").innerHTML = Object.entries(ex).map(([k, v]) => `<option value="${k}">${esc(v.title)}</option>`).join(""); });
async function trRender(p) {
  T.aid = p.id; T.ex = p.exercise || T.ex;
  await drawSim($("trCanvas"), p, false);
  const lv = T.ex.guidance_levels;
  const g = { messages: p.guidance.messages.filter((m) => lv.includes(m.level)) };
  if (!g.messages.length) $("trGuidance").innerHTML = '<span class="muted">Unguided assessment — no feedback until submission.</span>'; else renderGuidance($("trGuidance"), g);
  actionButtons($("trActions"), p, trMove);
  $("trStatus").textContent = `${T.ex.title} · moves: ${p.step}`;
}
async function trMove(a) { if (!T.aid) return; trRender(await api(`/api/training/${T.aid}/move`, { method: "POST", body: { action: a } })); }
$("trStart").addEventListener("click", async () => {
  const learner = $("learner").value.trim() || "anonymous";
  const p = await api("/api/training/start", { method: "POST", body: { learner, exercise: $("exSel").value } });
  $("trSubmit").disabled = false; $("trResult").innerHTML = ""; await trRender(p);
  // target example: a fresh simulator episode placed at its TT target
  const ex = await api("/api/sim/new", { method: "POST", body: { subject_seed: 1234, seed: 1 } });
  const tgt = await api(`/api/sim/${ex.id}/auto?steps=50`, { method: "POST" });
  drawSim($("trTarget"), tgt, true);
  loadProgress(learner);
});
$("trSubmit").addEventListener("click", async () => {
  const s = await api(`/api/training/${T.aid}/submit`, { method: "POST" });
  $("trSubmit").disabled = true;
  $("trResult").innerHTML = `<div class="kv"><div>Success (GT criteria met at submission)</div><div>${s.success ? chip("pass", "yes") : chip("fail", "no")}</div>
    <div>Final plane angle</div><div>${fmt(s.final_plane_angle_deg, 1)}°</div><div>Final offset</div><div>${fmt(s.final_plane_offset_mm, 1)} mm</div>
    <div>Moves</div><div>${s.moves}</div><div>Reversal rate</div><div>${pct(s.reversal_rate)}</div><div>Time</div><div>${fmt(s.time_s, 0)} s</div></div><div class="muted small">${esc(s.note)}</div>`;
  loadProgress($("learner").value.trim() || "anonymous");
});
async function loadProgress(learner) {
  const pr = await api(`/api/training/progress/${encodeURIComponent(learner)}`);
  const ser = pr.series || [];
  lineChart($("trProgress"), [{ data: ser.map((s) => s.success ? 1 : 0), color: "#3ecf8e", label: "success" }, { data: ser.map((s) => Math.min(1, (s.final_plane_angle_deg || 0) / 45)), color: "#4fb3ff", label: "final angle /45°" }], { n: Math.max(2, ser.length) });
  const att = await api("/api/training/attempts");
  $("trTable").innerHTML = table(att.slice(-30).reverse(), [["learner", "Learner"], ["exercise", "Exercise"], ["started", "Started", (v) => new Date(v * 1000).toLocaleString()],
    ["score", "Success", (v) => v ? (v.success ? chip("pass", "yes") : chip("fail", "no")) : "in progress"], ["score", "Moves", (v) => v ? v.moves : ""],
    ["instructor_notes", "Instructor notes", (v, r) => (v || []).map((n) => esc(n.author + ": " + n.text)).join("<br>") + ` <button onclick="addNote('${r.attempt_id}')">+ note</button>`]]);
}
window.addNote = async (aid) => { const t = prompt("Instructor note"); if (!t) return; await api(`/api/training/${aid}/note`, { method: "POST", body: { author: "instructor", text: t } }); loadProgress($("learner").value.trim() || "anonymous"); };
tabLoaders.train = () => loadProgress($("learner").value.trim() || "anonymous");

// ================================================================== DATASETS
tabLoaders.data = async () => {
  const d = await api("/api/datasets");
  $("dataCards").innerHTML = Object.values(d.registry).map((r) => `<div class="panel"><div class="ptitle">${esc(r.name)}</div><div class="kv">
    <div>Licence</div><div>${esc(r.license)}</div><div>Exam</div><div>${esc(r.exam)}</div><div>Modality</div><div>${esc(r.modality)}</div><div>Annotations</div><div>${esc(r.annotations)}</div>
    <div>Pose info</div><div>${r.pose ? "yes" : "no"}</div><div>Citation</div><div class="small">${esc(r.citation)}</div></div>
    ${d.processed_stats[r.key] ? `<div class="muted small" style="margin-top:6px">${esc(JSON.stringify(d.processed_stats[r.key]))}</div>` : ""}</div>`).join("");
  if (d.survey.length) { const cols = Object.keys(d.survey[0]).slice(0, 12).map((k) => [k, k]); $("dsSurvey").innerHTML = table(d.survey, cols); }
};
$("dsLoad").addEventListener("click", async () => {
  const s = await api(`/api/datasets/${$("dsSel").value}/samples?n=18${$("dsCls").value ? "&cls=" + encodeURIComponent($("dsCls").value) : ""}`);
  $("dsGallery").innerHTML = s.map((x) => `<figure><img src="data:image/png;base64,${x.png}"><figcaption>${esc(x.meta.Plane || x.meta.filename || "")} ${esc(x.meta.Brain_plane && x.meta.Brain_plane !== "Not A Brain" ? "· " + x.meta.Brain_plane : "")} ${esc(x.meta.US_Machine || x.meta.Center || "")} ${x.meta.split ? "· " + esc(x.meta.split) : ""}</figcaption></figure>`).join("");
});

// ================================================================== EXPERIMENTS
let EXP = null;
tabLoaders.exp = async () => {
  EXP = await api("/api/experiments");
  const V = Object.entries(EXP.views).map(([k, v]) => ({ run: k, ...v }));
  $("expViews").innerHTML = table(V, [["run", "Run"], ["arch", "Model"], ["n_params", "Params", (v) => v ? (v / 1e6).toFixed(2) + "M" : "–"], ["n_test", "n test"],
    ["balanced_accuracy", "Balanced acc (95% CI, patient bootstrap)", (v, r) => `${pct(v)} <span class="muted small">${ci(r.balanced_accuracy_ci)}</span>`],
    ["macro_f1", "Macro F1", (v) => pct(v)], ["auroc", "Macro AUROC", (v) => fmt(v, 3)], ["ece", "ECE (calibrated)", (v) => fmt(v, 3)], ["brier", "Brier", (v) => fmt(v, 3)],
    ["brain", "TT/TC/TV bal. acc", (v) => pct(v)], ["external_african", "African ext. (4-way bal. acc)", (v, r) => pct(r.external_african_4way)], ["train_time_s", "Train time", (v) => v ? fmt(v / 60, 1) + " min" : "–"]]);
  $("cmSel").innerHTML = V.filter((v) => v.confusion).map((v) => `<option>${esc(v.run)}</option>`).join("");
  const drawCM = () => { const v = EXP.views[$("cmSel").value]; if (v) confusion($("cmCanvas"), v.confusion, v.classes); };
  $("cmSel").onchange = drawCM; drawCM();
  const rc = V.filter((v) => v.risk_coverage);
  const cols = ["#4fb3ff", "#3ecf8e", "#f5b942", "#ff6b6b", "#c78bff"];
  lineChart($("rcCanvas"), rc.map((v, k) => ({ data: v.risk_coverage.risk, color: cols[k % 5], label: v.run }))
    , { ymin: 0, ymax: 0.12, ticks: [0, 0.04, 0.08, 0.12], dec: 2 });
  const rel = Object.values(EXP.view_reliability)[0];
  if (rel) {
    const rows = Object.entries(rel.ood).filter(([k]) => k !== "in_distribution_test_flag_rate").map(([k, v]) => ({ set: k, ...v }));
    $("expOOD").innerHTML = `<div class="muted small">Thresholds: 95th percentile of validation in-distribution scores. In-distribution test flag rate: ${esc(JSON.stringify(rel.ood.in_distribution_test_flag_rate))}</div>` +
      table(rows, [["set", "Set"], ["n", "n"], ["mahalanobis_auroc_vs_test", "Mahalanobis AUROC", (v) => fmt(v, 3)], ["energy_auroc_vs_test", "Energy AUROC", (v) => fmt(v, 3)], ["msp_auroc_vs_test", "MSP AUROC", (v) => fmt(v, 3)],
        ["any_flag_or_lowconf_rate", "Abstain rate", (v) => pct(v)], ["predicted_class_distribution", "Predicted classes", (v) => esc(JSON.stringify(v))]]);
    const D = rel.degradation, names = Object.keys(D), c = $("degCanvas").getContext("2d");
    c.fillStyle = "#0a0e13"; c.fillRect(0, 0, 980, 220); const w = 980 / names.length;
    names.forEach((n, k) => { const sub = document.createElement("canvas"); sub.width = w - 8; sub.height = 200;
      lineChart(sub, [{ data: D[n].map((d) => d.accuracy), color: "#4fb3ff", label: "acc" }, { data: D[n].map((d) => d.abstain_rate), color: "#8a96a8", label: "abstain" }], {});
      c.drawImage(sub, k * w, 18); c.fillStyle = "#a9b8c9"; c.font = "11px sans-serif"; c.fillText(n + " (severity 0→1)", k * w + 30, 12); });
  }
  const sg = EXP.segmentation;
  $("expSeg").innerHTML = sg ? `<div class="kv"><div>Test images / subjects</div><div>${sg.n_test} / ${sg.n_test_subjects}</div><div>Dice (mean, 95% CI)</div><div>${fmt(sg.test_dice_mean, 3)} (${ci(sg.test_dice_ci, (x) => fmt(x, 3))})</div>
     <div>HD95</div><div>${fmt(sg.test_hd95_mm_median, 2)} mm (median)</div><div>HC absolute error</div><div>mean ${fmt(sg.hc_abs_err_mm_mean, 2)} mm (${ci(sg.hc_abs_err_mm_ci, (x) => fmt(x, 2))}), median ${fmt(sg.hc_abs_err_mm_median, 2)}, P90 ${fmt(sg.hc_abs_err_mm_p90, 2)}</div>
     <div>Ellipse re-fit error on GT masks</div><div>${fmt(sg.hc_gt_mask_refit_err_mm_mean, 2)} mm (pipeline floor)</div>
     <div>MC-dropout uncertainty vs error</div><div>Spearman ${fmt(sg.uncertainty_flag.spearman_unc_vs_err, 2)}; mean error flagged ${fmt(sg.uncertainty_flag.hc_err_mean_flagged, 2)} vs unflagged ${fmt(sg.uncertainty_flag.hc_err_mean_unflagged, 2)} mm</div></div>` : "Not yet run.";
  const q = EXP.quality;
  if (q) $("expQual").innerHTML = table(Object.entries(q.monotonicity).map(([k, v]) => ({ k, ...v })), [["k", "Degradation → metric"], ["expected", "Expected direction"], ["spearman_mean", "Mean Spearman ρ", (v) => fmt(v, 2)], ["frac_images_correct_direction", "Images responding correctly", (v) => pct(v)], ["flag_rate_at_max", "Flag rate at max severity", (v) => pct(v)]])
    + (EXP.quality_camus ? `<div class="muted small" style="margin-top:6px">CAMUS expert-quality association: ${esc(JSON.stringify(EXP.quality_camus.summary || {}))}</div>` : "");
  const nav = [];
  for (const [cond, B] of [["nominal", EXP.nav_nominal], ["shifted", EXP.nav_shifted]]) if (B) Object.entries(B.policies).forEach(([k, v]) => nav.push({ cond, policy: k, gt: v.uses_ground_truth, ...v.summary }));
  $("expNav").innerHTML = nav.length ? table(nav, [["cond", "Imaging"], ["policy", "Policy"], ["gt", "Uses GT", (v) => v ? chip("uncertain", "reference") : "no"],
    ["success_rate", "Success (declared stop in TT)", (v, r) => `${pct(v)} <span class="muted small">${ci(r.success_rate_ci)}</span>`], ["reached_rate", "Reached", (v) => pct(v)], ["false_stop_rate", "False stop", (v) => pct(v)],
    ["median_steps_to_reach", "Median moves to reach"], ["mean_path_mm", "Path mm", (v) => fmt(v, 0)], ["mean_path_deg", "Path °", (v) => fmt(v, 0)], ["mean_abstain_rate", "Abstain/step", (v) => pct(v)],
    ["mean_reversal_rate", "Reversals", (v) => pct(v)], ["median_final_angle_deg", "Final angle °", (v) => fmt(v, 1)], ["hold_adequate_frac", "Hold stability", (v) => pct(v)], ["n_episodes", "Episodes"]])
    + (EXP.level2 ? `<div class="muted small" style="margin-top:6px">Level-2 trend validation (simulation): ${esc(JSON.stringify(EXP.level2))}</div>` : "") : "Not yet run.";
  const rt = EXP.realtime;
  if (rt) {
    const rows = Object.entries(rt).filter(([k]) => k.startsWith("replay")).map(([k, v]) => ({ k, ...v }));
    $("expRT").innerHTML = `<div class="muted small">${esc(rt.note)} — ${esc(rt.hardware.cpu_model || rt.hardware.machine)} · ${esc(rt.hardware.logical_cpus)} logical CPUs</div>` +
      table(Object.entries(rt.single_frame_inference).map(([k, v]) => ({ k, ...v })), [["k", "Backend"], ["p50_ms", "p50 ms", (v) => fmt(v, 2)], ["p95_ms", "p95 ms", (v) => fmt(v, 2)], ["balanced_accuracy_1000", "Bal. acc (1000)", (v) => pct(v)], ["agreement_with_torch", "Agreement w/ PyTorch", (v) => pct(v)]]) +
      table(rows, [["k", "Full pipeline replay"], ["processed_fps", "Processed fps", (v) => fmt(v, 1)], ["frames_dropped", "Dropped"], ["frames_emitted", "Emitted"], ["e2e_latency_ms_p50", "E2E p50 ms", (v) => fmt(v, 1)], ["e2e_latency_ms_p95", "E2E p95 ms", (v) => fmt(v, 1)], ["rss_mb_peak", "Peak RSS MB", (v) => fmt(v, 0)], ["cpu_utilisation_cores", "CPU cores used", (v) => fmt(v, 2)]]);
  }
};
function confusion(cv, M, names) {
  const c = cv.getContext("2d"), n = M.length, P = 110, cell = (cv.width - P - 10) / n;
  c.fillStyle = "#0a0e13"; c.fillRect(0, 0, cv.width, cv.height); c.font = "10px sans-serif";
  M.forEach((row, i) => { const s = row.reduce((a, b) => a + b, 0) || 1; row.forEach((v, j) => { const f = v / s; c.fillStyle = `rgba(79,179,255,${0.08 + 0.9 * f})`; c.fillRect(P + j * cell, 20 + i * cell, cell - 2, cell - 2); c.fillStyle = f > 0.5 ? "#001" : "#cfe3f5"; c.fillText(v, P + j * cell + 4, 20 + i * cell + cell / 2 + 3); });
    c.fillStyle = "#a9b8c9"; c.fillText(names[i].slice(0, 16), 4, 20 + i * cell + cell / 2 + 3); });
  names.forEach((nm, j) => { c.save(); c.translate(P + j * cell + 4, 16); c.fillStyle = "#a9b8c9"; c.fillText(nm.replace("Fetal ", "").slice(0, 9), 0, 0); c.restore(); });
  c.fillStyle = "#7d8ea3"; c.fillText("rows: true · columns: predicted", P, cv.height - 6);
}

// ================================================================== FAILURES / SESSIONS / HARDWARE / ABOUT
tabLoaders.fail = async () => {
  const f = await api("/api/failures");
  $("failSummary").innerHTML = f.n_errors !== undefined ? `<div class="muted">${f.n_errors} errors of ${f.n_test} test images. Most frequent confusions: ${esc(Object.entries(f.error_pairs || {}).sort((a, b) => b[1] - a[1]).slice(0, 6).map(([k, v]) => k + " (" + v + ")").join(", "))}. Runtime abstentions logged: ${f.runtime_abstentions}.</div>` : "Not yet run.";
  $("failGallery").innerHTML = (f.highest_confidence_errors || []).map((c) => `<figure><img src="data:image/png;base64,${c.png}"><figcaption>true <b>${esc(c.true)}</b> → pred <b>${esc(c.pred)}</b> (${fmt(c.confidence)})<br>${esc(c.machine)} · ${esc(c.operator)}${c.brain_plane !== "Not A Brain" ? " · " + esc(c.brain_plane) : ""}</figcaption></figure>`).join("");
  if (f.seg_worst) $("failSeg").innerHTML = table(f.seg_worst, [["filename", "Image"], ["dice", "Dice", (v) => fmt(v, 3)], ["hc_ref_mm", "HC ref mm", (v) => fmt(v, 1)], ["hc_pred_mm", "HC pred mm", (v) => fmt(v, 1)], ["hc_abs_err_mm", "|error| mm", (v) => fmt(v, 1)], ["mc_uncertainty", "MC uncertainty", (v) => fmt(v, 3)]]);
};
tabLoaders.sess = async () => {
  const s = await api("/api/sessions");
  $("sessList").innerHTML = s.length ? table(s, [["label", "Source"], ["created", "Created", (v) => new Date(v * 1000).toLocaleString()], ["n_frames", "Frames"], ["n_analysed", "Analysed"], ["fraction_target_acquired", "Target acquired", (v) => pct(v)], ["abstain_rate", "Abstain rate", (v) => pct(v)], ["id", "Export", (v) => `<a href="/api/session/${v}/export" target="_blank">JSON</a> · <a href="/api/session/${v}/report" target="_blank">PDF</a>`]]) : '<span class="muted">No sessions yet.</span>';
};
tabLoaders.hw = async () => {
  const h = await api("/api/hardware");
  $("hwAdapters").innerHTML = table(h.adapters, [["vendor", "Integration"], ["status", "Status"], ["capabilities", "Capabilities", (v) => esc(JSON.stringify(v))]]);
  if (h.hardware_options.length) $("hwTable").innerHTML = table(h.hardware_options, Object.keys(h.hardware_options[0]).slice(0, 11).map((k) => [k, k]));
};
$("igtlTest").addEventListener("click", async () => { const r = await api("/api/hardware/test-igtl", { method: "POST", body: { host: $("igtlHost").value, port: +$("igtlPort").value } }); $("igtlRes").innerHTML = r.reachable ? chip("pass", "reachable") : chip("fail", "unreachable") + " " + esc(r.error || ""); });
$("about").innerHTML = `<h2>What SonoGuide v0.1 is</h2><ul>
<li>A research workstation for <b>offline</b> analysis of prerecorded ultrasound (videos, DICOM, image sequences) and for <b>simulation</b> experiments on probe navigation.</li>
<li>First target: the fetal <b>trans-thalamic (TT) head plane</b> used for biometry — chosen because openly licensed (CC BY 4.0), patient-labelled, multi-device data exist to train and externally test models.</li></ul>
<h2>What it is not</h2><ul><li>Not a medical device; not cleared or approved by any regulator; not for patient assessment, triage, diagnosis or live clinical guidance.</li>
<li>Biometric values (HC/BPD) are research estimates, not clinical measurements.</li>
<li>Directional probe guidance (Level 3/4) exists <b>only in simulation</b>. For real images SonoGuide abstains from directional advice because an image classifier alone does not reveal which physical movement corrects a view.</li>
<li>No pressure guidance is ever produced.</li></ul>
<h2>Evidence levels</h2><ul><li>View recognition & segmentation: offline retrospective evaluation on public datasets (patient-level splits, external African dataset).</li>
<li>Navigation: simulation on a synthetic phantom with a ray-based renderer (no deformation, fetal motion, pressure, refraction).</li>
<li>No phantom, human-acquisition or clinical evaluation has been performed.</li></ul>
<h2>Known limitations</h2><ul><li>Intracranial structures (thalami, CSP, cerebellum) are not individually detected; TT-level adequacy is inferred by a sub-plane classifier (balanced accuracy ≈ 0.8).</li>
<li>Public fetal datasets are still images; temporal features were exercised only on simulated sweeps and image sequences.</li>
<li>Technical-quality thresholds are engineering defaults pending expert calibration.</li></ul>
<p class="muted">See docs/ in the repository for the full report, failure analysis, regulatory notes and study protocol.</p>`;
