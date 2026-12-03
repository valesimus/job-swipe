// Job Swipe без сервера: вакансии из jobs.js (его создаёт run.py), статусы и настройки — в localStorage браузера.
// Данные вакансий вставляются только через textContent (чужой текст).
const $ = (s) => document.querySelector(s);
const ROLE = { vibe: "вайбкод", basic: "без знаний", va: "VA", cool: "интересное", other: "прочее" };
// Поиск в Facebook (рынок США): ссылки открывают поиск в аккаунте пользователя, бот Facebook не парсит.
const FB_QUERIES = [
  ["Virtual assistant (remote, США)", "hiring remote virtual assistant"],
  ["Vibe coder / AI-разработчик", "hiring vibe coder OR AI developer remote"],
  ["AI-автоматизация, no-code", "looking for AI automation no-code freelancer"],
  ["Junior-разработчик, удалённо", "hiring junior developer remote"],
  ["Разметка данных / AI-тренер, без опыта", "hiring data annotation AI trainer remote no experience"],
  ["Executive assistant, неполный день", "hiring remote executive assistant part time"],
];
const fbUrl = (kind, q) => `https://www.facebook.com/search/${kind}/?q=${encodeURIComponent(q)}`;
const state = { tab: "swipe", jobs: [], last: null };

function store(key, fallback) {
  try { return JSON.parse(localStorage.getItem(key)) ?? fallback; } catch { return fallback; }
}
function save(key, val) {
  try { localStorage.setItem(key, JSON.stringify(val)); } catch { $("#status").textContent = "Браузер не дал сохранить (приватный режим?)"; }
}
const statuses = store("js_status", {});
const statusOf = (j) => statuses[j.id] || "new";
function setStatus(id, s) { s === "new" ? delete statuses[id] : (statuses[id] = s); save("js_status", statuses); }

const PROOF = {
  vibe: "I recently shipped fixes for a web slot game (Svelte, PixiJS): verified on 6 screen sizes and 80,000 simulated rounds, then built the upload package. I also built a Telegram assistant that routes 60+ LLMs and runs tested server tasks with undo.",
  va: "I research, draft and organize in English, and I automate repeat tasks: I built a Telegram assistant that runs tasks on a server with undo and safety limits, and I write research reports with stated uncertainty.",
  other: "I work in small, tested steps and keep project state in written notes, so my work is easy to pick up and check.",
};
function letter(j) {
  const s = store("js_settings", {});
  const role = j.role || "other";
  return {
    subject: `${j.title} - application`,
    body: `Hi ${j.company || "there"} team,\n\nI'm applying for "${j.title}". ${PROOF[role] || PROOF.other}\n\nI work remotely from Vietnam (UTC+7), use Claude Code daily, and can start part-time. I'm happy to do a small paid test task.\n\nPortfolio: ${s.link || "[link]"}\n\nBest,\n${s.name || "Valentin Abasov"}`,
    cv: role === "va" ? "cv/cv-va.md" : "cv/cv-vibecoder.md",
  };
}

function emailOf(j) {
  const m = (j.description || "").match(/[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}/);
  return m ? m[0] : null;
}
// «Беру!»: если в объявлении есть почта — письмо в почтовом клиенте (отправка одной кнопкой там),
// иначе открывается страница отклика с #jsapply — расширение Job Swipe Apply заполняет форму (extension/).
function openApply(j) {
  const d = letter(j);
  const mail = emailOf(j);
  if (mail) { window.open(`mailto:${mail}?subject=${encodeURIComponent(d.subject)}&body=${encodeURIComponent(d.body)}`); return; }
  window.open(j.url.split("#")[0] + "#jsapply=" + encodeURIComponent(d.body), "_blank", "noopener");
}

function el(tag, cls, text) {
  const e = document.createElement(tag);
  if (cls) e.className = cls;
  if (text != null) e.textContent = text;
  return e;
}

function counts() {
  const c = { queued: 0, saved: 0, sent: 0 };
  (window.JOBS || []).forEach((j) => { const s = statusOf(j); if (s in c) c[s]++; });
  for (const k in c) $("#c-" + k).textContent = c[k] ? `(${c[k]})` : "";
}

