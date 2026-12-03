// Job Swipe demo app: same flow as the real app (feed, queue, later, sent, letter drafts), statuses in localStorage.
const $ = (s) => document.querySelector(s);
const el = (t, c, x) => { const e = document.createElement(t); if (c) e.className = c; if (x != null) e.textContent = x; return e; };
const store = (k, d) => { try { return JSON.parse(localStorage.getItem(k)) ?? d; } catch { return d; } };
const save = (k, v) => { try { localStorage.setItem(k, JSON.stringify(v)); } catch {} };
const state = { tab: "swipe", jobs: [], last: null };
const status = () => store("jsd_status", {});
const setStatus = (id, s) => { const m = status(); s === "new" ? delete m[id] : (m[id] = s); save("jsd_status", m); };
const ROLE = window.ROLE;

function load() {
  const m = status(), min = +$("#min").value, role = $("#role").value, sort = $("#sort").value;
  $("#minv").textContent = min;
  let rows = window.JOBS.filter((j) => (m[j.id] || "new") === (state.tab === "swipe" ? "new" : state.tab) && j.score >= min && (!role || j.role === role));
  rows.sort(sort === "pay" ? (a, b) => b.pay - a.pay || b.score - a.score : (a, b) => b.score - a.score);
  state.jobs = rows;
  counts(); show();
}
function counts() {
  const m = status(), c = { queued: 0, saved: 0, sent: 0 };
  Object.values(m).forEach((v) => { if (c[v] !== undefined) c[v]++; });
  for (const k in c) $("#c-" + k).textContent = c[k] ? `(${c[k]})` : "";
}
function show() {
  const swipe = state.tab === "swipe";
  $("#swipe").hidden = !swipe; $("#list").hidden = swipe; $("#filters").hidden = !swipe;
  document.querySelectorAll("#tabs button").forEach((b) => b.classList.toggle("on", b.dataset.tab === state.tab));
  swipe ? renderStack() : renderList();
}
function card(j) {
  const c = el("div", "card"), top = el("div", "top");
  top.append(el("span", "score", j.score), el("span", "tag", `${ROLE[j.role] || j.role} · ${j.source}`));
  c.append(top, el("h2", "", j.title), el("div", "meta", `${j.company || "—"} · ${j.location || "location not listed"}${j.pay ? " · ≈$" + j.pay + "/mo" : ""}${j.posted ? " · " + j.posted : ""}`));
  c.append(el("div", "sum", j.summary), el("div", "why", j.reasons || "—"), el("div", "desc", j.description));
  for (const [cls, t] of [["l", "SKIP"], ["r", "QUEUED"], ["u", "LATER"]]) c.append(el("div", "stamp " + cls, t));
  return c;
}
function renderStack() {
  const st = $("#stack"); st.replaceChildren();
  const shown = state.jobs.slice(0, 2).reverse();
  if (!shown.length) { st.append(el("div", "empty", "No more cards. Lower the minimum score, check the Queue, or press Reset demo.")); return; }
  shown.forEach((j) => st.append(card(j)));
  attachDrag(st.lastElementChild);
}
function attachDrag(c) {
  let sx = 0, sy = 0, dx = 0, dy = 0, on = false;
  const stamps = { l: c.querySelector(".stamp.l"), r: c.querySelector(".stamp.r"), u: c.querySelector(".stamp.u") };
  c.addEventListener("pointerdown", (e) => { on = true; sx = e.clientX; sy = e.clientY; c.setPointerCapture(e.pointerId); });
  c.addEventListener("pointermove", (e) => {
    if (!on) return; dx = e.clientX - sx; dy = e.clientY - sy;
    c.style.transform = `translate(${dx}px,${dy}px) rotate(${dx / 20}deg)`;
    stamps.r.style.opacity = Math.max(0, dx / 120); stamps.l.style.opacity = Math.max(0, -dx / 120);
    stamps.u.style.opacity = Math.max(0, -dy / 120) * (Math.abs(dy) > Math.abs(dx) ? 1 : 0);
  });
  c.addEventListener("pointerup", () => {
    if (!on) return; on = false;
    if (dx > 110) decide("queued"); else if (dx < -110) decide("skipped"); else if (dy < -110) decide("saved");
    else { c.style.transform = ""; Object.values(stamps).forEach((s) => (s.style.opacity = 0)); }
    dx = dy = 0;
  });
}
function decide(s) {
  const j = state.jobs[0]; if (!j) return;
  state.last = j.id;
  const c = $("#stack").lastElementChild;
  c.style.transition = "transform .2s";
  c.style.transform = `translate(${{ queued: "600px,0", skipped: "-600px,0", saved: "0,-600px" }[s]})`;
  setStatus(j.id, s); state.jobs.shift();
  setTimeout(() => { renderStack(); counts(); }, 180);
}
function undo() { if (!state.last) return; setStatus(state.last, "new"); state.last = null; load(); }
function letter(j) {
  const s = store("jsd_settings", {});
  return `Hi ${j.company || "team"},\n\nI saw your posting "${j.title}". I build small AI tools and bots with Claude Code and LLM APIs (Telegram bots, a job collector, a taxi app in both stores) and I test before I call something done.\n\nI can start with a short trial task.${s.link ? "\nPortfolio: " + s.link : ""}\n\nBest,\n${s.name || "[your name]"}`;
}
function openDraft(j) {
  $("#d-sub").textContent = "Re: " + j.title; $("#d-body").value = letter(j);
  $("#d-open").href = j.url; $("#dlg").showModal();
}
function renderList() {
  const l = $("#list"); l.replaceChildren();
  if (!state.jobs.length) l.append(el("div", "empty", "Empty"));
  state.jobs.forEach((j) => {
    const it = el("div", "item");
    it.append(el("h3", "", `${j.score} · ${j.title}`), el("div", "meta", `${j.company} · ${j.location || "location not listed"}`));
    const row = el("div", "row");
    const mk = (t, f) => { const b = el("button", "", t); b.onclick = f; row.append(b); };
    mk("Draft letter", () => openDraft(j));
    const a = el("a", "", "Posting"); a.href = j.url; a.target = "_blank"; a.rel = "noopener noreferrer"; row.append(a);
    if (state.tab === "queued") mk("Mark sent", () => { setStatus(j.id, "sent"); load(); });
    mk("Back to feed", () => { setStatus(j.id, "new"); load(); });
    it.append(row); l.append(it);
  });
}
document.querySelectorAll("#tabs button").forEach((b) => (b.onclick = () => { state.tab = b.dataset.tab; load(); }));
$("#b-skip").onclick = () => decide("skipped"); $("#b-later").onclick = () => decide("saved"); $("#b-queue").onclick = () => decide("queued");
["#min", "#role", "#sort"].forEach((s) => ($(s).oninput = load));
document.addEventListener("keydown", (e) => {
  if (state.tab !== "swipe" || e.target.closest("input,textarea,select,dialog")) return;
  if (e.key === "ArrowLeft") decide("skipped"); else if (e.key === "ArrowRight") decide("queued"); else if (e.key === "ArrowUp") { e.preventDefault(); decide("saved"); } else if (e.key.toLowerCase() === "z") undo();
});
$("#d-close").onclick = () => $("#dlg").close();
$("#d-copy").onclick = () => { $("#d-body").select(); try { navigator.clipboard.writeText($("#d-body").value); } catch {} $("#d-copy").textContent = "Copied"; setTimeout(() => ($("#d-copy").textContent = "Copy"), 1200); };
$("#gear").onclick = () => { const s = store("jsd_settings", {}); $("#s-name").value = s.name || ""; $("#s-link").value = s.link || ""; $("#set").showModal(); };
$("#s-close").onclick = () => $("#set").close();
$("#s-save").onclick = () => { save("jsd_settings", { name: $("#s-name").value, link: $("#s-link").value }); $("#set").close(); };
$("#reset").onclick = () => { save("jsd_status", {}); state.tab = "swipe"; load(); };
load();
