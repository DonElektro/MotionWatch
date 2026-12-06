#!/usr/bin/env python3
"""Builds the new «Alle Funktionen» list into the visitor page: seite.html (unpacked from part 620) -> neue_seite.html"""
import json, os, re, sys

H = os.path.dirname(os.path.abspath(__file__))
src = open(os.path.join(H, "seite.html"), encoding="utf-8").read()
RM = {}
for f in ("rm1.py", "rm2.py", "rm3.py", "rm4.py"):
    g = {}; exec(open(os.path.join(H, f), encoding="utf-8").read(), g); RM.update(g["RM"])
g = {}; exec(open(os.path.join(H, "neu.py"), encoding="utf-8").read(), g)
NEU, RM_G, AFU_RM, AFU_NEW = g["NEU"], g["RM_G"], g["AFU_RM"], g["AFU_NEW"]


def line(prefix):
    m = re.search(r"^" + re.escape(prefix) + r"(.*);?$", src, re.M)
    return m, json.loads(m.group(1).rstrip().rstrip(";"))


mG, AFG = line("const AFG = ")
mF, AFF = line("const AFF = ")
mU, AFU = line("const AFU = ")
assert len(AFG) == 18 and len(AFF) == 441, (len(AFG), len(AFF))
old = {f[1]: f for f in AFF}
gid = {g[2]: g[0] for g in AFG}
neu = {n[1][0]: n for n in NEU}
assert len(NEU) == 32 and len(neu) == 32

# the list (order and grouping of funktionen.md)
rows = []
for l in open(os.path.join(H, "funktionen.md"), encoding="utf-8"):
    if not l.startswith("| ") or l.startswith("| Gruppe"):
        continue
    grp, name, _s = [c.strip() for c in l.strip().strip("|").split("|")]
    g_id = gid[grp.split(" ", 1)[1]]
    if name.startswith("✨"):
        n = neu[name[1:].strip()]
        assert n[0] == g_id, name
        r = [g_id]
        for lang in n[1:]:
            r += list(lang)
        rows.append(r + [1])
    else:
        f = old[name]
        assert f[0] == g_id, name
        rn, rs = RM[name]
        if f[0] == "spiele" and f[3] == f[1]:
            rn = f[1]                          # game names stay the same in all languages
        rows.append(list(f) + [rn, rs, 0])
assert len(rows) == 473, len(rows)
assert all(len(r) == 12 and all(isinstance(x, str) and x for x in r[:11]) for r in rows)
extra = set(RM) - set(old)
if extra:
    print("RM ohne Zeile:", sorted(extra))
cnt = {}
for r in rows:
    cnt[r[0]] = cnt.get(r[0], 0) + 1
assert sorted(cnt) == sorted(g[0] for g in AFG)
newG = [list(g) + [RM_G[g[0]]] for g in AFG]
AFU["rm"] = AFU_RM
for k, v in AFU_NEW.items():
    AFU[k].update(v)
    AFU[k]["newg"] = {"de": "{k} neu", "en": "{k} new", "fr": "{k} nouvelles", "it": "{k} nuove", "rm": "{k} novas"}[k]

J = lambda o: json.dumps(o, ensure_ascii=False)
out = src
out = out.replace(mG.group(0), "const AFG = " + J(newG) + ";", 1)
out = out.replace(mF.group(0), "const AFF = " + J(rows) + ";   // [group, de name, de line, en, en, fr, fr, it, it, rm, rm, new]", 1)
out = out.replace(mU.group(0), "const AFU = " + J(AFU) + ";", 1)


def rep(a, b, n=1):
    global out
    c = out.count(a)
    if c != n:
        sys.exit("FEHLER: %d x %r" % (c, a[:90]))
    out = out.replace(a, b)


N, NN = len(rows), sum(r[11] for r in rows)
# ---- static numbers (without JavaScript the same as with it) ----
rep('data-to="441" id="af-cnt">441<', 'data-to="%d" id="af-cnt">%d<' % (N, N))
rep('data-u="link">Alle Funktionen ansehen (441) →', 'data-u="link">Alle Funktionen ansehen (%d) →' % N)
rep('<p class="af-sub" id="af-sub">441 Funktionen, die heute schon laufen</p>',
    '<p class="af-sub" id="af-sub"><b class="af-big">%d</b> Funktionen, die heute schon laufen <span class="af-newn">· davon %d neu</span></p>' % (N, NN))