function load() {
  if (state.tab === "recruiters" || state.tab === "bot") { render(); counts(); return; }
  const all = window.JOBS || [];
  const min = +$("#min").value, role = $("#role").value, mk = $("#market").value, byPay = $("#sort").value === "pay";
  state.jobs = all.filter((j) => {
    if (state.tab === "swipe") return statusOf(j) === "new" && j.score >= min && (!role || j.role === role) && (!mk || j.market === mk);
    return statusOf(j) === state.tab;
  });
  if (state.tab === "swipe" && byPay) state.jobs.sort((a, b) => (b.pay || 0) - (a.pay || 0) || b.score - a.score);
  if (!all.length) $("#status").textContent = "Нет данных: запусти update.cmd, потом обнови страницу.";
  else if (window.JOBS_AT) $("#status").textContent = "Вакансии собраны: " + window.JOBS_AT;
  render();
  counts();
}

function render() {
  const swipe = state.tab === "swipe";
  $("#swipe").hidden = !swipe;
  $("#list").hidden = swipe;
  $("#filters").hidden = !swipe;
  document.querySelectorAll("#tabs button").forEach((b) => b.classList.toggle("on", b.dataset.tab === state.tab));
  swipe ? renderStack() : state.tab === "recruiters" ? renderRecruiters() : state.tab === "bot" ? renderBot() : renderList();
}

function card(j) {
  const c = el("div", "card");
  const top = el("div", "top");
  top.append(el("span", "score", j.score), el("span", "tag", `${ROLE[j.role] || j.role} · ${j.market === "us" ? "США · " : ""}${j.source}`));
  c.append(top, el("h2", "", j.title), el("div", "meta", `${j.company || "—"} · ${j.location || "локация не указана"}${j.pay ? " · ≈$" + j.pay + "/мес" : ""}${j.posted ? " · " + j.posted : ""}`));
  c.append(el("div", "sum", j.summary || ""), el("div", "why", j.reasons || "—"), el("div", "desc", j.description));
  for (const [cls, t] of [["l", "ПРОПУСК"], ["r", "В ОЧЕРЕДЬ"], ["u", "ПОЗЖЕ"]]) c.append(el("div", "stamp " + cls, t));
  return c;
}

function renderStack() {
  const st = $("#stack");
  st.replaceChildren();
  const shown = state.jobs.slice(0, 2).reverse();
  if (!shown.length) { st.append(el("div", "empty", "Вакансий нет. Снизь минимальный балл или обнови данные (update.cmd).")); return; }
  shown.forEach((j) => st.append(card(j)));
  attachDrag(st.lastElementChild);
}

function attachDrag(c) {
  let sx = 0, sy = 0, dx = 0, dy = 0, on = false;
  const stamps = { l: c.querySelector(".stamp.l"), r: c.querySelector(".stamp.r"), u: c.querySelector(".stamp.u") };
  c.addEventListener("pointerdown", (e) => { on = true; sx = e.clientX; sy = e.clientY; c.setPointerCapture(e.pointerId); });
  c.addEventListener("pointermove", (e) => {
    if (!on) return;
    dx = e.clientX - sx; dy = e.clientY - sy;
    c.style.transform = `translate(${dx}px,${dy}px) rotate(${dx / 20}deg)`;
    stamps.r.style.opacity = Math.max(0, dx / 120);
    stamps.l.style.opacity = Math.max(0, -dx / 120);
    stamps.u.style.opacity = Math.max(0, -dy / 120) * (Math.abs(dy) > Math.abs(dx) ? 1 : 0);
  });
  c.addEventListener("pointerup", () => {
    if (!on) return;
    on = false;
    if (dx > 110) decide("queued");
    else if (dx < -110) decide("skipped");
    else if (dy < -110) decide("saved");
    else { c.style.transform = ""; Object.values(stamps).forEach((s) => (s.style.opacity = 0)); }
    dx = dy = 0;
  });
}

function decide(status) {
  const j = state.jobs[0];
  if (!j) return;
  state.last = j.id;
  const c = $("#stack").lastElementChild;
  c.style.transition = "transform .2s";
  c.style.transform = `translate(${{ queued: "600px,0", skipped: "-600px,0", saved: "0,-600px" }[status]})`;
  setStatus(j.id, status);
  if (status === "queued" && store("js_settings", {}).openOnTake !== false) openApply(j);
  state.jobs.shift();
  setTimeout(() => { renderStack(); counts(); }, 180);
}

function undo() {
  if (!state.last) return;
  setStatus(state.last, "new");
  state.last = null;
  load();
}

