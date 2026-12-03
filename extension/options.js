// Настройки расширения: профиль в chrome.storage.local (только этот браузер).
const F = ["name", "email", "phone", "location", "linkedin", "github", "portfolio", "mode", "countdown", "cap"];
const $ = (id) => document.getElementById(id);
chrome.storage.local.get("profile", (d) => {
  const p = d.profile || {};
  F.forEach((k) => { if (p[k] !== undefined && p[k] !== "") $(k).value = p[k]; });
  if (p.cv) $("cvinfo").textContent = "Прикреплено: " + p.cv.name;
});
$("save").onclick = async () => {
  const old = (await chrome.storage.local.get("profile")).profile || {};
  const p = { cv: old.cv };
  F.forEach((k) => (p[k] = $(k).value.trim()));
  p.countdown = +p.countdown || 10; p.cap = +p.cap || 15;
  const f = $("cv").files[0];
  if (f) {
    if (f.size > 4 * 1024 * 1024) { $("msg").textContent = "CV больше 4 МБ"; return; }
    const buf = new Uint8Array(await f.arrayBuffer());
    let bin = ""; buf.forEach((b) => (bin += String.fromCharCode(b)));
    p.cv = { name: f.name, type: f.type, data: btoa(bin) };
  }
  chrome.storage.local.set({ profile: p }, () => { $("msg").textContent = "Сохранено"; if (p.cv) $("cvinfo").textContent = "Прикреплено: " + p.cv.name; });
};
