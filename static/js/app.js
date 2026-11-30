// Flash messages fade out
setTimeout(() => document.querySelectorAll(".msg").forEach(m => { m.style.opacity = 0; setTimeout(() => m.remove(), 600); }), 5000);

// Scroll-reveal for ticket cards
const io = "IntersectionObserver" in window ? new IntersectionObserver(es => es.forEach(e => {
  if (e.isIntersecting) { e.target.classList.add("in"); io.unobserve(e.target); }
}), { threshold: .08 }) : null;
document.querySelectorAll(".reveal").forEach(el => io ? io.observe(el) : el.classList.add("in"));

// Live countdowns
function tick() {
  document.querySelectorAll(".countdown[data-start]").forEach(el => {
    const ms = new Date(el.dataset.start) - new Date();
    if (isNaN(ms)) return;
    if (ms <= 0) { el.textContent = "Started"; return; }
    const d = Math.floor(ms / 864e5), h = Math.floor(ms % 864e5 / 36e5), m = Math.floor(ms % 36e5 / 6e4), s = Math.floor(ms % 6e4 / 1e3);
    el.textContent = (d ? d + "d " : "") + String(h).padStart(2, "0") + "h " + String(m).padStart(2, "0") + "m " + String(s).padStart(2, "0") + "s";
  });
}
tick(); setInterval(tick, 1000);

// Workshop form: client-side date rules + live end-time preview
const form = document.getElementById("workshop-form");
if (form) {
  const start = document.getElementById("id_session_date"), dur = document.getElementById("id_duration_minutes");
  const out = document.getElementById("end-preview");
  const pad = n => String(n).padStart(2, "0");
  const local = d => `${d.getFullYear()}-${pad(d.getMonth() + 1)}-${pad(d.getDate())}T${pad(d.getHours())}:${pad(d.getMinutes())}`;
  if (form.dataset.future) { start.min = local(new Date()); }
  const update = () => {
    start.setCustomValidity("");
    if (!start.value || !dur.value) { out.textContent = ""; return; }
    const s = new Date(start.value), e = new Date(s.getTime() + dur.value * 60000);
    if (form.dataset.future && s <= new Date()) start.setCustomValidity("Choose a time in the future.");
    if (e.getDate() !== s.getDate()) { dur.setCustomValidity("Must finish before midnight."); out.textContent = "⚠ This would run past midnight."; }
    else { dur.setCustomValidity(""); out.textContent = "⏱ Ends at " + pad(e.getHours()) + ":" + pad(e.getMinutes()); }
  };
  start.addEventListener("input", update); dur.addEventListener("input", update); update();
}

// Client-side avatar check (extension + 2 MB)
document.querySelectorAll('input[type="file"]').forEach(inp => inp.addEventListener("change", () => {
  const f = inp.files[0]; if (!f) return;
  const okExt = /\.(jpe?g|png|webp)$/i.test(f.name);
  const msg = !okExt ? "Please choose a JPG, PNG or WEBP image." : f.size > 2 * 1024 * 1024 ? "Image must be under 2 MB." : "";
  inp.setCustomValidity(msg); if (msg) { alert(msg); inp.value = ""; }
}));

// Prevent double submits
document.querySelectorAll("form.form").forEach(f => f.addEventListener("submit", () => {
  if (!f.checkValidity()) return;
  const b = f.querySelector("button.btn"); if (b) setTimeout(() => b.disabled = true, 0);
}));