function renderList() {
  const l = $("#list");
  l.replaceChildren();
  if (!state.jobs.length) l.append(el("div", "empty", "Пусто"));
  state.jobs.forEach((j) => {
    const it = el("div", "item");
    it.append(el("h3", "", `${j.score} · ${j.title}`), el("div", "meta", `${j.company} · ${j.location}`));
    const row = el("div", "row");
    const mk = (t, f) => { const b = el("button", "", t); b.onclick = f; row.append(b); };
    if (state.tab === "queued") mk("Откликнуться", () => openApply(j));
    if (state.tab !== "sent") mk("Письмо", () => openDraft(j));
    const a = el("a", "", "Вакансия");
    a.href = j.url; a.target = "_blank"; a.rel = "noopener noreferrer";
    row.append(a);
    if (state.tab === "queued") mk("Отправлено", () => { setStatus(j.id, "sent"); load(); });
    mk("Назад в ленту", () => { setStatus(j.id, "new"); load(); });
    it.append(row);
    l.append(it);
  });
}

function openDraft(j) {
  const d = letter(j);
  $("#d-sub").textContent = d.subject;
  $("#d-body").value = d.body;
  $("#d-cv").textContent = "Приложи резюме: " + d.cv;
  $("#d-open").href = j.url;
  $("#dlg").showModal();
}

$("#d-close").onclick = () => $("#dlg").close();
$("#d-copy").onclick = async () => {
  try { await navigator.clipboard.writeText($("#d-sub").textContent + "\n\n" + $("#d-body").value); $("#d-copy").textContent = "Скопировано"; }
  catch { $("#d-body").select(); }
  setTimeout(() => ($("#d-copy").textContent = "Копировать письмо"), 1500);
};
document.querySelectorAll("#tabs button").forEach((b) => (b.onclick = () => { state.tab = b.dataset.tab; load(); }));
$("#min").oninput = () => { $("#minv").textContent = $("#min").value; };
$("#min").onchange = load;
$("#role").onchange = load;
$("#b-skip").onclick = () => decide("skipped");
$("#b-later").onclick = () => decide("saved");
$("#b-queue").onclick = () => decide("queued");
$("#refresh").onclick = () => location.reload();
$("#gear").onclick = () => {
  const s = store("js_settings", {});
  $("#s-name").value = s.name || "";
  $("#s-link").value = s.link || "";
  $("#s-open").checked = s.openOnTake !== false;
  $("#set").showModal();
};
$("#s-close").onclick = () => $("#set").close();
$("#s-save").onclick = () => {
  save("js_settings", { name: $("#s-name").value.slice(0, 80), link: $("#s-link").value.slice(0, 200), openOnTake: $("#s-open").checked });
  $("#set").close();
  $("#status").textContent = "Настройки сохранены";
};
document.addEventListener("keydown", (e) => {
  if (state.tab !== "swipe" || $("#dlg").open || $("#set").open) return;
  if (e.key === "ArrowLeft") decide("skipped");
  else if (e.key === "ArrowRight") decide("queued");
  else if (e.key === "ArrowUp") decide("saved");
  else if (e.key.toLowerCase() === "z") undo();
});
load();

// Диалог «Поиск в Facebook (США)»: готовые ссылки на поиск постов и групп.
$("#fb").onclick = () => {
  const box = $("#fb-links");
  box.replaceChildren();
  for (const [label, q] of FB_QUERIES) {
    const row = el("div", "row");
    row.append(el("span", "fbl", label));
    for (const [kind, name] of [["posts", "Посты"], ["groups", "Группы"]]) {
      const a = el("a", "", name);
      a.href = fbUrl(kind, q); a.target = "_blank"; a.rel = "noopener noreferrer";
      row.append(a);
    }
    box.append(row);
  }
  $("#fbd").showModal();
};
$("#fb-close").onclick = () => $("#fbd").close();
$("#market").onchange = load;
$("#sort").onchange = load;

