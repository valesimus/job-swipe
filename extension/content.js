// Job Swipe Apply — заполняет форму отклика в ТВОЁМ браузере после «Беру!» и (по настройке) отправляет её с обратным отсчётом.
// Срабатывает только если страница открыта из приложения (в адресе #jsapply=...) или это та же площадка в течение 15 минут.
// Стоп-условия: капча, вопросы про разрешение на работу/визу, неизвестные обязательные поля, дневной лимит. Капчу и вход делаешь сам.
(function () {
  if (window.__jsApplyLoaded) return;
  window.__jsApplyLoaded = true;

  const RULES = [
    ["first", /first\s*name|given\s*name|имя$/i],
    ["last", /last\s*name|surname|family\s*name|фамилия/i],
    ["full", /^\s*(full\s*)?name\b|your\s*name|legal\s*name|полное\s*имя/i],
    ["email", /e-?mail|почта/i],
    ["phone", /phone|mobile|telephone|телефон/i],
    ["linkedin", /linkedin/i],
    ["github", /github/i],
    ["portfolio", /portfolio|website|personal\s*(site|url)|your\s*site|сайт/i],
    ["location", /\b(city|location|where\s*are\s*you|based\s*in|country)\b/i],
    ["letter", /cover\s*letter|message\s*to|why\s*(do\s*you\s*want|are\s*you\s*interested)|motivation|сопроводит/i],
  ];
  const STOP = /authori[sz]ed\s*to\s*work|work\s*authori|sponsor|visa|citizen|veteran|disabilit|gender|race|ethnic|criminal|salary\s*expect|compensation\s*expect|notice\s*period/i;

  const norm = (s) => (s || "").replace(/\s+/g, " ").trim();
  const visible = (el) => {
    const r = el.getBoundingClientRect();
    const st = getComputedStyle(el);
    return (r.width > 0 || r.height > 0) && st.visibility !== "hidden" && st.display !== "none";
  };
  function labelOf(el) {
    let t = "";
    if (el.id) { const l = document.querySelector(`label[for="${CSS.escape(el.id)}"]`); if (l) t += " " + l.textContent; }
    const wrap = el.closest("label"); if (wrap) t += " " + wrap.textContent;
    t += " " + (el.getAttribute("aria-label") || "") + " " + (el.placeholder || "") + " " + (el.name || "") + " " + (el.id || "");
    const lb = el.getAttribute("aria-labelledby");
    if (lb) lb.split(" ").forEach((id) => { const n = document.getElementById(id); if (n) t += " " + n.textContent; });
    if (!norm(t)) { const f = el.closest("div,li,fieldset"); if (f) t += " " + (f.querySelector("label,legend,.label")?.textContent || ""); }
    return norm(t);
  }
  function setValue(el, val) {
    const proto = el.tagName === "TEXTAREA" ? HTMLTextAreaElement.prototype : HTMLInputElement.prototype;
    Object.getOwnPropertyDescriptor(proto, "value").set.call(el, val);
    el.dispatchEvent(new Event("input", { bubbles: true }));
    el.dispatchEvent(new Event("change", { bubbles: true }));
  }
  function attachCV(input, cv) {
    try {
      const bin = atob(cv.data), bytes = new Uint8Array(bin.length);
      for (let i = 0; i < bin.length; i++) bytes[i] = bin.charCodeAt(i);
      const dt = new DataTransfer();
      dt.items.add(new File([bytes], cv.name, { type: cv.type || "application/pdf" }));
      input.files = dt.files;
      input.dispatchEvent(new Event("change", { bubbles: true }));
      return true;
    } catch (e) { return false; }
  }
  function hasCaptcha() {
    return !!document.querySelector('iframe[src*="recaptcha"],iframe[src*="hcaptcha"],.g-recaptcha,.h-captcha,[data-sitekey],.cf-turnstile,iframe[src*="turnstile"]');
  }
  function submitButton() {
    const c = [...document.querySelectorAll('button,input[type=submit],a[role=button]')].filter(visible);
    return c.find((b) => b.type === "submit" && /submit|apply|send/i.test(norm(b.textContent || b.value))) ||
           c.find((b) => /^(submit|apply|send)( application| now)?$/i.test(norm(b.textContent || b.value))) || c.find((b) => b.type === "submit");
  }

  // Главная функция: заполняет форму, возвращает отчёт. Чистая (без chrome.*), поэтому проверяется на тестовых страницах.
  function fillForm(p, letter) {
    const rep = { filled: [], unknown: [], blocked: [], captcha: hasCaptcha(), submit: null };
    const parts = norm(p.name).split(" ");
    const val = { first: parts[0] || "", last: parts.slice(1).join(" "), full: p.name, email: p.email, phone: p.phone,
      linkedin: p.linkedin, github: p.github, portfolio: p.portfolio, location: p.location, letter };
    document.querySelectorAll("input,textarea,select").forEach((el) => {
      if (!visible(el) && el.type !== "file") return;
      if (["hidden", "submit", "button", "checkbox", "radio"].includes(el.type)) {
        const lab = labelOf(el);
        if (["checkbox", "radio"].includes(el.type) && STOP.test(lab) && el.required) rep.blocked.push(lab.slice(0, 60));
        return;
      }
      const lab = labelOf(el);
      if (el.type === "file") {
        if (/resume|cv|curriculum|резюме/i.test(lab) && p.cv && attachCV(el, p.cv)) rep.filled.push("CV");
        else if (/resume|cv/i.test(lab) && p.cv) rep.unknown.push("файл CV не прикрепился");
        return;
      }
      if (STOP.test(lab)) { if (el.required || /\*/.test(lab)) rep.blocked.push(lab.slice(0, 60)); return; }
      const rule = RULES.find(([, re]) => re.test(lab));
      if (rule && val[rule[0]] && el.tagName !== "SELECT" && !el.value) { setValue(el, val[rule[0]]); rep.filled.push(rule[0]); }
      else if (!el.value && (el.required || el.getAttribute("aria-required") === "true") && el.tagName !== "SELECT") rep.unknown.push(lab.slice(0, 60) || el.name);
      else if (el.tagName === "SELECT" && el.required && !el.value) rep.unknown.push(lab.slice(0, 60) || el.name);
    });
    rep.submit = submitButton();
    return rep;
  }

  // ---- интерфейс-плашка ----
  function banner(text, buttons) {
    let b = document.getElementById("__jsb");
    if (!b) {
      b = document.createElement("div"); b.id = "__jsb";
      b.style.cssText = "position:fixed;left:50%;bottom:20px;transform:translateX(-50%);z-index:2147483647;background:#1b1b1b;color:#fff;border:3px solid #ffd23f;border-radius:16px;padding:12px 16px;font:600 14px system-ui,sans-serif;max-width:92vw;box-shadow:4px 4px 0 #000;display:flex;gap:12px;align-items:center;flex-wrap:wrap";
      document.documentElement.appendChild(b);
    }
    b.textContent = text;
    (buttons || []).forEach(([label, fn]) => {
      const x = document.createElement("button"); x.textContent = label;
      x.style.cssText = "background:#ffd23f;color:#111;border:2px solid #000;border-radius:999px;padding:4px 12px;font-weight:700;cursor:pointer";
      x.onclick = fn; b.appendChild(x);
    });
    return b;
  }

  async function run(opts) {
    const rep = fillForm(opts.profile, opts.letter);
    const problems = [...rep.blocked.map((x) => "вопрос: " + x), ...rep.unknown.map((x) => "не заполнено: " + x), ...(rep.captcha ? ["капча — реши сама"] : [])];
    if (!rep.filled.length && !rep.submit) return { state: "noform", rep };
    if (problems.length || opts.profile.mode !== "auto" || !rep.submit) {
      banner(`Job Swipe: заполнено ${rep.filled.length} полей.` + (problems.length ? ` Проверь: ${problems.slice(0, 3).join("; ")}.` : " Проверь и нажми отправку сам."));
      return { state: "manual", rep, problems };
    }
    if (opts.count >= opts.profile.cap) { banner(`Job Swipe: дневной лимит ${opts.profile.cap} откликов, отправь сам.`); return { state: "cap", rep }; }
    let left = opts.profile.countdown || 10, cancelled = false;
    const tick = () => {
      if (cancelled) return;
      if (left <= 0) { rep.submit.click(); opts.onSent && opts.onSent(); banner("Job Swipe: отправлено."); return; }
      banner(`Job Swipe: отправлю через ${left} с.`, [["Отмена", () => { cancelled = true; banner("Job Swipe: отменено, отправь сам или закрой."); }], ["Сейчас", () => { left = 0; tick(); }]]);
      left--; setTimeout(tick, 1000);
    };
    tick();
    return { state: "auto", rep };
  }

  window.__jsApply = { fillForm, run, hasCaptcha };

  // ---- запуск в расширении ----
  if (typeof chrome === "undefined" || !chrome.storage) return;
  const today = () => new Date().toISOString().slice(0, 10);
  const m = location.hash.match(/jsapply=([^&]*)/);
  const store = chrome.storage.local;
  store.get(["profile", "pending", "sent"], async (d) => {
    let pending = d.pending;
    if (m) { pending = { host: location.hostname, letter: decodeURIComponent(m[1]), ts: Date.now() }; store.set({ pending }); }
    if (!pending || Date.now() - pending.ts > 15 * 60 * 1000 || pending.host.split(".").slice(-2).join(".") !== location.hostname.split(".").slice(-2).join(".")) return;
    if (!d.profile || !d.profile.email) { banner("Job Swipe: заполни профиль в настройках расширения."); return; }
    const count = d.sent && d.sent.date === today() ? d.sent.n : 0;
    const go = async () => {
      const r = await run({ profile: d.profile, letter: pending.letter, count, onSent: () => store.set({ sent: { date: today(), n: count + 1 }, pending: null }) });
      if (r.state === "noform") {
        const apply = [...document.querySelectorAll("a,button")].find((x) => /^(apply|apply now|apply for this job)$/i.test(norm(x.textContent)) && visible(x));
        if (apply && !sessionStorage.getItem("__jsclick")) { sessionStorage.setItem("__jsclick", "1"); apply.click(); }
        else banner("Job Swipe: форма не найдена на этой странице.");
      }
    };
    setTimeout(go, 1500);
  });
})();