# ---- CSS: groups that open and close, one line per feature, mark «neu», the big number ----
rep(""".afs h3{display:flex;align-items:center;gap:10px;font-size:1.2rem;padding-bottom:10px;border-bottom:1px solid var(--line);position:sticky;top:-6px;background:var(--night-2);z-index:1;padding-top:6px}""",
    """.afs{border-bottom:1px solid var(--line)}
.afs>summary{list-style:none;cursor:pointer;position:sticky;top:-6px;background:var(--night-2);z-index:1;padding-top:6px;-webkit-tap-highlight-color:transparent}
.afs>summary::-webkit-details-marker{display:none}
.afs>summary:focus-visible{outline:2px solid var(--amber);outline-offset:-2px;border-radius:10px}
.afs[open]>summary{border-bottom:1px solid var(--line)}
.afs h3{display:flex;align-items:center;gap:10px;font-size:1.2rem;padding-bottom:10px;min-height:44px;margin:0}
.afs h3 .afs-t{flex:1;min-width:0}
.afs>summary:hover .afs-t{color:var(--amber)}
.afs h3::after{content:"+";content:"+"/"";flex:none;width:26px;text-align:center;font:400 1.6rem/1 var(--f-body);color:var(--amber);transition:transform .2s var(--ease)}
.afs[open] h3::after{transform:rotate(45deg)}
.af-nb{font:500 .72rem/1 var(--f-mono);font-style:normal;color:var(--amber);border:1px solid color-mix(in srgb,var(--amber) 55%,transparent);border-radius:999px;padding:5px 8px;white-space:nowrap}""")
rep(""".afs li b{display:block;font-family:var(--f-display);font-weight:700;font-size:1.02rem;line-height:1.3}
.afs li span{display:block;color:var(--mist);font-size:.95rem;line-height:1.45;margin-top:2px}""",
    """.afs li{font-size:.95rem;line-height:1.45}
.afs li b{font-family:var(--f-display);font-weight:700;font-size:1.02rem;line-height:1.3}
.afs li span{color:var(--mist)}
.af-new{display:inline-block;font:600 .66rem/1 var(--f-mono);font-style:normal;text-transform:uppercase;letter-spacing:.04em;color:var(--night);background:var(--amber);border-radius:999px;padding:3px 6px;margin-left:6px;vertical-align:2px}
.af-big{display:block;font:700 clamp(2.2rem,7vw,3.6rem)/1 var(--f-display);color:var(--amber);margin:6px 0 4px;letter-spacing:-.01em}
.af-newn{color:var(--amber);white-space:nowrap}
.af-tools{display:flex;flex-wrap:wrap;align-items:center;justify-content:space-between;gap:8px 14px;padding:12px 0 6px}
.af-tap{color:var(--mist);font-size:.92rem;margin:0}
.af-all{padding:10px 14px;font-size:.9rem;min-height:44px}
@media (prefers-reduced-motion:reduce){.afs h3::after{transition:none}}""")
rep(""".afs{padding-bottom:10px}   /* .afs is a <section>: without this it gets the page section padding (64 px) below each group */""",
    """.afs{padding-top:4px;padding-bottom:0}.afs[open]{padding-bottom:10px}   /* 4.44: .afs is a <details> (open / close) */""")

# ---- JavaScript ----
rep("const AFI = {de: 0, en: 1, fr: 2, it: 3};", "const AFI = {de: 0, en: 1, fr: 2, it: 3, rm: 4};\nconst afOpen = new Set();                              // groups the visitor opened (kept while searching)")
rep("""  $("#af-title").textContent = u.title; $("#af-sub").textContent = u.sub.replace("{n}", n);""",
    """  const nn = AFF.filter(f => f[11]).length, sp = u.sub.split("{n}");
  $("#af-title").textContent = u.title;
  $("#af-sub").innerHTML = afEsc(sp[0]) + `<b class="af-big">${n}</b>` + afEsc(sp.slice(1).join(String(n))) + (nn ? ` <span class="af-newn">· ${afEsc(u.newn.replace("{k}", nn))}</span>` : "");""")
rep("""  afBody.innerHTML = AFG.map(g => {
    const rows = AFF.filter(f => f[0] === g[0]);
    return `<section class="afs" id="afs-${g[0]}" aria-labelledby="afh-${g[0]}"><h3 id="afh-${g[0]}"><span aria-hidden="true">${g[1]}</span>${afEsc(g[2 + i])} <small>${rows.length}</small></h3><ul>` +
      rows.map(f => `<li><b>${afEsc(f[1 + 2 * i])}</b><span>${afEsc(f[2 + 2 * i])}</span></li>`).join("") + "</ul></section>";
  }).join("") + """,
    """  afBody.innerHTML = `<div class="af-tools"><p class="af-tap">${afEsc(u.tap)}</p><button type="button" class="btn btn-ghost af-all" id="af-all"></button></div>` + AFG.map(g => {
    const rows = AFF.filter(f => f[0] === g[0]), k = rows.filter(f => f[11]).length;
    return `<details class="afs" id="afs-${g[0]}"${afOpen.has(g[0]) ? " open" : ""}><summary><h3 id="afh-${g[0]}"><span aria-hidden="true">${g[1]}</span><span class="afs-t">${afEsc(g[2 + i])}</span> <small>${rows.length}</small>${k ? ` <em class="af-nb">${afEsc(u.newg.replace("{k}", k))}</em>` : ""}</h3></summary><ul>` +
      rows.map(f => `<li><b>${afEsc(f[1 + 2 * i])}</b>${f[11] ? `<i class="af-new">${afEsc(u.new)}</i>` : ""} <span>${afEsc(f[2 + 2 * i])}</span></li>`).join("") + "</ul></details>";
  }).join("") + """)
