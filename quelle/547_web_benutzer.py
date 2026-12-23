#@ MoveEye – Teil 547: Web-Karte «Benutzer» (Einstellungen → Sicherheit): Rollen Kind / Freund / Familie / Nur ansehen / Eigene Rechte, Zeitfenster, Ablaufdatum, Push pro Benutzer, «Handy verknüpfen» (QR) und Geräte pro Benutzer. Wird von werkzeuge/bauen.py mit den anderen Teilen zu einer Datei zusammengesetzt.
#@ Thema: programm, rechte, web
#@ Einstieg: USERS_JS (in WEB_PAGE eingesetzt)
#@ Überschreibt: –
#@ Startet: –
#@ Tests: werkzeuge/sicherheit_klappen_test.py
#@ Entscheide: –
# Server: 040 (Rechte), 041 (Zeitfenster, Einmal-Link, Push, Geräte). Deutsch der Seite: Teil 623 (/*USRDE*/), fr / it / rm über /i18n/<lang>.js.
USERS_JS = r"""
<style>/* the look comes from the shared parts (639zzzzzzzzzzzzzva, class «ui») */
.us-perms>.u-row{padding-left:12px}.us-chip{display:inline-block;font-size:13px;padding:3px 9px;margin:6px 5px 0 0;border-radius:99px;background:var(--u-ic)}.us-chip.off{opacity:.45;text-decoration:line-through}
.us-line{display:flex;flex-wrap:wrap;gap:6px 10px;align-items:center;margin-top:10px}.us-line input:not([type=checkbox]){flex:1 1 110px;min-width:0;min-height:44px;margin:0}.us-line button{min-width:44px;min-height:44px}.us-day{display:inline-flex;gap:5px;align-items:center;min-height:40px;font-size:14px}</style>
<script>
Object.assign(I18N.de, /*USRDE*/{});
const USER_ROLES_UI = [["kid", "🧒", "Child"], ["friend", "🤝", "Friend"], ["family", "🏠", "Family"], ["view", "👁", "View only"], ["custom", "⚙", "Own rights"]];
const USER_PERMS_UI = [["live", "📺", "Live picture"], ["rec", "🎞", "Recordings"], ["arm", "🛡", "Protection on / off"], ["light", "💡", "Switch the light"],
  ["siren", "🚨", "Siren"], ["games", "🎲", "Games / game corner"], ["talk", "🎙", "Talk (intercom)"], ["head", "🕹", "Steer the head"], ["settings", "⚙", "Settings"]];
const USER_PUSH_UI = [["alarm", "🚨", "Alarms"], ["info", "ℹ️", "Infos"], ["games", "🎲", "Game invitations"]];
const USER_DAYS = ["Mo", "Tu", "We", "Th", "Fr", "Sa", "Su"];
function userRoleName(r) { const x = USER_ROLES_UI.find(z => z[0] === r); return x ? t(x[2]) : (r === "operate" ? t("Family") : r); }
async function usersLoad() {
  const box = $("#users-box"); if (!box) return;
  let j = {users: [], pw: false}; try { j = await (await fetch("/api/users", {cache: "no-store"})).json(); } catch (e) { return; }
  const open = new Set([...box.querySelectorAll("details[open]")].map(d => (d.dataset.k || "") + d.dataset.u)); box.classList.add("ui");
  box.textContent = "";
  const fu = box.closest("details.wk");                   // 639wh: the fold «Users (n)» (573 secPanel)
  if (fu && window.wkTitle) wkTitle(fu, "👥 " + t("Users") + " (" + (j.users || []).length + ")");
  const fold = (cls, k, u, ic, tx, sub) => { const d = el("details", "u-fold " + cls), s = el("summary", "u-row u-go"), n = el("span", "u-t", tx); d.dataset.k = k; d.dataset.u = u; d.dataset.mwbSkip = "1"; d.open = open.has(k + u);
    if (sub) n.appendChild(el("small", "", sub)); s.append(UI.ic(ic), n); d.appendChild(s); return d; };
  const list = el("div", "u-bl"), about = fold("us-how", "h", "", "💡", t("How it works"));
  { const a = el("div", "u-in u-mut"); a.append(el("p", "", t("Each person gets an own access: a role decides what they may do, a phone is linked with a QR code (no password needed). The web password stays the administrator. The log shows who switched what.")),
    el("p", "", "🎟 " + t("For short visits the guest link is enough (Live → Guest access). For people who come again and again, better create a user here."))); about.appendChild(a); }
  if (!j.pw) { const b = el("div", "u-bl"); b.appendChild(about); box.append(b); box.appendChild(el("div", "err", "⚠ " + t("set the web password first (it is the administrator)"))); return; }
  const err = el("div", "err");
  const go = async b => { b.lang = LANG; const r = await post("/api/users", b); err.textContent = r.ok ? "" : "⚠ " + (r.error || "error"); if (r.ok && !b.keep) usersLoad(); return r; };
  const roleSel = v => { const s = el("select"); USER_ROLES_UI.forEach(([k, ic, l]) => { const o = el("option", "", ic + " " + t(l)); o.value = k; s.appendChild(o); }); s.value = v; return s; };
  const chip = (txt, on) => { const c = el("span", "us-chip" + (on ? "" : " off"), txt); return c; };
  const d2 = n => { if (!n) return "–"; const d = new Date(n * 1000); return d.toLocaleDateString() + " " + ("0" + d.getHours()).slice(-2) + ":" + ("0" + d.getMinutes()).slice(-2); };
  (j.users || []).forEach(u => {
    const ro = USER_ROLES_UI.find(z => z[0] === u.role), row = fold("us-card", "", u.name, ro ? ro[1] : "👤", u.name, userRoleName(u.role) + " · " + (u.active ? t("active") : "🌙 " + t("not active right now")) + (u.until ? " · " + t("Valid until") + " " + u.until : ""));
    const inn = el("div", "u-in"), acts = el("div", ""); row.append(inn, acts);
    const pwb = UI.row({ic: "🔑", t: t("New password"), cls: "u-act", on: () => { const p = prompt(t("New password for") + " " + u.name + " (6–64)"); if (p) go({action: "password", name: u.name, password: p}).then(r => { if (r.ok) toast("✓ " + t("Saved")); }); }});
    const del = UI.row({ic: "🗑", t: t("Remove"), cls: "u-bad", on: () => { if (confirm(t("Remove this user?") + "\n" + u.name)) go({action: "remove", name: u.name}); }});
    pwb.title = t("New password"); del.title = t("Remove");
    const rs = roleSel(u.role), rl = el("label", "u-f"); rl.append(el("span", "", t("Role")), rs); rl.style.margin = "0"; rs.onchange = () => go({action: "update", name: u.name, role: rs.value}); inn.appendChild(rl);
    const perms = el("div", "us-perms");
    if (u.role === "custom") {
      USER_PERMS_UI.forEach(([k, ic, l]) => { const lb = UI.sw({ic: ic, t: t(l), checked: u.perms.includes(k)}), cb = lb.querySelector("input"); cb.dataset.p = k;
        cb.onchange = () => go({action: "update", name: u.name, keep: true, perms: [...perms.querySelectorAll("input:checked")].map(x => x.dataset.p)}); perms.appendChild(lb); });
      row.insertBefore(perms, acts);
    } else { USER_PERMS_UI.forEach(([k, ic, l]) => perms.appendChild(chip(ic + " " + t(l), u.perms.includes(k)))); inn.appendChild(perms); }
    // access time, expiry, messages
    const more = fold("us-more", "m", u.name, "🕘", t("Access time and messages")), mi = el("div", "u-in"); more.appendChild(mi);
    const w = u.win || null, wl = UI.sw({t: t("Only at certain times"), checked: !!w}), wc = wl.querySelector("input"); wl.style.padding = "0";
    const wr = el("div", "us-line"), f = el("input"), to = el("input"); f.type = to.type = "time";
    f.value = w ? w.from : "08:00"; to.value = w ? w.to : "20:00"; wr.append(f, el("span", "", "–"), to);
    const dy = el("div", "us-line"); const days = new Set(w ? w.days : [0, 1, 2, 3, 4, 5, 6]);
    USER_DAYS.forEach((d, i) => { const lb = el("label", "us-day"), cb = el("input"); cb.type = "checkbox"; cb.checked = days.has(i); cb.dataset.d = i; lb.append(cb, document.createTextNode(t(d))); dy.appendChild(lb); });
    const wbox = el("div", ""); wbox.append(wr, dy); wbox.hidden = !wc.checked; wc.onchange = () => { wbox.hidden = !wc.checked; };
    const ur = el("div", "us-line"), un = el("input"); un.type = "date"; un.value = u.until || "";
    const uc = el("button", "sec", "✕"); uc.type = "button"; uc.title = t("no end"); uc.setAttribute("aria-label", t("no end")); uc.onclick = () => { un.value = ""; };
    ur.append(el("span", "", t("Valid until") + ":"), un, uc);
    const pb = el("div", ""); pb.appendChild(el("div", "u-mut", t("Push messages for this person:"))); pb.firstChild.style.marginTop = "12px";
    USER_PUSH_UI.forEach(([k, ic, l]) => { const lb = UI.sw({t: ic + " " + t(l), checked: (u.push || []).includes(k)}); lb.querySelector("input").dataset.k = k; lb.style.paddingLeft = lb.style.paddingRight = "0"; pb.appendChild(lb); });
    pb.appendChild(el("div", "u-mut", "🌐 " + t("Browser push") + ": " + (u.webpush ? u.webpush + " " + t("device(s)") : t("none yet - the person switches it on in their own browser (Settings → Notifications)"))));
    const nt = el("input"); nt.type = "text"; nt.maxLength = 120; nt.placeholder = t("own ntfy topic (optional)") + (u.ntfy ? " · " + t("now") + " " + u.ntfy : ""); nt.autocomplete = "off"; const nl = el("label", "u-f"); nl.appendChild(nt); pb.appendChild(nl);
    const sv = el("button", "u-btn", t("Save")); sv.type = "button";
    sv.onclick = () => { const b = {action: "update", name: u.name, until: un.value || "", push: [...pb.querySelectorAll("input[data-k]:checked")].map(x => x.dataset.k),
      win: wc.checked ? {from: f.value || "00:00", to: to.value || "00:00", days: [...dy.querySelectorAll("input:checked")].map(x => +x.dataset.d)} : null};
      if (nt.value.trim()) b.ntfy = nt.value.trim();
      go(b).then(r => { if (r.ok) toast("✓ " + t("Saved")); }); };
    const ntc = el("button", "u-btn u-2", t("Remove own ntfy topic")); ntc.type = "button"; ntc.hidden = !u.ntfy;
    ntc.onclick = () => go({action: "update", name: u.name, ntfy: ""});
    mi.append(wl, wbox, ur, pb, sv, ntc);
    // phones
    const lk = UI.row({ic: "📱", t: t("Link a phone"), cls: "us-link", go: true, on: async () => { const r = await go({action: "link", name: u.name, keep: true}); if (!r.ok) return;
      const note = t("Scan with the camera of the phone of") + " " + u.name + ". " + t("Valid 10 minutes, only once. The phone is then logged in without a password.") + (r.secure ? "" : " ⚠ " + t("Without the secure page (https) the link goes unencrypted through the Wi-Fi."));
      if (window.qrShow) { const ov = qrShow(r.url, "📱 " + t("Link a phone") + " – " + u.name, {secret: true, note: note});
        const tick = setInterval(() => { if (!document.body.contains(ov)) { clearInterval(tick); usersLoad(); } }, 1500); }
      else prompt(note, r.url); }});
    acts.appendChild(lk);
    if (u.nopw) inn.appendChild(el("div", "u-mut", "🔑 " + t("No own password - logs in only with a linked phone.")));
    (u.devices || []).forEach(x => { const r = el("div", "u-row"), tx = el("span", "u-t"); tx.style.flex = "1"; tx.append(el("span", "", "📱 " + x.name + (x.me ? " (" + t("this device") + ")" : "") + (x.via === "link" ? " · QR" : "")),
        el("small", "", t("since") + " " + d2(x.t0) + " · " + t("last") + " " + d2(x.seen) + (x.ip ? " · " + x.ip : "")));
      const b = el("button", "sec", "✕"); b.type = "button"; b.title = t("Remove"); b.className = "sec us-dev-del";
      b.onclick = () => { if (confirm(t("Remove this device? It is logged out at once.") + "\n" + x.name)) go({action: "device_remove", name: u.name, id: x.id}); };
      r.append(tx, b); acts.appendChild(r); });
    acts.append(more, pwb, del); list.appendChild(row);
  });
  const add = fold("us-new", "n", "", "➕", t("Add a person")), af = el("div", "u-in"), nm = el("input"), pw = el("input"), rs = roleSel("family"), ab = el("button", "u-btn", t("Add user"));
  nm.type = "text"; nm.maxLength = 24; nm.placeholder = t("Name"); nm.id = "us-name"; pw.type = "password"; pw.maxLength = 64; pw.placeholder = t("Password (optional, 6–64)"); pw.autocomplete = "new-password"; pw.id = "us-pw";
  rs.id = "us-role"; ab.id = "us-add"; ab.type = "button";
  [nm, rs, pw].forEach(x => { const l = el("label", "u-f"); l.appendChild(x); af.appendChild(l); });
  ab.onclick = () => go({action: "add", name: nm.value, password: pw.value, role: rs.value});
  af.append(el("p", "u-mut", t("Without a password the person logs in only with a linked phone (QR code).")), ab); add.appendChild(af);
  if (list.childElementCount) box.appendChild(list); const l2 = el("div", "u-bl"); l2.append(add, about); box.append(l2, err);
  if (typeof trustLoad === "function") trustLoad(box);   // 639wh: into #trust-box (own fold «Trusted devices (n)») if it is there
}
</script>
"""
WEB_PAGE = WEB_PAGE.replace("</body>", USERS_JS + "</body>", 1)
