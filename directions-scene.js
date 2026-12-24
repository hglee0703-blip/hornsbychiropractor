// Stylised 3D model of the walk from the Hornsby fountain to the clinic door.
// Built from the walkthrough video, so sizes and distances are approximate.
// Units are metres: x runs east along Florence Street, z runs south, y is up.
// assets/vendor/three-0.188.min.js is an esbuild bundle of only the three.js exports used here.
import * as T from "/assets/vendor/three-0.188.min.js";

const EYE = 1.62;
const SHOPS = -8; // z of the shopfronts
const UP = 4.05; // floor height of the clinic hallway

// x, z, then the point being looked at. `stop` marks the numbered stops.
const ROUTE = [
  { at: [-12, 6.5], look: [0, 4.1, 0], stop: 0 },
  { at: [-9.5, -4], look: [12, 3.2, -15] },
  { at: [0, -9.5], look: [24, 3, -5] },
  { at: [14, -4], look: [38, 2.2, 0] },
  { at: [34, 0], look: [62, 2.6, -2], stop: 1 },
  { at: [52, -1], look: [76, 2.2, -5.5] },
  { at: [66, -4], look: [82, 2.3, -6.4] },
  { at: [73, -5.4], look: [95, 2.3, -6.6], stop: 2 },
  { at: [76.4, -4.2], look: [87, 2, -7.4] },
  { at: [80.2, -3.1], look: [82.35, 1.8, -8.2], stop: 3 },
  { at: [85, -4.6], look: [98, 2.1, -6.9] },
  { at: [93.4, -4.7], look: [98.2, 1.7, -8.4], stop: 4 },
  { at: [97.9, -5.6], look: [98, 2.35, -11.5], stop: 5 },
  { at: [97.7, -9.9], look: [97.9, 2.6, -14] },
  { at: [97.8, -12.2], look: [98.05, 2.45, -16], stop: 6 },
  { at: [98, -15.3], look: [100.3, 3.7, -16.2] },
  { at: [99.4, -15.9], look: [102, 4.5, -15.6] },
  { at: [101, -15.5], look: [101, 5.1, -12] },
  { at: [101, -12.4], look: [101.4, 5.5, -9] },
  { at: [101.4, -11], look: [105, 5.5, -11.4] },
  { at: [103, -10.4], look: [103.95, 5.45, -12], stop: 7 },
];
const WEST = { stop: 3, x: 81.5 }; // the square doorway people should walk past
const ARCHWAY = 4; // last stop out on the street

const clamp = T.MathUtils.clamp;
const ramp = (v, a, b, y0, y1) => y0 + (y1 - y0) * clamp((v - a) / (b - a), 0, 1);

function floorAt(x, z) {
  if (x > 100.25 && z < -8.5) return ramp(z, -15.1, -13, 2.85, UP);
  if (x > 98.75 && z < -14) return ramp(x, 98.75, 100.25, 2, 2.85);
  if (z < -12) return ramp(z, -13, -15.1, 0.8, 2);
  return ramp(z, -8.3, -9.8, 0, 0.8);
}

// Centre and height of the stair tread under a point, so arrows lie flat on the steps.
function treadAt(x, z) {
  const index = (value, size, last) => clamp(Math.floor(value / size), 0, last);
  if (x > 100.25 && z < -13 && z > -15.1) {
    const i = index(z + 15.1, 0.3, 6);
    return { x, z: -15.1 + 0.3 * (i + 0.5), y: 2.85 + (1.2 / 7) * (i + 1) };
  }
  if (x > 98.75 && x < 100.25 && z < -14) {
    const i = index(x - 98.75, 0.3, 4);
    return { x: 98.75 + 0.3 * (i + 0.5), z, y: 2 + 0.17 * (i + 1) };
  }
  if (x < 98.75 && z < -13 && z > -15.1) {
    const i = index(-13 - z, 0.3, 6);
    return { x, z: -13 - 0.3 * (i + 0.5), y: 0.8 + (1.2 / 7) * (i + 1) };
  }
  if (x < 99.4 && z < -8.2 && z > -9.48) {
    const i = index(-8.2 - z, 0.32, 3);
    return { x, z: -8.2 - 0.32 * (i + 0.5), y: 0.16 * (i + 1) };
  }
  return { x, z, y: floorAt(x, z) };
}

function random(seed) {
  let s = seed;
  return () => {
    s = (s * 16807) % 2147483647;
    return s / 2147483647;
  };
}

function canvasTexture(w, h, draw, repeat) {
  const canvas = document.createElement("canvas");
  canvas.width = w;
  canvas.height = h;
  draw(canvas.getContext("2d"), w, h);
  const texture = new T.CanvasTexture(canvas);
  texture.colorSpace = T.SRGBColorSpace;
  texture.anisotropy = 8;
  if (repeat) {
    texture.wrapS = texture.wrapT = T.RepeatWrapping;
    texture.repeat.set(...repeat);
  }
  return texture;
}

