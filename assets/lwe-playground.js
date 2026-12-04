/* LWE playground: educational Regev-style toy, NOT ML-KEM, NOT secure.
   Row-vector convention: b = sA + e, u = Ar, v = b.r + m*q/2, d = v - s.u.
   The arithmetic block below is pure and is tested under Node against the Python reference. */
(function (root) {
  "use strict";
  // ---------- pure arithmetic ----------
  function mod(a, q) { return ((a % q) + q) % q; }
  function centered(a, q) { var x = mod(a, q); return x > q / 2 ? x - q : x; }
  function circDist(x, y, q) { var d = mod(x - y, q); return Math.min(d, q - d); }
  function dot(a, b) { var s = 0; for (var i = 0; i < a.length; i++) s += a[i] * b[i]; return s; }
  function vecMat(v, A) { var m = A[0].length, out = []; for (var j = 0; j < m; j++) { var s = 0; for (var i = 0; i < A.length; i++) s += v[i] * A[i][j]; out.push(s); } return out; }
  function matVec(A, r) { return A.map(function (row) { return dot(row, r); }); }
  function decodeBit(d, q) { return circDist(d, q / 2, q) < circDist(d, 0, q) ? 1 : 0; }
  function trace(S) {
    var q = S.q, sA = vecMat(S.s, S.A);
    var b = sA.map(function (x, j) { return mod(x + S.e[j], q); });
    var Ar = matVec(S.A, S.r), u = Ar.map(function (x) { return mod(x, q); });
    var br = dot(b, S.r), mq = S.m * (q / 2), v = mod(br + mq, q);
    var su = dot(S.s, u), d = mod(v - su, q), noise = centered(dot(S.e, S.r), q);
    return { sA: sA, b: b, Ar: Ar, u: u, br: br, mq: mq, v: v, su: su, d: d, er: dot(S.e, S.r), noise: noise,
             bit: decodeBit(d, q), thr: q / 4, sAr: dot(sA, S.r), ok: Math.abs(noise) < q / 4 };
  }
  function validate(S) {
    var err = [], n = S.A.length, m = n ? S.A[0].length : 0;
    function ints(a) { return a.every(function (x) { return Number.isInteger(x); }); }
    if (!Number.isInteger(S.q) || S.q < 4 || S.q % 2 !== 0) err.push("q must be a positive even integer, at least 4 (the binary encoding places a 1 bit at q/2).");
    else if (S.q > 4096) err.push("q is limited to 4096 in the playground so the circle stays readable.");
    if (!(S.m === 0 || S.m === 1)) err.push("The message m must be a single bit, 0 or 1.");
    if (!S.A.every(function (r) { return ints(r); })) err.push("Every entry of A must be an integer.");
    if (!ints(S.s)) err.push("Every entry of s must be an integer.");
    if (!ints(S.e)) err.push("Every entry of e must be an integer.");
    if (!ints(S.r)) err.push("Every entry of r must be an integer.");
    if (S.s.length !== n) err.push("s needs " + n + " entries (one per row of A); it has " + S.s.length + ".");
    if (S.e.length !== m) err.push("e needs " + m + " entries (one per column of A); it has " + S.e.length + ".");
    if (S.r.length !== m) err.push("r needs " + m + " entries (one per column of A); it has " + S.r.length + ".");
    return err;
  }
  function gcd(a, b) { a = Math.abs(a); b = Math.abs(b); while (b) { var t = a % b; a = b; b = t; } return a; }
  function modInv(a, q) { a = mod(a, q); for (var x = 1; x < q; x++) if ((a * x) % q === 1) return x; return null; }
  // solve x*M = rhs (mod q), M square. Needs pivots coprime to q. Returns array or null.
  function solveMod(M, rhs, q) {
    var n = M.length, rows = [];
    for (var i = 0; i < n; i++) { var row = []; for (var j = 0; j < n; j++) row.push(mod(M[j][i], q)); row.push(mod(rhs[i], q)); rows.push(row); }
    for (var c = 0; c < n; c++) {
      var p = -1; for (var r = c; r < n; r++) if (gcd(rows[r][c], q) === 1) { p = r; break; }
      if (p < 0) return null;
      var t = rows[c]; rows[c] = rows[p]; rows[p] = t;
      var inv = modInv(rows[c][c], q); rows[c] = rows[c].map(function (x) { return mod(x * inv, q); });
      for (var k = 0; k < n; k++) if (k !== c && rows[k][c]) { var f = rows[k][c]; rows[k] = rows[k].map(function (x, idx) { return mod(x - f * rows[c][idx], q); }); }
    }
    return rows.map(function (r) { return r[n]; });
  }
  function bruteForce(A, b, q, bound, limit) {
    var n = A.length, total = Math.pow(q, n); if (total > (limit || 300000)) return null;
    var hits = [], cand = new Array(n).fill(0);
    for (var idx = 0; idx < total; idx++) {
      var x = idx; for (var i = 0; i < n; i++) { cand[i] = x % q; x = Math.floor(x / q); }
      var sA = vecMat(cand, A), ok = true;
      for (var j = 0; j < b.length; j++) if (Math.abs(centered(b[j] - sA[j], q)) > bound) { ok = false; break; }
      if (ok) hits.push(cand.slice());
    }
    return hits;
  }
  function combos(m, n) { var out = []; (function rec(st, cur) { if (cur.length === n) { out.push(cur.slice()); return; } for (var i = st; i < m; i++) { cur.push(i); rec(i + 1, cur); cur.pop(); } })(0, []); return out; }
  function recover(S, vec) { // try column subsets of size n until one has unit pivots
    var n = S.A.length, m = S.A[0].length;
    if (m < n) return { cols: null, sol: null };
    var cs = combos(m, n);
    for (var i = 0; i < cs.length; i++) {
      var M = S.A.map(function (row) { return cs[i].map(function (j) { return row[j]; }); });
      var sol = solveMod(M, cs[i].map(function (j) { return vec[j]; }), S.q);
      if (sol) return { cols: cs[i], sol: sol };
    }
    return { cols: null, sol: null };
  }
  function noiseTable(e, q, m) {
    var rows = [], total = Math.pow(2, m);
    for (var k = 0; k < total; k++) { var r = []; for (var j = 0; j < m; j++) r.push((k >> (m - 1 - j)) & 1); var nz = centered(dot(e, r), q); rows.push({ r: r, noise: nz, ok: Math.abs(nz) < q / 4 }); }
    return rows;
  }
  var API = { mod: mod, centered: centered, circDist: circDist, dot: dot, vecMat: vecMat, matVec: matVec, decodeBit: decodeBit, trace: trace,
              validate: validate, solveMod: solveMod, bruteForce: bruteForce, recover: recover, noiseTable: noiseTable,
              DEFAULTS: { A: [[2, 1, 5], [4, 3, 2]], s: [3, 5], e: [1, -1, 2], q: 32, r: [1, 0, 1], m: 1 } };
  if (typeof module !== "undefined" && module.exports) { module.exports = API; }
  root.LWE = API;

  // ---------- UI ----------
  if (typeof document === "undefined") return;
  var $ = function (id) { return document.getElementById(id); };
  var NS = "http://www.w3.org/2000/svg";
  function el(tag, attrs, kids) { var e = document.createElement(tag); for (var k in (attrs || {})) { if (k === "text") e.textContent = attrs[k]; else if (k === "html") e.innerHTML = attrs[k]; else e.setAttribute(k, attrs[k]); } (kids || []).forEach(function (c) { e.appendChild(c); }); return e; }
  function sv(tag, attrs, text) { var e = document.createElementNS(NS, tag); for (var k in attrs) e.setAttribute(k, attrs[k]); if (text != null) e.textContent = text; return e; }
  function parseList(txt) { txt = txt.trim(); if (!txt) return []; return txt.split(/[\s,]+/).map(function (t) { return /^-?\d+$/.test(t) ? parseInt(t, 10) : NaN; }); }
  function fmt(a) { return "[" + a.join(", ") + "]"; }
  function parseMatrix(txt) { return txt.trim().split(/\n|;/).filter(function (l) { return l.trim(); }).map(parseList); }
  function matText(A) { return A.map(function (r) { return r.join(", "); }).join("\n"); }

  var ui = { sel: { op: "sA", idx: 0 } };
  function readState() {
    var A = parseMatrix($("in-A").value), errs = [];
    if (A.some(function (r) { return r.length !== A[0].length; })) errs.push("All rows of A must have the same number of entries.");
    return { S: { A: A, s: parseList($("in-s").value), e: parseList($("in-e").value), q: parseInt($("in-q").value, 10), r: parseList($("in-r").value), m: parseInt($("in-m").value, 10) }, pre: errs };
  }
  function setState(S) { $("in-A").value = matText(S.A); $("in-s").value = S.s.join(", "); $("in-e").value = S.e.join(", "); $("in-q").value = S.q; $("in-r").value = S.r.join(", "); $("in-m").value = S.m; }

  function stepList(items) { var ol = el("ol", { "class": "calc" }); items.forEach(function (t) { ol.appendChild(el("li", { html: t })); }); return ol; }
  function dotExpr(a, b) { return a.map(function (x, i) { return x + "&times;" + (b[i] < 0 ? "(" + b[i] + ")" : b[i]); }).join(" + "); }

  function renderCalc(S, T) {
    var q = S.q, n = S.A.length, m = S.A[0].length, box = $("calc"); box.innerHTML = "";
    var kg = [], i, j;
    for (j = 0; j < m; j++) { var col = S.A.map(function (r) { return r[j]; }); kg.push("Column " + (j + 1) + " of A is " + fmt(col) + ": " + dotExpr(S.s, col) + " = <b>" + T.sA[j] + "</b>"); }
    kg.push("sA = " + fmt(T.sA) + "; add e = " + fmt(S.e) + " &rarr; " + fmt(T.sA.map(function (x, j) { return x + S.e[j]; })));
    kg.push("Reduce mod " + q + ": <b>b = " + fmt(T.b) + "</b>. Alice publishes A and b and keeps s.");
    box.appendChild(el("h3", { text: "1. Key generation (Alice)" })); box.appendChild(stepList(kg));
    var en = [];
    for (i = 0; i < n; i++) en.push("Row " + (i + 1) + " of A is " + fmt(S.A[i]) + ": " + dotExpr(S.A[i], S.r) + " = <b>" + T.Ar[i] + "</b> &rarr; mod " + q + " = " + T.u[i]);
    en.push("<b>u = " + fmt(T.u) + "</b>");
    en.push("b&middot;r = " + dotExpr(T.b, S.r) + " = <b>" + T.br + "</b>");
    en.push("m&middot;q/2 = " + S.m + " &times; " + (q / 2) + " = <b>" + T.mq + "</b>");
    en.push("v = (" + T.br + " + " + T.mq + ") mod " + q + " = <b>" + T.v + "</b>. Bob sends (u, v) = (" + fmt(T.u) + ", " + T.v + ").");
    box.appendChild(el("h3", { text: "2. Encryption (Bob)" })); box.appendChild(stepList(en));
    var de = ["s&middot;u = " + dotExpr(S.s, T.u) + " = <b>" + T.su + "</b>",
              "d = (v &minus; s&middot;u) mod " + q + " = (" + T.v + " &minus; " + T.su + ") mod " + q + " = <b>" + T.d + "</b>",
              "Distance to 0 = " + circDist(T.d, 0, q) + ", distance to q/2 = " + circDist(T.d, q / 2, q) + " &rarr; decoded bit <b>" + T.bit + "</b>" + (T.bit === S.m ? " (correct)" : " (<span class=\"bad\">WRONG, original m = " + S.m + "</span>)")];
    box.appendChild(el("h3", { text: "3. Decryption (Alice)" })); box.appendChild(stepList(de));
  }

  // matrix multiplication visual
  function renderMatrix(S, T) {
    var host = $("viz-matrix"); host.innerHTML = "";
    var n = S.A.length, m = S.A[0].length, op = ui.sel.op, idx = ui.sel.idx;
    var ops = el("div", { "class": "seg" });
    [["sA", "sA (row s, columns of A)"], ["Ar", "Ar (rows of A, column r)"]].forEach(function (o) {
      var b = el("button", { type: "button", "class": op === o[0] ? "on" : "", text: o[1] }); b.onclick = function () { ui.sel = { op: o[0], idx: 0 }; renderAll(); }; ops.appendChild(b);
    }); host.appendChild(ops);
    var count = op === "sA" ? m : n; if (idx >= count) idx = ui.sel.idx = 0;
    function table(rows, hiRow, hiCol, label, clickable) {
      var t = el("table", { "class": "mx" }); t.appendChild(el("caption", { text: label }));
      rows.forEach(function (r, i) { var tr = el("tr"); r.forEach(function (x, j) { var td = el("td", { text: x }); if (hiRow === i || hiCol === j || hiRow === "all") td.className = "hi"; if (clickable) td.onclick = function () { ui.sel.idx = clickable === "col" ? j : i; renderAll(); }; tr.appendChild(td); }); t.appendChild(tr); }); return t;
    }
    var wrap = el("div", { "class": "mxrow" });
    if (op === "sA") {
      wrap.appendChild(table([S.s], "all", -1, "s (1 x " + n + ")"));
      wrap.appendChild(el("span", { "class": "opx", text: "×" }));
      wrap.appendChild(table(S.A, -1, idx, "A (" + n + " x " + m + ")", "col"));
      wrap.appendChild(el("span", { "class": "opx", text: "=" }));
      var t = table([T.sA], 0, idx, "sA (1 x " + m + ")", "col"); wrap.appendChild(t);
      host.appendChild(wrap);
      var col = S.A.map(function (r) { return r[idx]; });
      host.appendChild(el("p", { "class": "note", html: "Output entry " + (idx + 1) + " = row vector s times <b>column " + (idx + 1) + "</b> of A = " + dotExpr(S.s, col) + " = <b>" + T.sA[idx] + "</b>. Click a column to change it." }));
    } else {
      wrap.appendChild(table(S.A, idx, -1, "A (" + n + " x " + m + ")", "row"));
      wrap.appendChild(el("span", { "class": "opx", text: "×" }));
      wrap.appendChild(table(S.r.map(function (x) { return [x]; }), -1, 0, "r (" + m + " x 1)")); wrap.lastChild.querySelectorAll("td").forEach(function (td) { td.className = "hi"; });
      wrap.appendChild(el("span", { "class": "opx", text: "=" }));
      wrap.appendChild(table(T.Ar.map(function (x) { return [x]; }), idx, -1, "Ar (" + n + " x 1)", "row"));
      host.appendChild(wrap);
      host.appendChild(el("p", { "class": "note", html: "Output entry " + (idx + 1) + " = <b>row " + (idx + 1) + "</b> of A times r = " + dotExpr(S.A[idx], S.r) + " = <b>" + T.Ar[idx] + "</b>. Click a row to change it." }));
    }
  }

  // circular number line
  function renderCircle(S, T) {
    var q = S.q, host = $("viz-circle"); host.innerHTML = "";
    var R = 120, cx = 160, cy = 150, svg = sv("svg", { viewBox: "-30 0 380 300", "class": "vz", role: "img", "aria-label": "Circle of " + q + " points showing 0, q/2 and the decrypted value d" });
    function pt(k, rad) { var a = -Math.PI / 2 + 2 * Math.PI * k / q; return [cx + rad * Math.cos(a), cy + rad * Math.sin(a)]; }
    function arc(k0, k1, cls) { // arc from k0 to k1 going clockwise
      var a = pt(k0, R), b = pt(k1, R), span = mod(k1 - k0, q), large = span > q / 2 ? 1 : 0;
      svg.appendChild(sv("path", { d: "M" + a[0] + " " + a[1] + " A" + R + " " + R + " 0 " + large + " 1 " + b[0] + " " + b[1], "class": cls, fill: "none" }));
    }
    // decoding regions
    arc(mod(-q / 4, q), q / 4, "reg0"); arc(q / 4, 3 * q / 4, "reg1");
    svg.appendChild(sv("circle", { cx: cx, cy: cy, r: R, "class": "ring", fill: "none" }));
    var step = q <= 64 ? 1 : Math.ceil(q / 64);
    for (var k = 0; k < q; k += step) { var p1 = pt(k, R - 4), p2 = pt(k, R + 4); svg.appendChild(sv("line", { x1: p1[0], y1: p1[1], x2: p2[0], y2: p2[1], "class": "tick" })); }
    function mark(k, label, cls, rad) { var p = pt(k, R), l = pt(k, R + rad); svg.appendChild(sv("circle", { cx: p[0], cy: p[1], r: 6, "class": cls })); svg.appendChild(sv("text", { x: l[0], y: l[1] + 4, "text-anchor": "middle", "class": "lbl" }, label)); }
    mark(0, "0", "m0", 20); mark(q / 2, "q/2 = " + (q / 2), "m1", 22);
    [q / 4, 3 * q / 4].forEach(function (k) { var p = pt(k, R); svg.appendChild(sv("circle", { cx: p[0], cy: p[1], r: 3, "class": "bnd" })); });
    mark(T.d, "d = " + T.d, T.bit === S.m ? "md" : "mbad", 20);
    svg.appendChild(sv("text", { x: cx, y: cy - 6, "text-anchor": "middle", "class": "lbl big" }, "mod " + q));
    svg.appendChild(sv("text", { x: cx, y: cy + 14, "text-anchor": "middle", "class": "lbl" }, "decoded bit " + T.bit));
    host.appendChild(svg);
    var legend = el("p", { "class": "note", html: "<span class=\"sw s0\"></span> region that decodes to 0 &nbsp; <span class=\"sw s1\"></span> region that decodes to 1 &nbsp; The small dots mark q/4 and 3q/4, where the decision flips. Values wrap: " + q + " is the same point as 0." });
    host.appendChild(legend);
    // wraparound explorer
    var row = el("div", { "class": "wrapx" }); row.innerHTML = "<label>Try any integer x: <input id='wrap-x' type='number' value='-45' step='1'></label> <span id='wrap-out'></span>";
    host.appendChild(row);
    function upd() { var x = parseInt($("wrap-x").value, 10); if (isNaN(x)) { $("wrap-out").textContent = ""; return; } $("wrap-out").innerHTML = x + " mod " + q + " = <b>" + mod(x, q) + "</b> (centered " + centered(x, q) + ", " + (Math.floor(x / q)) + " full turns " + (x >= 0 ? "forward" : "back") + ")"; }
    $("wrap-x").oninput = upd; upd();
  }

  // cancellation
  function renderCancel(S, T) {
    var host = $("viz-cancel"); host.innerHTML = "";
    var q = S.q;
    var html = "<table class='cancel'><tr><th></th><th>symbolic</th><th>value</th></tr>" +
      "<tr><td>v (before mod)</td><td>(sA)&middot;r + <b class='cn'>e&middot;r</b> + m&middot;q/2</td><td>" + T.sAr + " + " + T.er + " + " + T.mq + " = " + (T.sAr + T.er + T.mq) + "</td></tr>" +
      "<tr><td>s&middot;u</td><td>s&middot;(Ar) = (sA)&middot;r</td><td>" + T.su + "</td></tr>" +
      "<tr class='res'><td>v &minus; s&middot;u</td><td><s class='cx'>(sA)&middot;r</s> &minus; <s class='cx'>(sA)&middot;r</s> + e&middot;r + m&middot;q/2</td><td>" + (T.sAr + T.er + T.mq - T.su) + " &equiv; <b>" + T.d + "</b> (mod " + q + ")</td></tr></table>" +
      "<p class='note'>The secret-dependent term (sA)&middot;r = " + T.sAr + " appears in both lines and cancels. What remains is m&middot;q/2 = " + T.mq + " plus the residual error e&middot;r = " + T.er + (Math.abs(T.er) !== Math.abs(T.noise) ? " (= " + T.noise + " on the circle)" : "") + ". Alice never computes r or e&middot;r; rounding removes the small leftover.</p>";
    host.innerHTML = html;
  }

  // encoding bar
  function renderBar(S, T) {
    var q = S.q, host = $("viz-bar"); host.innerHTML = "";
    var W = 560, H = 96, svg = sv("svg", { viewBox: "0 0 " + W + " " + H, "class": "vz wide", role: "img", "aria-label": "Number line from 0 to q-1 with decoding regions" });
    function x(v) { return 20 + (W - 40) * v / q; }
    var segs = [[0, q / 4, "reg0"], [q / 4, 3 * q / 4, "reg1"], [3 * q / 4, q, "reg0"]];
    segs.forEach(function (s) { svg.appendChild(sv("rect", { x: x(s[0]), y: 30, width: x(s[1]) - x(s[0]), height: 26, "class": "b" + s[2] })); });
    [["0 (bit 0)", 0], ["q/4", q / 4], ["q/2 (bit 1)", q / 2], ["3q/4", 3 * q / 4]].forEach(function (t) { svg.appendChild(sv("line", { x1: x(t[1]), y1: 26, x2: x(t[1]), y2: 60, "class": "tick" })); svg.appendChild(sv("text", { x: x(t[1]), y: 76, "text-anchor": "middle", "class": "lbl" }, t[0])); });
    svg.appendChild(sv("text", { x: x(q), y: 76, "text-anchor": "end", "class": "lbl" }, "q"));
    var dx = x(T.d); svg.appendChild(sv("path", { d: "M" + dx + " 28 l-6 -14 h12 z", "class": T.bit === S.m ? "md" : "mbad" })); svg.appendChild(sv("text", { x: dx, y: 12, "text-anchor": "middle", "class": "lbl" }, "d = " + T.d));
    host.appendChild(svg);
    host.appendChild(el("p", { "class": "note", html: "Values in the shaded 0 regions decode to 0; the middle region decodes to 1. A sent 1 starts at q/2 = " + (q / 2) + " and the noise moves it by " + T.noise + ". It stays in the 1 region as long as the move is smaller than q/4 = " + (q / 4) + "." }));
  }

  // noise
  function renderNoise(S, T) {
    var host = $("viz-noise"); host.innerHTML = "";
    var q = S.q, m = S.A[0].length;
    var head = "<p class='note'>Residual noise for <b>this</b> r: e&middot;r = " + T.er + (T.er !== T.noise ? " (centered " + T.noise + ")" : "") + ". Threshold: |noise| &lt; q/4 = " + T.thr + ". Margin: " + (T.thr - Math.abs(T.noise)) + ". <span class='" + (T.ok ? "good" : "bad") + "'>" + (T.ok ? "Decryption is safe." : "Decryption fails (or ties).") + "</span></p>";
    host.innerHTML = head;
    if (m > 6) { host.appendChild(el("p", { "class": "note", text: "The all-r chart is shown for up to 6 columns." })); return; }
    var tab = LWE.noiseTable(S.e, q, m), maxAbs = Math.max(q / 4 * 1.4, Math.max.apply(null, tab.map(function (t) { return Math.abs(t.noise); })) * 1.1);
    var W = 560, rowH = 16, H = tab.length * rowH + 30, svg = sv("svg", { viewBox: "0 0 " + W + " " + H, "class": "vz wide", role: "img", "aria-label": "Noise for every binary r compared with the q/4 threshold" });
    var cx = 300, scale = 240 / maxAbs;
    svg.appendChild(sv("line", { x1: cx, y1: 6, x2: cx, y2: H - 18, "class": "tick" }));
    [-1, 1].forEach(function (sg) { svg.appendChild(sv("line", { x1: cx + sg * T.thr * scale, y1: 6, x2: cx + sg * T.thr * scale, y2: H - 18, "class": "thr" })); });
    svg.appendChild(sv("text", { x: cx + T.thr * scale, y: H - 4, "text-anchor": "middle", "class": "lbl" }, "+q/4"));
    svg.appendChild(sv("text", { x: cx - T.thr * scale, y: H - 4, "text-anchor": "middle", "class": "lbl" }, "-q/4"));
    tab.forEach(function (t, i) {
      var y = 8 + i * rowH, w = t.noise * scale, cur = t.r.join("") === S.r.join("");
      svg.appendChild(sv("text", { x: 4, y: y + 11, "class": "lbl mono" + (cur ? " cur" : "") }, "r=" + t.r.join("")));
      svg.appendChild(sv("rect", { x: w >= 0 ? cx : cx + w, y: y, width: Math.abs(w), height: rowH - 4, "class": t.ok ? "nok" : "nbad" + (cur ? " curbar" : "") }));
      svg.appendChild(sv("text", { x: w >= 0 ? cx + w + 4 : cx + w - 4, y: y + 11, "text-anchor": w >= 0 ? "start" : "end", "class": "lbl" }, String(t.noise)));
    });
    var wrap = el("div", { "class": "chartwrap" }); wrap.appendChild(svg); host.appendChild(wrap);
    var fails = tab.filter(function (t) { return !t.ok; }).length;
    host.appendChild(el("p", { "class": "note", text: fails + " of " + tab.length + " binary r vectors fail with this e and q. Bars past a dashed line mean the bit would be misread." }));
  }

  // secret recovery
  function renderRecovery(S, T) {
    var host = $("viz-recover"); host.innerHTML = "";
    var q = S.q, n = S.A.length, m = S.A[0].length, out = [];
    out.push("<p class='note'>The attacker sees A and b. With no error, b = sA exactly. With error, b is slightly off.</p>");
    var exact = T.sA.map(function (x) { return mod(x, q); });
    var ex = LWE.recover(S, exact), no = LWE.recover(S, T.b);
    function fmtRec(r, label, truth) {
      if (!r.cols) return "<p>" + label + ": no choice of " + n + " columns has pivots coprime to q = " + q + " (or A has fewer than " + n + " columns), so elimination cannot run. Try odd entries or a different q.</p>";
      var same = r.sol.every(function (x, i) { return x === mod(truth[i], q); });
      return "<p>" + label + ": using columns " + r.cols.map(function (c) { return c + 1; }).join(" and ") + " &rarr; s' = <b>" + fmt(r.sol) + "</b> " + (same ? "<span class='good'>matches the true s</span>" : "<span class='bad'>does not match the true s = " + fmt(S.s) + ", and nothing in the equations says so</span>") + ".</p>";
    }
    out.push("<h4>Gaussian elimination</h4>");
    out.push(fmtRec(ex, "Without errors (b = sA)", S.s));
    out.push(fmtRec(no, "With errors (published b)", S.s));
    var bound = Math.max.apply(null, S.e.map(Math.abs));
    var bf = LWE.bruteForce(S.A, T.b, q, bound), bf0 = LWE.bruteForce(S.A, T.b, q, 0);
    out.push("<h4>Brute force over all " + n + "-entry secrets (" + Math.pow(q, n) + " candidates)</h4>");
    if (bf === null) out.push("<p class='note'>Too many candidates (" + Math.pow(q, n) + ") to enumerate in the browser. That is the point: the search space grows as q<sup>n</sup>.</p>");
    else {
      var found = bf.some(function (c) { return c.every(function (x, i) { return x === mod(S.s[i], q); }); });
      out.push("<p>Exact match required (error allowed = 0): <b>" + bf0.length + "</b> candidates" + (bf0.length ? "" : " &mdash; the error makes exact solving fail") + ".</p>");
      out.push("<p>Residual allowed up to |e| max = " + bound + ": <b>" + bf.length + "</b> candidates" + (found ? ", including the true secret" : ", <span class='bad'>true secret not included</span>") + (bf.length > 1 ? ". Several plausible answers survive because this toy is tiny." : "") + "</p>");
      if (bf.length && bf.length <= 8) out.push("<p class='note'>Candidates: " + bf.map(fmt).join(", ") + "</p>");
    }
    host.innerHTML = out.join("");
  }

  var lastGood = null;
  function renderAll() {
    var st = readState(), errs = st.pre.slice();
    if (!errs.length) errs = LWE.validate(st.S);
    var box = $("errs");
    if (errs.length) {
      box.hidden = false; box.innerHTML = ""; errs.forEach(function (m) { box.appendChild(el("div", { text: m })); });
      $("results").classList.add("stale"); return;
    }
    box.hidden = true; $("results").classList.remove("stale");
    var T = LWE.trace(st.S); lastGood = st.S;
    renderCalc(st.S, T); renderMatrix(st.S, T); renderCircle(st.S, T); renderCancel(st.S, T); renderBar(st.S, T); renderNoise(st.S, T); renderRecovery(st.S, T);
    var s = $("summary"); s.className = "summary " + (T.bit === st.S.m ? "good" : "bad");
    s.innerHTML = "Message m = <b>" + st.S.m + "</b> &rarr; decrypted bit <b>" + T.bit + "</b>. Residual noise e&middot;r = " + T.noise + " (threshold " + T.thr + "). " + (T.bit === st.S.m ? "Correct." : "<b>Decryption failure.</b>");
  }
  function reset() { setState(LWE.DEFAULTS); ui.sel = { op: "sA", idx: 0 }; renderAll(); }
  function init() {
    ["in-A", "in-s", "in-e", "in-q", "in-r", "in-m"].forEach(function (id) { $(id).addEventListener("input", renderAll); });
    $("reset").addEventListener("click", reset);
    document.querySelectorAll("[data-preset]").forEach(function (b) { b.addEventListener("click", function () {
      var p = b.getAttribute("data-preset"); var S = JSON.parse(JSON.stringify(LWE.DEFAULTS));
      if (p === "fail") { S.e = [3, 4, 5]; S.r = [0, 1, 1]; }
      if (p === "noerr") { S.e = [0, 0, 0]; }
      if (p === "bigq") { S.q = 3329 - 1; }
      setState(S); renderAll(); }); });
    reset();
  }
  if (document.readyState === "loading") document.addEventListener("DOMContentLoaded", init); else init();
})(typeof window !== "undefined" ? window : globalThis);