rep("""  $("#af-empty-x").addEventListener("click", () => { afQ.value = ""; afFilter(); afQ.focus(); });
  afBody.querySelectorAll(".afs li").forEach(li => { li._b = li.firstChild.textContent; li._s = li.lastChild.textContent; li._n = afNorm(li._b + " " + li._s); });""",
    """  $("#af-empty-x").addEventListener("click", () => { afQ.value = ""; afFilter(); afQ.focus(); });
  $("#af-all").addEventListener("click", afAll);
  afBody.querySelectorAll(".afs li").forEach(li => { li._bE = li.querySelector("b"); li._sE = li.querySelector("span"); li._b = li._bE.textContent; li._s = li._sE.textContent; li._n = afNorm(li._b + " " + li._s); });""")
rep("""      if (ok) { c++; li.firstChild.innerHTML = afMark(li._b, terms); li.lastChild.innerHTML = afMark(li._s, terms); }
    });
    sec.hidden = c === 0; k += c;""",
    """      if (ok) { c++; li._bE.innerHTML = afMark(li._b, terms); li._sE.innerHTML = afMark(li._s, terms); }
    });
    sec.hidden = c === 0; k += c;
    sec.open = terms.length ? c > 0 : afOpen.has(sec.id.slice(4));   // searching opens the groups with hits; afterwards as before""")
rep("""  if (!force) afBody.scrollTop = 0;
}""", """  afAllLabel();
  if (!force) afBody.scrollTop = 0;
}
/* open / close: all at once, or one group (the visitor's choice is kept, also over a search) */
const afVis = () => [...afBody.querySelectorAll(".afs")].filter(d => !d.hidden);
function afAllLabel() {
  const b = $("#af-all"); if (!b) return;
  const u = AFU[AFU[lang] ? lang : "de"], v = afVis();
  b.textContent = v.length && v.every(d => d.open) ? u.shut : u.open;
}
function afAll() {
  const v = afVis(), open = !v.every(d => d.open);
  v.forEach(d => { d.open = open; if (!afQLast) { if (open) afOpen.add(d.id.slice(4)); else afOpen.delete(d.id.slice(4)); } });
  afAllLabel();
}
afBody.addEventListener("click", e => {
  const s = e.target.closest(".afs > summary"); if (!s) return;
  const d = s.parentNode, id = d.id.slice(4);
  if (!afQLast) { if (d.open) afOpen.delete(id); else afOpen.add(id); }   // the click toggles it right after this
  setTimeout(afAllLabel, 0);
});""")
rep("""    out.push(`${g[2 + i]} (${rows.length})`); rows.forEach(f => out.push(`– ${f[1 + 2 * i]}: ${f[2 + 2 * i]}`)); out.push(""); });
  out.push(u.sub.replace("{n}", AFF.length) + ".");""",
    """    out.push(`${g[2 + i]} (${rows.length})`); rows.forEach(f => out.push(`– ${f[1 + 2 * i]}${f[11] ? " (" + u.new + ")" : ""}: ${f[2 + 2 * i]}`)); out.push(""); });
  out.push(u.sub.replace("{n}", AFF.length) + " · " + u.newn.replace("{k}", AFF.filter(f => f[11]).length) + ".");""")
rep("""  const t = afBody.querySelector(a.getAttribute("href")); if (t) afBody.scrollTo({top: t.offsetTop - 4, behavior: still ? "auto" : "smooth"}); });""",
    """  const t = afBody.querySelector(a.getAttribute("href")); if (!t) return;
  if (!t.open) { t.open = true; if (!afQLast) afOpen.add(t.id.slice(4)); afAllLabel(); }   // jumping to a group opens it
  afBody.scrollTo({top: t.getBoundingClientRect().top - afBody.getBoundingClientRect().top + afBody.scrollTop - 4, behavior: still ? "auto" : "smooth"}); });""")

open(os.path.join(H, "neue_seite.html"), "w", encoding="utf-8").write(out)
print("ok: %d Gruppen, %d Funktionen, davon %d neu; pro Gruppe %s" % (len(newG), N, NN, cnt))