function buildWorld(scene, onImage) {
  const rand = random(11);
  const lambert = (color, extra) => new T.MeshLambertMaterial({ color, ...extra });
  const indoor = (color, extra) =>
    new T.MeshLambertMaterial({
      color: new T.Color(color).multiplyScalar(0.6), emissive: color, emissiveIntensity: 0.27, ...extra,
    });

  const M = {
    cream: lambert("#dac8a8"),
    white: lambert("#f1f1ec"),
    grey: lambert("#b9bec2"),
    steel: lambert("#8d979e"),
    dark: lambert("#2c3338"),
    bronze: lambert("#4b4a47"),
    navy: lambert("#26384f"),
    roof: lambert("#c9cdcf"),
    timber: lambert("#93613a", { emissive: "#93613a", emissiveIntensity: 0.25 }),
    glass: lambert("#5f91b5"),
    pane: lambert("#a9cbd8", { transparent: true, opacity: 0.4, side: T.DoubleSide }),
    shop: lambert("#4a5a63"),
    stone: lambert("#dcc9a0"),
    yellow: lambert("#efa12b"),
    trunk: lambert("#8a7762"),
    wall: indoor("#d9dadb"),
    wallWarm: indoor("#dcd7c6"),
    ceiling: indoor("#c9cccf", { emissiveIntensity: 0.5 }),
    stair: indoor("#34373b"),
    nosing: indoor("#c9cdd1"),
    door: indoor("#252a3a"),
    beige: indoor("#dccdb6"),
    frame: indoor("#a3a9b0"),
    rail: indoor("#e2dcc8"),
    handrail: indoor("#20201f"),
    light: new T.MeshBasicMaterial({ color: "#ffffff" }),
  };

  const add = (geometry, material, x = 0, y = 0, z = 0, shadow = true) => {
    const mesh = new T.Mesh(geometry, material);
    mesh.position.set(x, y, z);
    mesh.castShadow = shadow;
    mesh.receiveShadow = shadow;
    scene.add(mesh);
    return mesh;
  };
  // Axis-aligned box from its two corners.
  const box = (x0, x1, y0, y1, z0, z1, material, shadow = true) =>
    add(
      new T.BoxGeometry(Math.abs(x1 - x0), Math.abs(y1 - y0), Math.abs(z1 - z0)),
      material, (x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2, shadow
    );
  const room = (...args) => box(...args, false);
  const plane = (w, h, material, x, y, z, turn = 0) => {
    const mesh = add(new T.PlaneGeometry(w, h), material, x, y, z, false);
    mesh.rotation.y = turn;
    return mesh;
  };
  const tube = (points, radius, material, segments = 40) =>
    add(
      new T.TubeGeometry(
        new T.CatmullRomCurve3(points.map((p) => new T.Vector3(...p))), segments, radius, 8
      ),
      material
    );
  // Horizontal slab between two heights from a plan-view shape.
  const slab = (shape, y0, y1, material) => {
    const geometry = new T.ExtrudeGeometry(shape, {
      depth: y1 - y0, bevelEnabled: false, curveSegments: 40,
    });
    geometry.rotateX(Math.PI / 2);
    return add(geometry, material, 0, y1, 0);
  };
  const ring = (inner, outer, from, to) => {
    const shape = new T.Shape();
    const rad = Math.PI / 180;
    shape.absarc(0, 0, outer, from * rad, to * rad, false);
    shape.absarc(0, 0, inner, to * rad, from * rad, true);
    return shape;
  };
  const label = (text, { bg, fg, w, h, font = "700 64px Arial", sub }) =>
    new T.MeshBasicMaterial({
      map: canvasTexture(w, h, (c) => {
        c.fillStyle = bg;
        c.fillRect(0, 0, w, h);
        c.fillStyle = fg;
        c.textAlign = "center";
        c.textBaseline = "middle";
        c.font = font;
        c.fillText(text, w / 2, sub ? h * 0.36 : h / 2, w * 0.9);
        if (sub) c.fillText(sub, w / 2, h * 0.7, w * 0.9);
      }),
    });

  // ---- Sky and ground -------------------------------------------------------
  const sky = add(
    new T.SphereGeometry(420, 32, 16),
    new T.MeshBasicMaterial({
      side: 1,
      fog: false,
      map: canvasTexture(1024, 512, (c, w, h) => {
        const g = c.createLinearGradient(0, 0, 0, h * 0.52);
        g.addColorStop(0, "#3f8fd6");
        g.addColorStop(1, "#d3eafa");
        c.fillStyle = g;
        c.fillRect(0, 0, w, h);
        for (let i = 0; i < 16; i += 1) {
          const x = rand() * w;
          const y = h * (0.2 + rand() * 0.2);
          for (let k = 0; k < 9; k += 1) {
            const cx = x + (rand() - 0.5) * 90;
            const cy = y + (rand() - 0.5) * 14;
            const r = 8 + rand() * 18;
            const p = c.createRadialGradient(cx, cy, 0, cx, cy, r);
            p.addColorStop(0, "rgba(255,255,255,.55)");
            p.addColorStop(1, "rgba(255,255,255,0)");
            c.fillStyle = p;
            c.fillRect(cx - r, cy - r, r * 2, r * 2);
          }
        }
      }),
    }),
    0, 0, 0, false
  );
  sky.position.x = 50;

  const flat = (w, d, material, x, y, z) => {
    const mesh = add(new T.PlaneGeometry(w, d), material, x, y, z, false);
    mesh.rotation.x = -Math.PI / 2;
    mesh.receiveShadow = true;
    return mesh;
  };
  flat(900, 900, lambert("#c4ccba"), 50, -0.06, 0);
  const pavers = (repeat, base) =>
    lambert("#ffffff", {
      map: canvasTexture(256, 256, (c) => {
        c.fillStyle = "#8d827a";
        c.fillRect(0, 0, 256, 256);
        for (let row = 0; row < 8; row += 1) {
          for (let col = -1; col < 4; col += 1) {
            c.fillStyle = base[Math.floor(rand() * base.length)];
            c.fillRect(col * 64 + (row % 2) * 32 + 1.5, row * 32 + 1.5, 61, 29);
          }
        }
      }, repeat),
    });
  flat(170, 60, pavers([85, 30], ["#c3b2a4", "#b9a99c", "#cbbcae", "#bfafa3"]), 45, 0, 0);
  flat(62, 6, pavers([40, 4], ["#8b8582", "#807a78", "#94908d", "#878180"]), 99, 0.012, -5);
  flat(34, 15, lambert("#ffffff", {
    map: canvasTexture(256, 256, (c) => {
      c.fillStyle = "#6fa545";
      c.fillRect(0, 0, 256, 256);
      for (let i = 0; i < 2600; i += 1) {
        c.fillStyle = rand() > 0.5 ? "rgba(96,150,56,.5)" : "rgba(133,183,84,.5)";
        c.fillRect(rand() * 256, rand() * 256, 2, 3);
      }
    }, [12, 5]),
  }), 51, 0.02, 0.5);
  // Road with parking bays beside the shops
  flat(66, 11, lambert("#74797d"), 106, 0.015, 7);
  for (let x = 78; x < 136; x += 6) flat(0.14, 4, M.white, x, 0.025, 3.6);

  // ---- Fountain (the water clock) -------------------------------------------
  const basin = new T.Shape();
  basin.absarc(0, 0, 6.4, 0, Math.PI * 2, false);
  const inside = new T.Path();
  inside.absarc(0, 0, 5.6, 0, Math.PI * 2, true);
  basin.holes.push(inside);
  slab(basin, 0, 0.75, M.stone);
  const water = add(new T.CircleGeometry(5.7, 48), lambert("#2f5a70"), 0, 0.5, 0, false);
  water.rotation.x = -Math.PI / 2;
  water.receiveShadow = true;
  add(new T.CylinderGeometry(3.1, 3.3, 0.9, 32), M.dark, 0, 0.45, 0);
  const plinth = scene.children.length;
  tube([[0.8, 0.9, 1.2], [-1, 3.2, 1], [-1.1, 5.6, 0.4], [0.5, 7.4, 0], [1, 9, 0], [0.2, 10.2, 0]], 0.2, M.bronze);
  tube([[-2.4, 0.9, 1.6], [-2.5, 3.4, 1.3], [-1.6, 5.4, 0.8], [0.3, 6.6, 0.2]], 0.16, M.bronze);
  tube([[0.6, 0.9, -0.6], [0, 3.6, -0.4], [0.4, 6, -0.2], [0.6, 7.6, 0]], 0.2, M.bronze);
  const arch = [[-0.6, 4.6, 0.8], [0.9, 6.2, 0.2], [2.4, 6.5, -0.7], [3.5, 5.7, -1.5], [3.9, 4.4, -1.9]];
  tube(arch, 0.15, M.bronze);
  const archCurve = new T.CatmullRomCurve3(arch.map((p) => new T.Vector3(...p)));
  for (let i = 0; i < 13; i += 1) {
    const p = archCurve.getPoint(0.24 + i * 0.056);
    const length = 3.1 - i * 0.14;
    add(new T.CylinderGeometry(0.07, 0.07, length, 8), M.steel, p.x, p.y - 0.25 - length / 2, p.z);
  }
  const wheel = add(new T.TorusGeometry(1.35, 0.13, 8, 36), M.bronze, -2.3, 2.7, 0.2);
  wheel.rotation.y = 0.54;
  for (let i = 0; i < 6; i += 1) {
    const spoke = add(new T.CylinderGeometry(0.05, 0.05, 2.7, 6), M.bronze, -2.3, 2.7, 0.2);
    spoke.rotation.set(0, 0.54, (i * Math.PI) / 6);
  }
  for (const y of [1.7, 2.3]) {
    tube([[-2.4, y, 2.2], [1, y, 1.9], [3.2, y, 0.4], [3.6, y - 0.35, -0.8], [2.6, y - 0.4, -1]], 0.09, M.steel);
  }
  for (const side of [-1, 1]) {
    const wing = add(new T.ConeGeometry(0.28, 2, 6), M.bronze, 0.5 + side * 0.75, 9.1, side * -0.65);
    wing.rotation.set(0, 0.7, side * -1.45);
    const panel = add(new T.BoxGeometry(1.9, 0.09, 0.7), M.white, 0.6 + side * 1.35, 7.5, side * -1.1);
    panel.rotation.set(0, 0.7, side * -0.22);
  }

  // Turn the sculpture so its chimes face people arriving from the west.
  const sculpture = new T.Group();
  for (const part of scene.children.slice(plinth)) sculpture.add(part);
  sculpture.rotation.y = -1.62;
  scene.add(sculpture);
  sculpture.updateMatrixWorld(true);
  for (const part of [...sculpture.children]) {
    part.applyMatrix4(sculpture.matrix);
    scene.add(part);
  }
  scene.remove(sculpture);

  // ---- Westfield: a curved building that bridges the mall --------------------
  slab(ring(21, 33, -118, 40), 4.7, 5, M.timber);
  slab(ring(21.2, 33, -118, 40), 5, 6.2, M.white);
  slab(ring(21.3, 32.9, -118, 40), 6.2, 9.2, M.glass);
  slab(ring(21, 33, -118, 40), 9.2, 9.7, M.roof);
  for (let a = -116; a <= 38; a += 7) {
    const r = (a * Math.PI) / 180;
    box(-0.06, 0.06, 6.2, 9.2, -0.06, 0.06, M.white).position.set(
      Math.cos(r) * 21.25, 7.7, Math.sin(r) * 21.25
    );
  }
  slab(ring(27, 32.6, -118, -24), 0, 4.7, M.shop);
  slab(ring(27, 32.6, 24, 40), 0, 4.7, M.shop);
  for (const a of [-108, -90, -72, -54, -38, -21, 21, 37]) {
    const r = (a * Math.PI) / 180;
    add(new T.CylinderGeometry(0.32, 0.32, 4.7, 14), M.navy, Math.cos(r) * 22.6, 2.35, Math.sin(r) * 22.6);
    add(new T.CylinderGeometry(0.36, 0.36, 1.1, 14), M.grey, Math.cos(r) * 22.6, 0.55, Math.sin(r) * 22.6);
  }
  const onRing = (material, w, h, angle, radius, y) => {
    const r = (angle * Math.PI) / 180;
    return plane(w, h, material, Math.cos(r) * radius, y, Math.sin(r) * radius, -r - Math.PI / 2);
  };
  onRing(label("Westfield", { bg: "#ffffff", fg: "#c8202f", w: 512, h: 150, font: "700 104px Arial" }), 6.6, 1.9, -58, 20.9, 7.7);
  onRing(label("Westfield", { bg: "#5b3a22", fg: "#ffb15c", w: 512, h: 150, font: "700 104px Arial" }), 3.4, 1, -46, 26.6, 3.8);
  box(6, 69, 0, 10.5, -62, -30, M.roof);
  box(33, 69, 0, 7.5, -31, -15, M.white);
  for (let x = 35; x < 68; x += 4.6) box(x, x + 3.6, 0.5, 3.2, -15.1, -14.9, M.shop);
  // Low buildings on the south side
  box(-14, 18, 0, 5.5, 26, 40, M.cream);
  box(-14.2, 18.2, 3.4, 4, 25.8, 40, M.yellow);
  box(36, 68, 0, 5, 20, 34, M.roof);
  box(76, 134, 0, 5, 21, 34, M.cream);

  // ---- Trees, benches ---------------------------------------------------------
  const trees = [];
  for (const [x, z] of [[37, -6], [43.5, -7.4], [50, -6.6], [57, -7.6], [63.5, -6.8], [70, 1.2],
    [38, 9.6], [46, 10.4], [54, 9.8], [62, 10.6], [73, -1.1], [82, 13.6], [90, 14], [98, 13.4],
    [106, 14], [114, 13.6], [122, 14], [112, -1.6], [119, -1.4], [126, -1.8], [-22, -8], [-24, 6], [-18, 18]]) {
    trees.push([x, z, 0.85 + rand() * 0.35]);
  }
  for (let i = 0; i < 26; i += 1) trees.push([138 + rand() * 24, -26 + rand() * 56, 1.1 + rand() * 0.6]);
  const BLOBS = 9;
  const trunks = new T.InstancedMesh(new T.CylinderGeometry(0.13, 0.2, 3.8, 7), M.trunk, trees.length);
  const leaves = new T.InstancedMesh(
    new T.IcosahedronGeometry(1.35, 1), lambert("#ffffff", { flatShading: true }), trees.length * BLOBS
  );
  const place = new T.Object3D();
  const green = new T.Color();
  trees.forEach(([x, z, s], i) => {
    place.rotation.set(0, 0, 0);
    place.scale.setScalar(s);
    place.position.set(x, 1.9 * s, z);
    place.updateMatrix();
    trunks.setMatrixAt(i, place.matrix);
    for (let k = 0; k < BLOBS; k += 1) {
      const angle = (k / BLOBS) * Math.PI * 4 + rand();
      const spread = (k < 6 ? 1.6 : 0.6) * s;
      place.position.set(
        x + Math.cos(angle) * spread, (4 + (k < 6 ? rand() * 1.5 : 1.7 + rand())) * s, z + Math.sin(angle) * spread
      );
      place.rotation.set(rand() * 3, rand() * 3, 0);
      place.scale.setScalar(s * (0.75 + rand() * 0.45));
      place.updateMatrix();
      leaves.setMatrixAt(i * BLOBS + k, place.matrix);
      leaves.setColorAt(i * BLOBS + k, green.setHSL(0.24 + rand() * 0.05, 0.42 + rand() * 0.12, 0.36 + rand() * 0.14));
    }
  });
  for (const mesh of [trunks, leaves]) {
    mesh.castShadow = mesh.receiveShadow = true;
    mesh.frustumCulled = false;
    scene.add(mesh);
  }
  for (const [x, z] of [[40, -4.9], [47, -5.1], [60, -5], [42, 7.2], [58, 7.2]]) {
    box(x - 0.9, x + 0.9, 0.4, 0.48, z - 0.25, z + 0.25, M.white);
    const back = z < 0 ? z - 0.28 : z + 0.28;
    box(x - 0.9, x + 0.9, 0.5, 0.95, back - 0.03, back + 0.03, M.white);
    for (const dx of [-0.7, 0.7]) box(x + dx - 0.04, x + dx + 0.04, 0, 0.42, z - 0.2, z + 0.2, M.dark);
  }

  // ---- Shops ------------------------------------------------------------------
  const facade = (x0, x1) => {
    box(x0, x1, 3.1, 8.4, SHOPS - 0.3, SHOPS, M.cream);
    box(x0, x1, 0, 0.35, SHOPS - 0.3, SHOPS, M.cream);
    for (let x = x0; x < x1 - 0.1; x += (x1 - x0) / Math.round((x1 - x0) / 5)) {
      box(x, x + 0.45, 0, 3.1, SHOPS - 0.3, SHOPS, M.cream);
    }
    box(x1 - 0.45, x1, 0, 3.1, SHOPS - 0.3, SHOPS, M.cream);
    box(x0, x1, 0.35, 3.1, SHOPS - 0.5, SHOPS - 0.3, M.glass);
    for (let x = x0 + 1.25; x < x1; x += 1.25) box(x - 0.03, x + 0.03, 0.35, 3.1, SHOPS - 0.32, SHOPS - 0.16, M.white);
    box(x0, x1, 2.3, 2.36, SHOPS - 0.32, SHOPS - 0.16, M.white);
    for (let x = x0 + 1.4; x < x1 - 1; x += 3) box(x, x + 1.5, 5.4, 7, SHOPS - 0.05, SHOPS + 0.03, M.glass);
  };
  facade(70, 80.3);
  facade(83, 95);
  facade(101, 134);
  box(70, 134, 8.4, 8.7, -30, SHOPS + 0.15, M.roof);
  box(69.8, 70.1, 0, 8.4, -30, SHOPS, M.cream);
  box(133.8, 134, 0, 8.4, -30, SHOPS, M.cream);
  box(70, 134, 0, 8.4, -30, -29.7, M.cream);
  for (const x of [72, 82.72, 94.6, 101.4, 111]) {
    add(new T.CylinderGeometry(0.09, 0.09, 4, 8), M.steel, x, 2, SHOPS + 0.14);
    box(x - 0.17, x + 0.17, 0, 1.15, SHOPS, SHOPS + 0.34, M.yellow);
  }
  // Glass awning on tapered steel arms
  for (const [x0, x1] of [[71, 95], [101.5, 133]]) {
    const awning = add(new T.PlaneGeometry(x1 - x0, 3.3), M.pane, (x0 + x1) / 2, 4.55, SHOPS + 1.7, false);
    awning.rotation.x = -Math.PI / 2 - 0.16;
    box(x0, x1, 4.1, 4.4, SHOPS, SHOPS + 0.22, M.steel);
    for (let x = x0; x <= x1; x += 1.6) {
      const arm = box(-0.04, 0.04, -0.11, 0.11, -1.6, 1.6, M.grey);
      arm.position.set(x, 4.42, SHOPS + 1.65);
      arm.rotation.x = -0.16;
    }
  }
  // Hanging signs, as passed on the walk
  const signs = [
    [75.2, "HORNSBY INDIAN BAZAAR", "#f4f2ea", "#1d1d1d", "700 52px Georgia"],
    [78.6, "HORNSBY INDIAN BAZAAR", "#f4f2ea", "#1d1d1d", "700 52px Georgia"],
    [83.2, "HORNSBY OPTICAL", "#3f7f93", "#ffffff", "700 62px Arial"],
    [88, "the momos", "#f4f2ea", "#1d1d1d", "700 86px Georgia"],
    [91.4, "the momos", "#16191c", "#ffffff", "700 86px Georgia"],
    [106, "", "#f4f2ea", "#1d1d1d", "700 60px Arial"],
    [111, "", "#efb62b", "#1d1d1d", "700 60px Arial"],
  ];
  for (const [x, text, bg, fg, font] of signs) {
    const material = label(text, { bg, fg, w: 768, h: 160, font });
    box(x - 0.05, x + 0.05, 2.78, 3.24, SHOPS + 0.35, SHOPS + 2.55, M.dark);
    plane(2.14, 0.42, material, x - 0.06, 3.01, SHOPS + 1.45, -Math.PI / 2);
    plane(2.14, 0.42, material, x + 0.06, 3.01, SHOPS + 1.45, Math.PI / 2);
    box(x - 0.04, x + 0.04, 3.3, 3.38, SHOPS, SHOPS + 2.6, M.dark);
  }
  // Outdoor dining on the street side
  for (let x = 84; x <= 100; x += 2) box(x - 0.05, x + 0.05, 0, 1.05, -2.95, -2.85, M.dark);
  for (const y of [0.5, 1]) box(84, 100, y, y + 0.06, -2.93, -2.87, M.dark);
  for (const x of [87, 92.5, 98]) {
    const tent = add(new T.ConeGeometry(3.1, 1.3, 4), M.white, x, 3.35, -0.5);
    tent.rotation.y = Math.PI / 4;
    for (const [dx, dz] of [[-2, -2], [2, -2], [-2, 2], [2, 2]]) {
      box(x + dx - 0.05, x + dx + 0.05, 0, 2.75, -0.5 + dz - 0.05, -0.5 + dz + 0.05, M.grey);
    }
    add(new T.CylinderGeometry(0.5, 0.5, 0.06, 16), M.timber, x, 0.75, -0.5);
    add(new T.CylinderGeometry(0.05, 0.05, 0.75, 8), M.dark, x, 0.37, -0.5);
  }
  // Parked cars
  [[76, "#f2f3f3", 1.9], [81, "#31465e", 1.45], [105, "#b7bcc0", 1.45], [111, "#8f2d2d", 1.45], [117, "#f2f3f3", 1.9]].forEach(
    ([x, color, height]) => {
      const paint = lambert(color);
      box(x - 0.9, x + 0.9, 0.35, 1, 1.3, 5.7, paint);
      box(x - 0.8, x + 0.8, 1, height, height > 1.6 ? 1.7 : 2.2, 5.2, paint);
      box(x - 0.82, x + 0.82, 1.05, height - 0.15, height > 1.6 ? 1.68 : 2.18, 5.22, M.shop);
      for (const [dx, dz] of [[-0.85, 2.1], [0.85, 2.1], [-0.85, 4.9], [0.85, 4.9]]) {
        const tyre = add(new T.CylinderGeometry(0.34, 0.34, 0.22, 14), M.dark, x + dx, 0.34, dz);
        tyre.rotation.z = Math.PI / 2;
      }
    }
  );

  // ---- West Entrance: a plain square doorway, passed before the archway -------------
  box(80.3, 80.6, 0, 8.4, SHOPS - 0.3, SHOPS, M.cream);
  box(82.4, 83, 0, 8.4, SHOPS - 0.3, SHOPS, M.cream);
  box(80.6, 82.4, 2.95, 8.4, SHOPS - 0.3, SHOPS, M.cream);
  for (let i = 0; i < 3; i += 1) {
    const z = -8.15 - i * 0.32;
    room(80.6, 82.4, 0, 0.16 * (i + 1), -11, z, M.wallWarm);
    room(80.6, 82.4, 0.16 * (i + 1) - 0.035, 0.16 * (i + 1) + 0.004, z - 0.05, z + 0.012, M.frame);
  }
  room(80.45, 80.6, 0, 3.1, -11, -8.3, M.wallWarm);
  room(82.4, 82.55, 0, 1.45, -11, -8.3, indoor("#93857a"));
  room(82.4, 82.55, 1.45, 1.9, -11, -8.3, indoor("#a9c4d8"));
  room(82.4, 82.55, 1.9, 3.1, -11, -8.3, indoor("#4f7fb0"));
  room(80.45, 82.55, 2.95, 3.1, -11, -8.3, M.ceiling);
  room(80.45, 82.55, 0, 3.1, -11.1, -10.9, indoor("#9a6a45"));
  for (const x of [80.72, 81.54]) {
    room(x, x + 0.74, 0.48, 2.42, -10.92, -10.86, M.frame);
    room(x + 0.07, x + 0.67, 0.6, 2.34, -10.88, -10.84, M.dark);
  }
  plane(1.5, 0.36, label("West Entrance", {
    bg: "#d5d8d6", fg: "#20242a", w: 640, h: 154, font: "700 82px Georgia",
  }), WEST.x, 2.68, -10.82);

  // Round guide badges that always face the viewer: not this door, come in here
  const badge = (color, x, y, z, strokes) => {
    const mesh = new T.Mesh(
      new T.PlaneGeometry(0.9, 0.9),
      new T.MeshBasicMaterial({
        transparent: true,
        depthWrite: false,
        map: canvasTexture(256, 256, (c) => {
          c.beginPath();
          c.arc(128, 128, 118, 0, Math.PI * 2);
          c.fillStyle = color;
          c.fill();
          c.lineWidth = 12;
          c.strokeStyle = "#ffffff";
          c.stroke();
          c.lineWidth = 30;
          c.lineCap = c.lineJoin = "round";
          for (const points of strokes) {
            c.beginPath();
            points.forEach(([px, py], i) => (i ? c.lineTo(px, py) : c.moveTo(px, py)));
            c.stroke();
          }
        }),
      })
    );
    mesh.position.set(x, y, z);
    scene.add(mesh);
    return mesh;
  };
  const badges = [
    badge("#c0271d", WEST.x, 1.45, SHOPS + 0.25, [[[84, 84], [172, 172]], [[172, 84], [84, 172]]]),
    badge("#2f8f3a", 98, 2.7, SHOPS + 0.3, [[[74, 132], [112, 170], [184, 90]]]),
  ];

  // ---- Archway and entrance -----------------------------------------------------
  const wall = new T.Shape();
  wall.moveTo(95, 0);
  wall.lineTo(101, 0);
  wall.lineTo(101, 8.4);
  wall.lineTo(95, 8.4);
  const hole = new T.Path();
  hole.moveTo(96.8, 0);
  hole.lineTo(96.8, 2.5);
  hole.absarc(98, 2.5, 1.2, Math.PI, 0, true);
  hole.lineTo(99.2, 0);
  wall.holes.push(hole);
  add(new T.ExtrudeGeometry(wall, { depth: 0.3, bevelEnabled: false, curveSegments: 24 }), M.cream, 0, 0, SHOPS - 0.3);
  const trim = new T.Shape();
  trim.moveTo(96.45, 0);
  trim.lineTo(96.45, 2.5);
  trim.absarc(98, 2.5, 1.55, Math.PI, 0, true);
  trim.lineTo(99.55, 0);
  trim.lineTo(99.2, 0);
  trim.lineTo(99.2, 2.5);
  trim.absarc(98, 2.5, 1.2, 0, Math.PI, false);
  trim.lineTo(96.8, 0);
  add(new T.ExtrudeGeometry(trim, { depth: 0.12, bevelEnabled: false, curveSegments: 24 }), M.stone, 0, 0, SHOPS);

  for (let i = 0; i < 5; i += 1) {
    const z = -8.2 - i * 0.32;
    room(96.7, 99.3, 0, 0.16 * (i + 1), -11.6, z, M.wallWarm);
    room(96.7, 99.3, 0.16 * (i + 1) - 0.035, 0.16 * (i + 1) + 0.004, z - 0.05, z + 0.012, M.frame);
  }
  room(96.6, 96.75, 0, 4, -11.6, -8.3, M.wall);
  room(99.25, 99.4, 0, 4, -11.6, -8.3, M.wall);
  room(96.6, 99.4, 3.85, 4, -11.6, -8.3, M.ceiling);
  room(97.4, 98.6, 3.8, 3.84, -10.6, -10.3, M.light);
  // Glass doors under the East Entrance sign
  room(96.7, 99.3, 3.05, 3.9, -11.62, -11.5, M.dark);
  const nameplate = label("43a Florence Street", {
    bg: "#d5d8d6", fg: "#20242a", w: 640, h: 180, font: "700 62px Georgia", sub: "East Entrance",
  });
  plane(1.5, 0.42, nameplate, 98, 3.22, -11.44);
  const frosted = new T.MeshLambertMaterial({
    color: "#9fb0b6", emissive: "#6e7f86", emissiveIntensity: 0.5, transparent: true, opacity: 0.86, side: T.DoubleSide,
  });
  const leaf = (x, width) => {
    const group = new T.Group();
    const part = (w, h, d, material, px, py) => {
      const mesh = new T.Mesh(new T.BoxGeometry(w, h, d), material);
      mesh.position.set(px, py, 0);
      group.add(mesh);
      return mesh;
    };
    part(width, 2.2, 0.02, frosted, width / 2, 1.1);
    for (const px of [0.035, width - 0.035]) part(0.07, 2.22, 0.06, M.frame, px, 1.11);
    for (const py of [0.05, 2.18]) part(width, 0.09, 0.06, M.frame, width / 2, py);
    group.position.set(x, 0.8, -11.55);
    scene.add(group);
    return group;
  };
  const entranceDoor = leaf(96.75, 1.25);
  leaf(98, 1.27);
  const pull = new T.Mesh(new T.BoxGeometry(0.05, 0.6, 0.06), M.nosing);
  pull.position.set(1.14, 1.1, 0.08);
  entranceDoor.add(pull);
  const pullSign = new T.Mesh(
    new T.PlaneGeometry(0.26, 0.1), label("PULL", { bg: "#ffffff", fg: "#111111", w: 200, h: 76, font: "700 58px Arial" })
  );
  pullSign.position.set(0.93, 1.25, 0.03);
  entranceDoor.add(pullSign);

  // ---- Stairs ---------------------------------------------------------------------
  room(97.05, 102, 0.6, 0.8, -16.9, -11.6, M.stair);
  room(96.6, 97, 0.6, 4, -11.75, -11.6, M.wall);
  room(96.95, 97.15, 0.8, 7.2, -16.9, -11.6, M.wall);
  room(96.95, 102, 0.8, 7.2, -17, -16.7, M.wall);
  room(101.8, 102, 0.8, 7.2, -16.9, -13, M.wall);
  room(99.3, 99.45, 0.8, 7.2, -13.1, -11.6, M.wall);
  room(96.95, 102, 7.1, 7.2, -17, -11.6, M.ceiling);
  room(96.95, 99.4, 3.9, 7.2, -11.75, -11.6, M.wall);
  room(97.8, 98.2, 7.04, 7.09, -16, -14, M.light);
  room(100.8, 101.2, 7.04, 7.09, -16, -14, M.light);
  const step = (x0, x1, y0, y1, z0, z1, nose) => {
    room(x0, x1, y0, y1, z0, z1, M.stair);
    room(...nose, M.nosing);
  };
  for (let i = 0; i < 7; i += 1) {
    const y = 0.8 + (1.2 / 7) * (i + 1);
    const z = -13 - i * 0.3;
    step(97.15, 98.75, 0.8, y, -16.7, z, [97.15, 98.75, y - 0.025, y + 0.004, z - 0.03, z + 0.008]);
    const y3 = 2.85 + (1.2 / 7) * (i + 1);
    const z3 = -15.1 + i * 0.3;
    step(100.25, 101.8, 2.4, y3, z3, -13, [100.25, 101.8, y3 - 0.025, y3 + 0.004, z3 - 0.008, z3 + 0.03]);
  }
  for (let i = 0; i < 5; i += 1) {
    const y = 2 + 0.17 * (i + 1);
    const x = 98.75 + i * 0.3;
    step(x, 101.8, 1.6, y, -16.7, -15.1, [x - 0.008, x + 0.03, y - 0.025, y + 0.004, -16.7, -15.1]);
  }
  // Side door on the first landing
  room(97.35, 98.35, 2, 4.1, -16.72, -16.64, M.beige);
  add(new T.SphereGeometry(0.05, 10, 8), M.frame, 98.22, 3, -16.6, false);
  // Handrail wraps round the open well, always on the right going up
  const rail = [[98.72, 1.7, -12.9], [98.72, 2.92, -14.95], [98.9, 3, -15.12], [100.15, 3.75, -15.12], [100.28, 3.85, -14.95], [100.28, 4.95, -13.1]];
  tube(rail, 0.035, M.handrail, 80).castShadow = false;
  const railCurve = new T.CatmullRomCurve3(rail.map((p) => new T.Vector3(...p)));
  for (let i = 0; i <= 26; i += 1) {
    const p = railCurve.getPointAt(i / 26);
    room(p.x - 0.014, p.x + 0.014, p.y - 0.98, p.y, p.z - 0.014, p.z + 0.014, M.rail);
  }
  // Doorway from the stairs into the hallway
  room(99.4, 100.45, 0.8, 7.2, -13.05, -12.9, M.wall);
  room(101.6, 102, 0.8, 7.2, -13.05, -12.9, M.wall);
  room(100.45, 101.6, 6.25, 7.2, -13.05, -12.9, M.wall);
  for (const x of [100.45, 101.55]) room(x, x + 0.06, UP, 6.25, -13.1, -12.85, M.beige);
  room(100.45, 101.6, 6.2, 6.27, -13.1, -12.85, M.beige);

  // ---- Upstairs hallway and clinic door ----------------------------------------------
  const tiles = indoor("#ffffff", {
    map: canvasTexture(128, 128, (c) => {
      c.fillStyle = "#bdbcb9";
      c.fillRect(0, 0, 128, 128);
      c.fillStyle = "#d8d6d1";
      c.fillRect(1.5, 1.5, 125, 61);
      c.fillRect(-62, 65.5, 125, 61);
      c.fillRect(66, 65.5, 125, 61);
    }, [15, 6]),
  });
  flat(18.8, 4.2, tiles, 108.9, UP, -10.95).receiveShadow = false;
  room(99.5, 118.3, UP - 0.2, UP - 0.02, -13, -8.85, M.ceiling);
  room(99.4, 118.3, 6.75, 6.85, -13, -8.8, M.ceiling);
  room(99.4, 99.55, UP, 6.8, -13, -8.8, M.wallWarm);
  room(99.4, 102.7, UP, 6.8, -8.95, -8.8, M.wall);
  room(102.55, 102.7, UP, 6.8, -10, -8.8, M.wall);
  room(102.7, 118.3, UP, 6.8, -10, -9.85, M.wallWarm);
  room(118.2, 118.3, UP, 6.8, -12, -9.9, M.wallWarm);
  room(102, 103.28, UP, 6.8, -13, -12, M.wall);
  for (const x of [100.1, 101.35]) {
    room(x, x + 0.9, UP, 6.15, -9, -8.94, M.door);
    room(x + 0.36, x + 0.54, 5.75, 5.93, -9.02, -8.99, M.nosing);
    room(x, x + 0.9, UP, UP + 0.22, -9.02, -8.99, M.frame);
  }
  for (const x of [101, 104.3, 108.5, 113]) room(x - 0.6, x + 0.6, 6.72, 6.76, -11.2, -10.9, M.light);
  const exit = label("← EXIT", { bg: "#1f7a45", fg: "#ffffff", w: 300, h: 110, font: "700 62px Arial" });
  plane(0.5, 0.18, exit, 102.4, 6.45, -11.98).rotation.y = Math.PI;

  // Frosted glazing, with the clinic logo on the first door
  const glazing = (withLogo, logo) =>
    canvasTexture(300, 540, (c, w, h) => {
      const g = c.createLinearGradient(0, 0, 0, h);
      if (withLogo) {
        g.addColorStop(0, "#aab6bb");
        g.addColorStop(1, "#c3ced1");
      } else {
        g.addColorStop(0, "#b9c08c");
        g.addColorStop(1, "#d3d8b1");
      }
      c.fillStyle = g;
      c.fillRect(0, 0, w, h);
      c.fillStyle = withLogo ? "rgba(255,255,255,.28)" : "rgba(120,130,70,.16)";
      if (withLogo) for (let y = 0; y < h; y += 7) c.fillRect(0, y, w, 2);
      else for (let x = 0; x < w; x += 22) c.fillRect(x, 0, 8, h);
      c.fillStyle = "rgba(236,241,241,.82)";
      c.fillRect(0, h * 0.27, w, h * 0.36);
      if (logo) {
        const width = w * 0.84;
        c.globalCompositeOperation = "multiply";
        c.drawImage(logo, (w - width) / 2, h * 0.36, width, (width * logo.height) / logo.width);
      }
    });
  const door = new T.MeshBasicMaterial({ map: glazing(true) });
  const pane = new T.MeshBasicMaterial({ map: glazing(false) });
  const panel = (x0, x1, material) => {
    plane(x1 - x0 - 0.1, 2.5, material, (x0 + x1) / 2, UP + 1.33, -11.99);
    room(x0 - 0.04, x0 + 0.06, UP, 6.75, -12.05, -11.93, M.frame);
    room(x1 - 0.06, x1 + 0.04, UP, 6.75, -12.05, -11.93, M.frame);
    room(x0, x1, UP, UP + 0.1, -12.05, -11.94, M.frame);
    room(x0, x1, UP + 2.58, 6.75, -12.05, -11.94, M.frame);
  };
  panel(103.3, 104.6, door);
  room(104.42, 104.47, UP + 0.85, UP + 1.45, -11.9, -11.85, M.nosing);
  for (let x = 104.7; x < 117; x += 1.3) panel(x, x + 1.24, pane);
  const image = new Image();
  image.onload = () => {
    door.map = glazing(true, image);
    door.needsUpdate = true;
    onImage();
  };
  image.src = "/assets/hornsby-logo-cropped.png";

  return { entranceDoor, badges };
}

// Fuse everything that shares a material, so the whole street takes a few dozen draw calls.
function mergeStatic(scene) {
  const groups = new Map();
  scene.updateMatrixWorld(true);
  for (const mesh of [...scene.children]) {
    if (!mesh.isMesh || mesh.isInstancedMesh || mesh.material.transparent) continue;
    const key = `${mesh.material.uuid}${mesh.castShadow}${mesh.receiveShadow}`;
    if (!groups.has(key)) groups.set(key, []);
    groups.get(key).push(mesh);
  }
  for (const meshes of groups.values()) {
    if (meshes.length < 2) continue;
    const parts = meshes.map((mesh) => {
      const geometry = mesh.geometry.index ? mesh.geometry.toNonIndexed() : mesh.geometry.clone();
      mesh.geometry.dispose();
      scene.remove(mesh);
      return geometry.applyMatrix4(mesh.matrixWorld);
    });
    const merged = new T.BufferGeometry();
    for (const [name, size] of [["position", 3], ["normal", 3], ["uv", 2]]) {
      const data = new Float32Array(parts.reduce((sum, part) => sum + part.attributes[name].array.length, 0));
      let offset = 0;
      for (const part of parts) {
        data.set(part.attributes[name].array, offset);
        offset += part.attributes[name].array.length;
      }
      merged.setAttribute(name, new T.Float32BufferAttribute(data, size));
    }
    const mesh = new T.Mesh(merged, meshes[0].material);
    mesh.castShadow = meshes[0].castShadow;
    mesh.receiveShadow = meshes[0].receiveShadow;
    scene.add(mesh);
  }
}

export function createScene(canvas, { onFrame, onState }) {
  const renderer = new T.WebGLRenderer({ canvas, antialias: true, powerPreference: "low-power" });
  renderer.shadowMap.enabled = true;
  renderer.shadowMap.type = T.PCFShadowMap;
  renderer.shadowMap.autoUpdate = false;
  renderer.shadowMap.needsUpdate = true;

  const scene = new T.Scene();
  scene.fog = new T.Fog("#d3e6f3", 140, 330);
  scene.add(new T.HemisphereLight("#e4f1ff", "#b3a48e", 1.9));
  const sun = new T.DirectionalLight("#fff1d8", 2.45);
  sun.position.set(20, 70, 62);
  sun.target.position.set(52, 0, 0);
  sun.castShadow = true;
  sun.shadow.mapSize.set(4096, 2048);
  Object.assign(sun.shadow.camera, { left: -90, right: 90, top: 45, bottom: -45, near: 5, far: 190 });
  sun.shadow.bias = -0.0006;
  sun.shadow.normalBias = 0.06;
  scene.add(sun, sun.target);

  const camera = new T.PerspectiveCamera(50, 1, 0.12, 900);
  const { entranceDoor, badges } = buildWorld(scene, () => draw());
  mergeStatic(scene);

  // ---- Route curves --------------------------------------------------------------------
  const spot = (r) => new T.Vector3(r.at[0], 0, r.at[1]);
  const walkCurve = new T.CatmullRomCurve3(ROUTE.map(spot), false, "centripetal");
  const lookCurve = new T.CatmullRomCurve3(ROUTE.map((r) => new T.Vector3(...r.look)), false, "centripetal");
  const stops = ROUTE.flatMap((r, i) => (r.stop === undefined ? [] : [i / (ROUTE.length - 1)]));
  const poseAt = (u) => {
    const eye = walkCurve.getPoint(u);
    eye.y = floorAt(eye.x, eye.z) + EYE;
    return { eye, look: lookCurve.getPoint(u) };
  };
  // Effort along the route: metres walked plus some time for turning the head.
  const SAMPLES = 900;
  const effort = [0];
  for (let i = 1, before = poseAt(0); i <= SAMPLES; i += 1) {
    const now = poseAt(i / SAMPLES);
    const turn = now.look.clone().sub(now.eye).angleTo(before.look.clone().sub(before.eye));
    effort.push(effort[i - 1] + now.eye.distanceTo(before.eye) + turn * 1.6);
    before = now;
  }
  const effortAt = (u) => effort[Math.round(u * SAMPLES)];
  const paramAt = (value) => {
    let low = 0;
    let high = SAMPLES;
    while (high - low > 1) {
      const mid = (low + high) >> 1;
      if (effort[mid] <= value) low = mid;
      else high = mid;
    }
    return (low + (value - effort[low]) / (effort[high] - effort[low] || 1)) / SAMPLES;
  };

  // Arrows on the ground
  const arrowShape = new T.Shape();
  [[-0.34, -0.26], [0, 0.1], [0.34, -0.26], [0.34, 0.02], [0, 0.38], [-0.34, 0.02]].forEach(([x, y], i) =>
    i ? arrowShape.lineTo(x, y) : arrowShape.moveTo(x, y)
  );
  const arrowGeometry = new T.ShapeGeometry(arrowShape);
  arrowGeometry.rotateX(-Math.PI / 2);
  const arrowSpots = [];
  const lastArrow = stops[stops.length - 1] - 0.012;
  for (let i = 0, from = null; i <= SAMPLES * 3; i += 1) {
    const u = i / (SAMPLES * 3);
    if (u > lastArrow) break;
    const p = walkCurve.getPoint(u);
    if (!from || p.distanceTo(from) > (p.z < -8.1 ? 0.58 : 1.5)) {
      arrowSpots.push([p, walkCurve.getTangent(u)]);
      from = p;
    }
  }
  const arrows = new T.InstancedMesh(
    arrowGeometry, new T.MeshBasicMaterial({ color: "#2f8f3a", side: T.DoubleSide }), arrowSpots.length
  );
  const marker = new T.Object3D();
  arrowSpots.forEach(([p, direction], i) => {
    const indoors = p.z < -8.1;
    const tread = indoors ? treadAt(p.x, p.z) : { x: p.x, z: p.z, y: 0.03 };
    marker.position.set(tread.x, tread.y + 0.02, tread.z);
    marker.rotation.set(0, Math.atan2(-direction.x, -direction.z), 0);
    marker.scale.setScalar(indoors ? 0.42 : 1);
    marker.updateMatrix();
    arrows.setMatrixAt(i, marker.matrix);
  });
  arrows.frustumCulled = false;
  scene.add(arrows);

  // Bold line for the bird's-eye view, drawn over everything
  const linePoints = [];
  for (let i = 0; i <= 90; i += 1) {
    const p = walkCurve.getPoint((stops[ARCHWAY + 1] * i) / 90);
    linePoints.push(new T.Vector3(p.x, 0.5, p.z));
  }
  const line = new T.Mesh(
    new T.TubeGeometry(new T.CatmullRomCurve3(linePoints), 180, 0.55, 6),
    new T.MeshBasicMaterial({ color: "#2f8f3a", depthTest: false, transparent: true, opacity: 0.95, fog: false })
  );
  line.renderOrder = 10;
  scene.add(line);

  // ---- Camera ---------------------------------------------------------------------------
  let width = 1;
  let height = 1;
  let mode = "overview"; // overview | stop | moving
  let where = 0; // position along the route, 0..1
  let orbit = 0;
  let turn = { yaw: 0, pitch: 0 };
  let animation = 0;
  let queued = 0;
  const probe = new T.PerspectiveCamera();
  const pinSpot = (index) => {
    if (index === 0) return new T.Vector3(0, 1, 0);
    if (index === WEST.stop) return new T.Vector3(WEST.x, 1, SHOPS + 0.4);
    return walkCurve.getPoint(stops[Math.min(index, ARCHWAY)]).setY(1);
  };
  const eyeNow = new T.Vector3();
  const lookNow = new T.Vector3();

  const overviewPose = () => {
    // Look along the street on a tall phone screen, across it on a wide one, and
    // move in as close as possible while every pin (and the indoor stack) still fits.
    const tall = width / height < 1.2;
    const angle = orbit + (tall ? -0.72 : -0.12);
    const tilt = tall ? 0.72 : 0.66;
    const direction = new T.Vector3(
      Math.sin(angle) * Math.cos(tilt), Math.sin(tilt), Math.cos(angle) * Math.cos(tilt)
    );
    const look = new T.Vector3(47, 0, -3);
    const eye = new T.Vector3();
    const side = tall ? 0.74 : 0.8;
    const top = 1 - 320 / height;
    for (let distance = 50; distance < 220; distance += 2) {
      probe.fov = camera.fov;
      probe.aspect = camera.aspect;
      probe.updateProjectionMatrix();
      let fits = false;
      // Re-centre on the pins, then check them against the frame.
      for (let pass = 0; pass < 3; pass += 1) {
        eye.copy(direction).multiplyScalar(distance).add(look);
        probe.position.copy(eye);
        probe.lookAt(look);
        probe.updateMatrixWorld();
        const spots = [0, 1, 2, 3, 4].map((i) => pinSpot(i).project(probe));
        const xs = spots.map((p) => p.x);
        const ys = spots.map((p) => p.y);
        const midX = (Math.min(...xs) + Math.max(...xs)) / 2;
        const midY = (Math.min(...ys) - 0.78 + Math.max(...ys) + 1 - top) / 2 + 0.3;
        fits = Math.max(...xs) - Math.min(...xs) < side * 2 && Math.max(...ys) < top && Math.min(...ys) > -0.78;
        const reach = distance * Math.tan((camera.fov * Math.PI) / 360);
        const right = new T.Vector3(Math.cos(angle), 0, -Math.sin(angle));
        const away = new T.Vector3(-Math.sin(angle), 0, -Math.cos(angle));
        if (pass < 2) {
          look.addScaledVector(right, midX * reach * camera.aspect * 0.9);
          look.addScaledVector(away, midY * reach * 0.6);
        }
      }
      if (fits) break;
    }
    return { eye, look };
  };
  const setPose = ({ eye, look }) => {
    eyeNow.copy(eye);
    lookNow.copy(look);
  };

  function draw() {
    queued = 0;
    camera.position.copy(eyeNow);
    camera.lookAt(lookNow);
    if (mode !== "overview") {
      camera.rotation.reorder("YXZ");
      camera.rotation.y += turn.yaw;
      camera.rotation.x = clamp(camera.rotation.x + turn.pitch, -1.2, 1.2);
    }
    // The entrance door opens as you reach it.
    const near = eyeNow.x > 96 && eyeNow.x < 99.5 && eyeNow.z < -8.2 ? clamp((-8.2 - eyeNow.z) / 1.5, 0, 1) : 0;
    entranceDoor.rotation.y = -near * 1.6;
    const high = eyeNow.y > 14;
    for (const mark of badges) {
      mark.quaternion.copy(camera.quaternion);
      mark.visible = !high && mark.position.distanceTo(eyeNow) > 3;
    }
    line.visible = high;
    arrows.visible = !high;
    renderer.render(scene, camera);
    onFrame(mode);
  }
  const redraw = () => {
    if (!queued) queued = requestAnimationFrame(draw);
  };

  function run(duration, update) {
    cancelAnimationFrame(animation);
    return new Promise((resolve) => {
      let start;
      const frame = (now) => {
        start ??= now;
        const t = Math.min(1, (now - start) / duration);
        update(t < 0.5 ? 2 * t * t : 1 - (2 - 2 * t) ** 2 / 2);
        draw();
        if (t < 1) animation = requestAnimationFrame(frame);
        else resolve();
      };
      animation = requestAnimationFrame(frame);
    });
  }
  const setMode = (value) => {
    mode = value;
    onState(value);
  };

  const api = {
    outdoor: ARCHWAY + 1,
    resize(w, h) {
      width = w;
      height = h;
      renderer.setPixelRatio(Math.min(window.devicePixelRatio || 1, w < 600 ? 2 : 1.75));
      renderer.setSize(w, h, false);
      camera.aspect = w / h;
      camera.fov = w / h < 1.2 ? 62 : 52;
      camera.updateProjectionMatrix();
      if (mode === "overview") setPose(overviewPose());
      draw();
    },
    // Cut straight to a stop.
    show(index) {
      cancelAnimationFrame(animation);
      where = stops[index];
      turn = { yaw: 0, pitch: 0 };
      setPose(poseAt(where));
      setMode("stop");
      draw();
    },
    // Swoop from the bird's-eye view down to an outdoor stop.
    async descend(index) {
      const from = { eye: eyeNow.clone(), look: lookNow.clone() };
      where = stops[index];
      const to = poseAt(where);
      turn = { yaw: 0, pitch: 0 };
      setMode("moving");
      await run(1900, (k) => {
        eyeNow.lerpVectors(from.eye, to.eye, k);
        lookNow.lerpVectors(from.look, to.look, Math.min(1, k * 1.15));
      });
      setMode("stop");
    },
    async walk(index) {
      const from = effortAt(where);
      const to = effortAt(stops[index]);
      const yaw = turn.yaw;
      const pitch = turn.pitch;
      setMode("moving");
      await run(clamp(Math.abs(to - from) * 210, 1800, 6200), (k) => {
        where = paramAt(from + (to - from) * k);
        turn.yaw = yaw * Math.max(0, 1 - k * 5);
        turn.pitch = pitch * Math.max(0, 1 - k * 5);
        setPose(poseAt(where));
      });
      where = stops[index];
      setMode("stop");
    },
    overview() {
      cancelAnimationFrame(animation);
      setMode("overview");
      setPose(overviewPose());
      draw();
    },
    look(dx, dy) {
      if (mode === "overview") {
        orbit = clamp(orbit - dx * 0.005, -0.9, 0.9);
        setPose(overviewPose());
      } else if (mode === "stop") {
        turn.yaw += dx * 0.0045;
        turn.pitch = clamp(turn.pitch + dy * 0.0035, -0.7, 0.7);
      } else return;
      redraw();
    },
    // Where a stop's pin belongs on screen in the bird's-eye view.
    pin(index) {
      const project = pinSpot(index).project(camera);
      return { x: ((project.x + 1) / 2) * width, y: ((1 - project.y) / 2) * height };
    },
  };
  return api;
}