// Вкладка «Рекрутёры»: список платформ, статус заявки (в браузере) и готовый текст профиля. Заявки отправляешь сам.
const REC_STATUS = { none: "не подавал", sent: "подал", reply: "ответили", no: "отказ" };
const recState = store("js_rec", {});
const KIND = { basic: "без знаний / логика", vibe: "вайбкод", va: "VA", cool: "интересное" };
function pitch(r) {
  const s = store("js_settings", {});
  const role = r.kind === "va" ? "va" : r.kind === "basic" ? "other" : "vibe";
  return {
    subject: `Remote candidate: ${({ va: "virtual assistant", basic: "AI trainer / data evaluator", vibe: "AI-assisted developer", cool: "generalist" })[r.kind] || "profile"} - ${s.name || "Valentin Abasov"}`,
    body: `Hi ${r.name} team,

I'm ${s.name || "Valentin Abasov"}, based in Vietnam (UTC+7), looking for remote work as ${r.kind === "va" ? "a virtual assistant" : r.kind === "basic" ? "an AI trainer / data evaluator" : "an AI-assisted developer"}. ${PROOF[role]}

Portfolio: ${s.link || "[link]"}

I can start part-time and take a short paid test task.

Best,
${s.name || "Valentin Abasov"}`,
    cv: r.kind === "va" ? "cv/cv-va.md" : "cv/cv-vibecoder.md",
  };
}
function renderRecruiters() {
  const l = $("#list");
  l.replaceChildren();
  l.append(el("p", "hint", "Список платформ, где можно оставить профиль. Бот ничего не отправляет: открой сайт, зарегистрируйся сам и вставь текст. «Проверь» — адрес из общих знаний."));
  (window.RECRUITERS || []).forEach((r) => {
    const it = el("div", "item");
    it.append(el("h3", "", r.name), el("div", "meta", `${KIND[r.kind] || r.kind} · ${r.checked ? "адрес проверен" : "проверь адрес"}`), el("div", "", r.note));
    const row = el("div", "row");
    const a = el("a", "", "Сайт"); a.href = r.url; a.target = "_blank"; a.rel = "noopener noreferrer"; row.append(a);
    const b = el("button", "", "Текст заявки");
    b.onclick = () => { const d = pitch(r); $("#d-sub").textContent = d.subject; $("#d-body").value = d.body; $("#d-cv").textContent = "Приложи резюме: " + d.cv; $("#d-open").href = r.url; $("#dlg").showModal(); };
    row.append(b);
    const sel = document.createElement("select");
    for (const [k, v] of Object.entries(REC_STATUS)) { const o = document.createElement("option"); o.value = k; o.textContent = v; sel.append(o); }
    sel.value = recState[r.name] || "none";
    sel.onchange = () => { recState[r.name] = sel.value; save("js_rec", recState); };
    row.append(sel);
    it.append(row);
    l.append(it);
  });
}

// ===== Вкладка «Бот»: панель управления (нужен app/server.py, запускается через start.cmd) =====
let botTimer = null;
async function srv(path, body) {
  const opt = body === undefined ? {} : { method: "POST", headers: { "X-Token": window.JS_TOKEN, "Content-Type": "application/json" }, body: JSON.stringify(body) };
  const r = await fetch(path, opt);
  if (!r.ok) throw new Error("HTTP " + r.status);
  return r.json();
}
function field(label, input) { const l = el("label", "", label); l.append(input); return l; }
function numInput(v, min, max) { const i = document.createElement("input"); i.type = "number"; i.value = v; i.min = min; i.max = max; return i; }
function chk(label, on) { const l = el("label", "chk"); const i = document.createElement("input"); i.type = "checkbox"; i.checked = !!on; l.append(i, document.createTextNode(" " + label)); l.input = i; return l; }

