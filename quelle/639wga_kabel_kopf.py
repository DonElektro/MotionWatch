#@ MoveEye – Teil 639wga: Kabel am Kamerakopf in «Bauen» (Gehäuse v7, 3D von 639wd): Flachbandkabel, Servo-, Lampen- und Sensorkabel laufen vom Kopf ins Gehäuse und biegen sich beim Schwenken und Neigen mit; zu kurz = rot. Nur Anzeige, gerechnet wird vorher (639vh)
#@ Thema: gehaeuse
#@ Einstieg: GEH7_KABEL_JS (in GEH6_3D_MEHR, 639wd: B.kab7), _639wga_routes() (/build/kabel_v7.json; in ROUTE_HOOKS)
#@ Überschreibt: –
#@ Startet: –
#@ Tests: werkzeuge/werkstatt_v7_test.py, werkzeuge/werkstatt_kabel_test.gd, geh7_kabel_selftest
#@ Entscheide: Kabel länger und ausblendbar, Knopf «Kabel zeigen» ab Werk an und gespeichert (Besitzer 30.12.2026, freigegeben, Nr. gehaeuse-5)
# ----------------------------------------------------------------------------
# Dasselbe wie simulator3d/scripts/gehaeuse_kabel.gd, aus denselben Zahlen: Tabellen je Stellung (Mittellinie + Richtung der Breite) und
# Netze in Kabel-Koordinaten (Weg 0..1, quer, hoch). Hier wird nur zwischen zwei Stellungen gemischt und gezeichnet. Das Format steht in
# hardware/gehaeuse/Quellcode/beta7/beta7_kabel.py. 639wd ruft B.kab7 in paint6 auf, den Knopf «Kabel zeigen» hat es selbst (B.art6).
# ----------------------------------------------------------------------------
# Programmtext in der ZIP (wie 639wg): fehlt sie, fällt dieser Teil einfach weg und MoveEye startet im Kern.
GEH7K_PY = r'''
GEH7_KABEL_JS = r"""
// ---- 639wga: the cables at the camera head of the case v7 (the same as gehaeuse_kabel.gd of the simulator)
{
const K = {d: null, st: 0, m: {}, alt: {}, zu: false, v: "", an: false, ms: 0};   // st: 0 not loaded, 1 loading, 2 there, 3 not available
const norm = a => { const l = Math.hypot(a[0], a[1], a[2]) || 1; return [a[0] / l, a[1] / l, a[2] / l]; };
const kreuz = (a, b) => [a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0]];
function laden(fertig) {
  if (K.st) return; K.st = 1;
  fetch("/build/kabel_v7.json?v=/*KABELV*/").then(r => { if (!r.ok) throw new Error(r.status); return r.json(); })
    .then(d => { K.d = d; K.st = 2; if (B.kab7) B.kab7.ersetzt = d.ersetzt || []; fertig(); }).catch(() => { K.st = 3; });
}
function netze(g) {                                       // one mesh per piece, the colours of the wires per point
  const farb = new THREE.MeshStandardMaterial({vertexColors: true, roughness: 0.6, metalness: 0, side: THREE.DoubleSide});
  const rot = new THREE.MeshStandardMaterial({color: K.d.rot, emissive: K.d.rot, emissiveIntensity: 0.5, side: THREE.DoubleSide});
  K.m = {}; K.alt = {};
  ["schlaufe", "kopf"].forEach(st => {
    const v = [], n = [], c = [], f = [];
    K.d.netze.filter(x => x.stueck === st).forEach(x => {
      const o = v.length / 3, col = new THREE.Color(x.farbe);
      for (let i = 0; i < x.v.length; i += 3) { v.push(x.v[i] / 1e4, x.v[i + 1] * 1e-5, x.v[i + 2] * 1e-5); c.push(col.r, col.g, col.b); }
      for (let i = 0; i < x.n.length; i++) n.push(x.n[i] * 0.01);
      for (let i = 0; i < x.f.length; i++) f.push(o + x.f[i]);
    });
    const G = new THREE.BufferGeometry();
    G.setAttribute("position", new THREE.BufferAttribute(new Float32Array(v.length), 3));
    G.setAttribute("normal", new THREE.BufferAttribute(new Float32Array(v.length), 3));
    G.setAttribute("color", new THREE.BufferAttribute(new Float32Array(c), 3)); G.setIndex(f);
    const m = new THREE.Mesh(G, farb); m.name = "kabel7_" + st; m.frustumCulled = false; m.matrixAutoUpdate = false; m.visible = false;
    g.add(m); K.m[st] = {m, v: Float32Array.from(v), n: Float32Array.from(n), farb, rot};
  });
  K.g = g;
}
function linie(lage, grad) {                              // centre line and width direction between the two nearest positions
  const L = K.d.lagen[lage], w = L.winkel; let i = 0; while (i < w.length - 2 && grad > w[i + 1]) i++;
  const j = Math.min(i + 1, w.length - 1), m = j === i ? 0 : Math.max(0, Math.min(1, (grad - w[i]) / (w[j] - w[i]))), P = [], U = [];
  const a = L.p[i], b = L.p[j], c = L.u[i], d = L.u[j], mix = (x, y, q, k) => (x[q] + (y[q] - x[q]) * m) * k;
  for (let q = 0; q < a.length; q += 3) { P.push([mix(a, b, q, 1e-4), mix(a, b, q + 1, 1e-4), mix(a, b, q + 2, 1e-4)]); U.push([mix(c, d, q, 0.01), mix(c, d, q + 1, 0.01), mix(c, d, q + 2, 0.01)]); }
  return [P, U];
}
function zeichne(st, lage, grad) {
  const [P, U] = linie(lage, grad), W = [], n = P.length, N = K.m[st], G = N.m.geometry, vo = G.attributes.position.array, no = G.attributes.normal.array;
  for (let i = 0; i < n; i++) {                           // frame: u across the cable, w = t × u
    const a = P[Math.max(i - 1, 0)], b = P[Math.min(i + 1, n - 1)], t_ = norm([b[0] - a[0], b[1] - a[1], b[2] - a[2]]), u = U[i], p = u[0] * t_[0] + u[1] * t_[1] + u[2] * t_[2];
    U[i] = norm([u[0] - t_[0] * p, u[1] - t_[1] * p, u[2] - t_[2] * p]); W.push(kreuz(t_, U[i]));
  }
  for (let i = 0, e = 0; i < N.v.length; i += 3, e += 2) {
    const s = N.v[i] * (n - 1), k = Math.min(Math.floor(s), n - 2), m = s - k, y = N.v[i + 1], z = N.v[i + 2], nx = N.n[e], nz = N.n[e + 1];
    const p0 = P[Math.max(k - 1, 0)], p1 = P[k], p2 = P[k + 1], p3 = P[Math.min(k + 2, n - 1)]; let l = 0;
    for (let q = 0; q < 3; q++) {                         // round bends (Catmull-Rom)
      const u = U[k][q] + (U[k + 1][q] - U[k][q]) * m, w = W[k][q] + (W[k + 1][q] - W[k][q]) * m;
      vo[i + q] = 0.5 * (2 * p1[q] + (p2[q] - p0[q]) * m + (2 * p0[q] - 5 * p1[q] + 4 * p2[q] - p3[q]) * m * m + (3 * p1[q] - p0[q] - 3 * p2[q] + p3[q]) * m * m * m) + u * y + w * z;
      no[i + q] = u * nx + w * nz; l += no[i + q] * no[i + q];
    }
    l = Math.sqrt(l) || 1; no[i] /= l; no[i + 1] /= l; no[i + 2] /= l;
  }
  G.attributes.position.needsUpdate = true; G.attributes.normal.needsUpdate = true;
}
B.kab7 = {
  ersetzt: [],                                            // the stiff cables of the model that these replace
  bereit(linie6, g, fertig) {                             // are the cables there for this line? (loaded once, only when v7 is shown)
    if (linie6 !== "v7") return false;
    if (K.st === 0) laden(fertig);
    if (K.st !== 2) return false;
    if (K.g !== g || !K.m.kopf || K.m.kopf.m.parent !== g) netze(g);
    return true;
  },
  stelle(an, k, tg, dreh) {                               // pan + = right, tilt + = up (degrees, like the sliders)
    K.an = !!an; if (!K.m.kopf) return;
    K.m.schlaufe.m.visible = K.m.kopf.m.visible = K.an; if (!K.an) return;
    const t0 = performance.now(), L = K.d.lagen, v = tg.regen ? "kurz" : tg.haube && Math.abs(k.pan) <= L.haube.grenze_grad ? "haube" : "lang";
    if (K.alt.pan !== k.pan || K.alt.v !== v) { K.alt.pan = k.pan; K.alt.v = K.v = v; zeichne("schlaufe", v, -k.pan);
      K.zu = v !== "haube" && Math.abs(k.pan) > L[v].grenze_grad + 0.01; K.m.schlaufe.m.material = K.zu ? K.m.schlaufe.rot : K.m.schlaufe.farb; }
    if (K.alt.tilt !== k.tilt) { K.alt.tilt = k.tilt; zeichne("kopf", "kopf", k.tilt); }
    K.m.kopf.m.matrix.copy(dreh(k.pan)); K.m.kopf.m.matrixWorldNeedsUpdate = true;
    K.ms = Math.round((performance.now() - t0) * 10) / 10;
  },
  info: () => ({st: K.st, an: K.an, variante: K.v, zu_kurz: K.zu, ms: K.ms, spitze: K.m.schlaufe ? Math.round(Math.max(...Array.from(K.m.schlaufe.m.geometry.attributes.position.array).filter((x, i) => i % 3 === 1)) * 1e4) / 10 : 0}),
};
B.api.ansicht = (yaw, pitch, d) => { view(yaw, pitch, d); render(); };   // tests and pictures: the camera from any side
}
"""
GEH6_3D_MEHR.append(GEH7_KABEL_JS.replace("/*KABELV*/", hashlib.sha256(GEH7_KABEL.encode("utf-8")).hexdigest()[:16]))


def _639wga_routes(app, reply, body):                     # + 639wga: the numbers of the cables
    from flask import Response

    @app.route("/build/kabel_v7.json")
    def geh7_kabel_():
        return Response(GEH7_KABEL, mimetype="application/json", headers={"Cache-Control": "private, max-age=86400"})


ROUTE_HOOKS.append(_639wga_routes)


def geh7_kabel_selftest():
    d = json.loads(GEH7_KABEL)
    ids = {e["id"] for e in GEH7_M3["teile"]}
    assert set(d["ersetzt"]) <= ids and set(d["lagen"]) == {"lang", "kurz", "haube", "kopf"}, "cables: parts and positions"
    for k_, L_ in d["lagen"].items():
        assert len(L_["winkel"]) == len(L_["p"]) == len(L_["u"]) and all(len(x) == 3 * L_["n"] for x in L_["p"] + L_["u"]), ("cables", k_)
        assert L_["winkel"] == sorted(L_["winkel"]) and L_["winkel"][-1] >= L_["grenze_grad"] - 2, ("cables, range", k_)
    assert {n["stueck"] for n in d["netze"]} == {"schlaufe", "kopf"} and all(max(n["f"]) < len(n["v"]) // 3 for n in d["netze"]), "cables: meshes"
    arten = {e.get("art") for e in GEH7_M3["teile"]}
    assert {"kabel", "geplant", "kleinteil"} <= arten and not any(e.get("teil_von") for e in GEH6_M3["teile"]), "kinds of the parts only in v7"
    assert "B.kab7" in GEH6_3D and "B.kab7 =" in GEH7_KABEL_JS and 'b.id = "v6-art-"' in GEH6_JS, "page"
    return "Build: cables at the camera head (loop %d mm, with the rain hood %d mm)" % (d["lagen"]["lang"]["laenge_mm"], d["lagen"]["kurz"]["laenge_mm"])


SELFTEST_EXTRA.append(("Build: cables at the camera head (case v7)", geh7_kabel_selftest))
'''
zd_exec(GEH7K_PY and "\n" * 13 + GEH7K_PY, "639wga_kabel_kopf.py")   # 13 = the line before «GEH7K_PY = r'''»
