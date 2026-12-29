/**
 * Yard: five stacks of shipping containers on a quay, under a gantry crane on
 * rails. The pointer picks a bay; the crane sets down whatever it holds, rolls
 * to that bay, lowers its spreader onto the top container and lifts it clear.
 * Containers carry their own marks: ribs along the side, a door seam at the end.
 * The slider is how high the crane lifts, in world units.
 *
 * Read as containers and orchestration: one image picked off the stack and
 * moved, with no logo in sight.
 */
const {
  Cam, clamp, facing, fit, lerp, prism, proj, put, rings, seg,
  tset, tval, tdone, tween, disposer, mk, pointer, register, solid,
} = HL;

const NB = 5, PITCH = 21, CW = 16, CD = 40, CH = 13, REST_BAY = 2;
const STACK = [2, 3, 1, 3, 2];
const HC = 72, Y0 = -9, Y1 = CD + 9;
const bx = (i) => i * PITCH, bc = (i) => bx(i) + CW / 2, top = (i) => STACK[i] * CH;
const S = (u) => { const v = clamp(u, 0, 1); return v * v * (3 - 2 * v); };

function mount({ stage, svg, read }, value) {
  const bag = disposer();
  let lift = value;

  const C = Cam(45, 0.5, 1.5);
  const xe = bx(NB - 1) + CW;
  fit(C, [[-12, Y0 - 7, -6], [xe + 12, Y1 + 7, -6], [xe + 12, Y0 - 7, -6], [-12, Y1 + 7, -6], [bc(0) - 15, Y0 - 3, HC + 4], [bc(NB - 1) + 15, Y1 + 3, HC + 4]], 200, 168);
  const P = proj(C), front = facing(C);
  const g = mk("g", {}, svg);
  const block = (parent, x0, y0, x1, y1, z0, z1, r = 1.2, b = 0.6) => {
    const [ring, inner] = rings(x0, y0, x1, y1, r, b), el = solid(parent);
    put(el, prism(P, front, ring, inner, z0, z1));
    return el;
  };

  /** A container standing at bay i from z: body, ribs on its long face, a door seam on its end. */
  function container(parent, i, z, reuse) {
    const [ring, inner] = rings(bx(i), 0, bx(i) + CW, CD, 1.2, 0.6), el = reuse ? reuse.el : solid(parent);
    put(el, prism(P, front, ring, inner, z, z + CH));
    const x1 = bx(i) + CW;
    let d = "";
    for (let y = 5; y < CD - 2; y += 4.4) d += seg(P(x1, y, z + 2), P(x1, y, z + CH - 2));
    d += seg(P(bx(i) + CW / 2, CD, z + 1.5), P(bx(i) + CW / 2, CD, z + CH - 1.5));
    d += seg(P(bx(i) + 3.5, CD, z + 2.5), P(bx(i) + 3.5, CD, z + CH - 2.5)) + seg(P(x1 - 3.5, CD, z + 2.5), P(x1 - 3.5, CD, z + CH - 2.5));
    const marks = reuse ? reuse.marks : mk("path", { class: "nf lo" }, el.g);
    marks.setAttribute("d", d);
    return { el, marks };
  }

  // quay and the far rail
  block(g, -12, Y0 - 7, xe + 12, Y1 + 7, -6, 0, 3, 1.4);
  mk("path", { d: seg(P(-10, Y0, 0), P(xe + 10, Y0, 0)), class: "nf" }, g);

  // the crane's far side: drawn first, it is behind every stack
  const farSide = mk("g", {}, g);
  const stacks = [], tops = [];
  for (let i = 0; i < NB; i++) {
    const sg = mk("g", {}, g);
    for (let k = 0; k < STACK[i] - 1; k++) container(sg, i, k * CH);
    const slot = mk("g", {}, sg);                 // the top container lives here while it sits on the stack
    stacks.push({ g: sg, slot });
  }
  const high = mk("g", {}, g);                    // ...and here once it is lifted clear of every stack
  mk("path", { d: seg(P(-10, Y1, 0), P(xe + 10, Y1, 0)), class: "nf" }, g);
  const nearSide = mk("g", {}, g), deck = mk("g", {}, g);

  // each bay's top container gets its own group, so it can move between its slot and `high`
  for (let i = 0; i < NB; i++) {
    const grp = mk("g", {}, stacks[i].slot);
    tops.push({ grp, ...container(grp, i, top(i) - CH), z: NaN, l: tween(0) });
  }
  // the spreader and its cables hang from the deck
  const hook = mk("g", {}, stacks[REST_BAY].g), spreader = solid(hook), cables = mk("path", { class: "nf lo" }, hook);
  const legs = { far: [solid(farSide), solid(farSide), solid(farSide)], near: [solid(nearSide), solid(nearSide), solid(nearSide)] };
  const deckEl = solid(deck), trolley = solid(deck);

  let crane = tween(REST_BAY), act = -1, held = -1;
  const hover = () => HC - 11;

  function drawCrane(x) {
    const cx = lerp(bc(0), bc(NB - 1), x / (NB - 1));
    const side = (els, y0, y1) => {
      const [l0, li0] = rings(cx - 14, y0, cx - 11, y1, 1, 0.4), [l1, li1] = rings(cx + 11, y0, cx + 14, y1, 1, 0.4);
      const [sl, sli] = rings(cx - 17, y0 - 0.5, cx + 17, y1 + 0.5, 1.2, 0.5);
      put(els[0], prism(P, front, sl, sli, 0, 4));
      put(els[1], prism(P, front, l0, li0, 4, HC));
      put(els[2], prism(P, front, l1, li1, 4, HC));
    };
    side(legs.far, Y0 - 1.5, Y0 + 1.5);
    side(legs.near, Y1 - 1.5, Y1 + 1.5);
    const [dr, dn] = rings(cx - 15, Y0 - 3, cx + 15, Y1 + 3, 2, 0.9), [tr, tn] = rings(cx - 6, CD / 2 - 7, cx + 6, CD / 2 + 7, 1.5, 0.6);
    put(deckEl, prism(P, front, dr, dn, HC, HC + 3));
    put(trolley, prism(P, front, tr, tn, HC + 3, HC + 6));
    return cx;
  }

  function draw(now) {
    const x = tval(crane, now), cx = drawCrane(x);
    const bay = clamp(Math.round(x), 0, NB - 1);
    let hz = hover(), hoverBay = bay;
    tops.forEach((tp, i) => {
      const l = tval(tp.l, now), base = top(i) - CH, up = lift - base;
      const z = base + S((l - 0.4) / 0.6) * Math.max(0, up);
      if (z !== tp.z) {
        tp.z = z;
        container(tp.grp, i, z, tp);
        tp.el.sil.classList.toggle("hi", i === act);
      }
      const home = z > Math.max(...STACK) * CH + 0.5 ? high : stacks[i].slot;
      if (tp.grp.parentNode !== home) home.appendChild(tp.grp);
      if (l > 0 && i === bay) hz = l < 0.4 ? lerp(hover(), top(i), S(l / 0.4)) : z + CH;
    });
    const [sr, sn] = rings(cx - CW / 2, 0.5, cx + CW / 2, CD - 0.5, 1, 0.45);
    put(spreader, prism(P, front, sr, sn, hz, hz + 2));
    cables.setAttribute("d", seg(P(cx - 3, CD / 2 - 5, HC), P(cx - 3, CD / 2 - 5, hz + 2)) + seg(P(cx + 3, CD / 2 + 5, HC), P(cx + 3, CD / 2 + 5, hz + 2)));
    const home = hz > Math.max(...STACK) * CH + 0.5 ? high : stacks[hoverBay].g;
    if (hook.parentNode !== home) home.appendChild(hook);
  }

  const B = register(stage, (_dt, now) => {
    draw(now);
    return !tdone(crane, now) || tops.some((tp) => !tdone(tp.l, now));
  });
  bag.add(B.unregister);

  // Hit test on each stack's rest top, which never moves (rule 01): the nearest along the row.
  const centres = STACK.map((_, i) => P(bc(i), CD / 2, top(i)));
  const box = [[-12, Y0 - 7, -6], [xe + 12, Y1 + 7, -6], [xe + 12, Y0 - 7, -6], [-12, Y1 + 7, -6], [bc(0), Y0, HC + 8], [bc(NB - 1), Y1, HC + 8]].map((q) => P(...q));
  const bxs = box.map((q) => q[0]), bys = box.map((q) => q[1]);
  function hit([px, py]) {
    if (px < Math.min(...bxs) - 8 || px > Math.max(...bxs) + 8 || py < Math.min(...bys) - 8 || py > Math.max(...bys) + 8) return -1;
    let best = 0;
    centres.forEach((c, i) => { if (Math.abs(c[0] - px) < Math.abs(centres[best][0] - px)) best = i; });
    return best;
  }

  /** Puts down what is held, rolls to bay a (or home), and picks up its top container. */
  function setActive(a) {
    if (a === act) return;
    const now = performance.now(), from = tval(crane, now), to = a < 0 ? REST_BAY : a;
    const putDown = held >= 0 ? 700 : 0;
    if (held >= 0) tset(tops[held].l, 0, now, 0);
    crane = tween(from, 700 * Math.max(1, Math.abs(to - from)));
    tset(crane, to, now, putDown);
    if (a >= 0) tset(tops[a].l, 1, now, putDown + 700 * Math.max(1, Math.abs(to - from)));
    held = a;
    act = a;
    tops.forEach((tp, i) => { tp.z = NaN; });
    spreader.sil.classList.toggle("hi", a < 0);
    read.textContent = a < 0 ? "rest" : "bay " + (a + 1);
    B.wake();
  }

  spreader.sil.classList.add("hi");
  draw(performance.now());
  bag.add(pointer(stage, { move: (p) => setActive(hit(p)), leave: () => setActive(-1) }));
  bag.add(() => svg.replaceChildren());

  return {
    set: (v) => { lift = v; tops.forEach((tp) => { tp.z = NaN; }); B.wake(); },
    destroy: bag.dispose,
  };
}

hairline({
  name: "yard",
  means: "Container stacks under a gantry crane: pick a bay and the crane rolls over and lifts its top container clear.",
  rules: [1, 5, 6, 9],
  range: [40, 46, 52],
  tour: [[250, 200], [150, 150], null],
  mount,
});