async function renderBot() {
  const l = $("#list");
  l.replaceChildren();
  clearInterval(botTimer);
  let st;
  try { st = await srv("/api/status"); }
  catch {
    l.append(el("div", "item", "Панель бота доступна, когда приложение запущено через start.cmd (там работает помощник). Сейчас открыт только режим ленты."));
    return;
  }
  const c = st.config;
  const box = el("div", "item");
  box.append(el("h3", "", "Состояние"));
  const info = el("div", "meta", "");
  box.append(info);
  const row = el("div", "row");
  const runBtns = {};
  for (const [task, label] of [["collect", "Собрать вакансии сейчас"], ["facebook", "Facebook (США)"], ["selftest", "Самотест оценки"]]) {
    const b = el("button", "", label);
    b.onclick = async () => { await srv("/api/run", { task }); poll(); };
    row.append(b); runBtns[task] = b;
  }
  const loopBtn = el("button", "", "");
  loopBtn.onclick = async () => { await srv("/api/loop", { on: !st.loop }); renderBot(); };
  row.append(loopBtn);
  box.append(row);
  const out = el("pre", "log", "");
  box.append(el("div", "meta", "Вывод задачи и журнал"), out);
  l.append(box);

  function paint(s) {
    info.textContent = `В базе: ${s.total}, открытых: ${s.alive}. Цикл: ${s.loop ? "включён (каждые " + c.loop_minutes + " мин)" : "выключен"}. ` +
      (s.task.running ? `Идёт: ${s.task.name}…` : s.task.name ? `Последняя задача: ${s.task.name}, код ${s.task.code}` : "");
    loopBtn.textContent = s.loop ? "Остановить цикл" : "Запустить цикл";
    st.loop = s.loop;
    Object.values(runBtns).forEach((b) => (b.disabled = s.task.running));
    out.textContent = (s.task.out || "") + (s.task.out ? "\n— журнал —\n" : "") + s.log;
    out.scrollTop = out.scrollHeight;
  }
  let wasRunning = st.task.running;
  async function poll() {
    try {
      const s = await srv("/api/status");
      paint(s);
      if (wasRunning && !s.task.running) { reloadJobs(); }
      wasRunning = s.task.running;
    } catch {}
  }
  paint(st);
  botTimer = setInterval(poll, 2000);

  // настройки
  const cfg = el("div", "item");
  cfg.append(el("h3", "", "Настройки бота"));
  const srcBox = el("div", "row");
  const srcChk = {};
  for (const s of ["remoteok", "remotive", "wwr", "jobicy", "himalayas", "ats", "hn", "rss"]) { const k = chk(s, c.sources[s] !== false); srcChk[s] = k; srcBox.append(k); }
  cfg.append(el("div", "meta", "Источники"), srcBox);
  const loopMin = numInput(c.loop_minutes, 5, 1440), minShow = numInput(c.min_score_show, 0, 100), age = numInput(c.max_age_days, 1, 365);
  const alive = chk("Проверять, что вакансия ещё открыта", c.alive_check);
  const tg = chk("Telegram-уведомления о новых вакансиях", c.telegram);
  const minNotify = numInput(c.min_score_notify, 0, 100), maxNotify = numInput(c.max_notify_per_run, 1, 50);
  cfg.append(field("Цикл, минут", loopMin), field("Минимальный балл показа", minShow), field("Старше скольки дней вакансия считается старой", age),
    alive, tg, field("Балл для Telegram", minNotify), field("Не больше сообщений за проход", maxNotify));
  const atsText = document.createElement("textarea"); atsText.rows = 6;
  atsText.value = Object.entries(c.ats_companies).flatMap(([k, arr]) => arr.map((n) => `${k}: ${n}`)).join("\n");
  const rssText = document.createElement("textarea"); rssText.rows = 4;
  rssText.value = c.rss_feeds.map((f) => `${f.name} | ${f.url}`).join("\n");
  cfg.append(field("Компании (greenhouse / lever / ashby: название на доске)", atsText), field("RSS-ленты (имя | адрес https)", rssText));
  const save = el("button", "", "Сохранить настройки");
  const msg = el("span", "note", "");
  save.onclick = async () => {
    const ats = { greenhouse: [], lever: [], ashby: [] };
    atsText.value.split("\n").forEach((ln) => { const m = ln.match(/^\s*(greenhouse|lever|ashby)\s*:\s*([A-Za-z0-9_-]+)\s*$/); if (m) ats[m[1]].push(m[2]); });
    const rss = rssText.value.split("\n").map((ln) => ln.split("|").map((x) => x.trim())).filter((p) => p.length === 2 && p[1].startsWith("https://")).map((p) => ({ name: p[0], url: p[1] }));
    const sources = {}; for (const k in srcChk) sources[k] = srcChk[k].input.checked;
    try {
      await srv("/api/config", { sources, loop_minutes: +loopMin.value, min_score_show: +minShow.value, max_age_days: +age.value, alive_check: alive.input.checked,
        telegram: tg.input.checked, min_score_notify: +minNotify.value, max_notify_per_run: +maxNotify.value, ats_companies: ats, rss_feeds: rss });
      msg.textContent = " Сохранено";
    } catch (e) { msg.textContent = " Не сохранилось: " + e.message; }
  };
  const r2 = el("div", "row"); r2.append(save, msg);
  cfg.append(r2);
  l.append(cfg);

  const help = el("div", "item");
  help.append(el("h3", "", "Ещё"));
  const r3 = el("div", "row");
  const a1 = el("a", "", "Портфолио"); a1.href = "portfolio/index.html"; a1.target = "_blank"; r3.append(a1);
  help.append(r3, el("div", "meta", "Расширение для отклика: папка extension, установка описана в extension/README.md. Статусы вакансий и настройки писем хранятся в браузере."));
  l.append(help);
}
function reloadJobs() {
  const s = document.createElement("script");
  s.src = "jobs.js?t=" + Date.now();
  s.onload = () => { if (state.tab !== "bot") load(); counts(); };
  document.head.append(s);
}
