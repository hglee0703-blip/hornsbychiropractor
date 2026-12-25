// The outdoor half of the 3D directions model: fountain plaza, lawn and the Florence Street shops.
// Shapes follow the clinic's walkthrough video and the look of the street, so sizes are approximate.
// Shop names appear only where the video shows them.
import * as T from "/assets/vendor/three-0.188.min.js";
import { fuse, pause } from "/directions-kit.js";

export const SHOPS = -8; // z of the shopfronts

const RAD = Math.PI / 180;
const EAST = Math.PI / 2;
const WEST = -Math.PI / 2;
const NORTH = Math.PI;

// `front` holds the buildings that stand between the bird's-eye view and the route.
export async function buildStreet(kit, front) {
  const {
    scene, rand, M, canvasTexture, lambert, inside, place,
    add, box, post, plane, flat, tube, polygon, ring, thick, slab, curve,
  } = kit;
  const pane = (x0, x1, y0, y1, z, material = M.glass, turn = 0) =>
    plane(x1 - x0, y1 - y0, material, (x0 + x1) / 2, (y0 + y1) / 2, z, turn);
  // Round ceiling light, facing down
  const lamp = (x, y, z, radius = 0.14) => {
    const mesh = add(new T.CircleGeometry(radius, 14), M.light, x, y, z, false);
    mesh.rotation.x = Math.PI / 2;
  };
  const every = (from, to, size, draw) => {
    const count = Math.max(1, Math.round((to - from) / size));
    for (let i = 0; i <= count; i += 1) draw(from + ((to - from) * i) / count, i);
  };

  // ---- Signs, posters and banners: drawn on one sheet, so they cost one draw call -----------
  const SHEET = [2048, 1280];
  const sheet = canvasTexture(...SHEET, () => {});
  const ink = sheet.image.getContext("2d");
  const shelf = { x: 0, y: 0, h: 0 };
  const printed = lambert("#ffffff", { map: sheet, emissive: "#ffffff", emissiveMap: sheet, emissiveIntensity: 0.4 });
  const artwork = (w, h, background, draw) => {
    if (shelf.x + w + 8 > SHEET[0]) {
      shelf.x = 0;
      shelf.y += shelf.h;
      shelf.h = 0;
    }
    const x = shelf.x + 4;
    const y = shelf.y + 4;
    shelf.x += w + 8;
    shelf.h = Math.max(shelf.h, h + 8);
    if (shelf.y + shelf.h > SHEET[1]) console.warn("The sign sheet is full");
    ink.save();
    ink.translate(x, y);
    ink.beginPath();
    ink.rect(-4, -4, w + 8, h + 8);
    ink.clip();
    ink.fillStyle = background;
    ink.fillRect(-4, -4, w + 8, h + 8);
    if (draw) draw(ink, w, h);
    ink.restore();
    return { x: x / SHEET[0], y: 1 - (y + h) / SHEET[1], w: w / SHEET[0], h: h / SHEET[1] };
  };
  const print = (art, w, h, x, y, z, turn = 0) => {
    const mesh = plane(w, h, printed, x, y, z, turn);
    const { uv } = mesh.geometry.attributes;
    for (let i = 0; i < uv.count; i += 1) uv.setXY(i, art.x + uv.getX(i) * art.w, art.y + uv.getY(i) * art.h);
    return mesh;
  };
  const write = (c, text, x, y, font, color, width) => {
    c.font = font;
    c.fillStyle = color;
    c.textAlign = "center";
    c.textBaseline = "middle";
    c.fillText(text, x, y, width);
  };
  const dot = (c, x, y, r, color) => {
    c.fillStyle = color;
    c.beginPath();
    c.arc(x, y, r, 0, 7);
    c.fill();
  };
  const cafe = (background, color, sub) => artwork(1000, 196, background, (c) => {
    dot(c, 118, 98, 66, color);
    write(c, "M", 118, 102, "700 74px Georgia, serif", background);
    write(c, "the momos", 560, 82, "700 104px Georgia, serif", color, 640);
    write(c, sub, 560, 158, "700 30px Arial", color, 600);
  });
  const abstract = (w, h, colors) => artwork(w, h, colors[0], (c) => {
    c.globalAlpha = 0.8;
    for (let i = 1; i < 10; i += 1) {
      dot(c, rand() * w, h * (0.2 + rand() * 0.9), h * (0.14 + rand() * 0.34), colors[i % colors.length]);
    }
    c.globalAlpha = 1;
  });
  const banner = (background, color) => artwork(96, 256, background, (c) => {
    c.fillStyle = color;
    for (const [x, y, s] of [[30, 60, 1], [62, 118, 1.3], [34, 190, 1.1]]) {
      c.beginPath();
      c.ellipse(x, y, 13 * s, 34 * s, 0.6, 0, 7);
      c.fill();
    }
  });
  const notice = (header, body) => artwork(128, 176, "#f6f4ec", (c) => {
    c.fillStyle = header;
    c.fillRect(0, 0, 128, 58);
    c.fillStyle = body;
    c.fillRect(12, 72, 104, 44);
    c.fillStyle = "#6b6f74";
    for (const y of [128, 142, 156]) c.fillRect(12, y, 104, 5);
  });
  const numeral = (text) => artwork(128, 72, "#e8e2d2", (c) => write(c, text, 64, 38, "700 50px Georgia, serif", "#3b3a37", 110));
  const art = {
    // Ordered by height, so the sheet packs tightly
    bazaar: artwork(1000, 196, "#f4f2ea", (c) => {
      c.fillStyle = "#2a2622";
      c.fillRect(22, 30, 158, 136);
      dot(c, 72, 92, 26, "#c9b48d");
      dot(c, 128, 104, 32, "#a8794c");
      write(c, "HORNSBY INDIAN BAZAAR", 592, 100, "700 62px Georgia, serif", "#1d1d1d", 760);
    }),
    optical: artwork(1000, 196, "#3f7f93", (c) => {
      write(c, "HORNSBY", 236, 66, "700 66px Arial", "#ffffff", 380);
      write(c, "OPTICAL", 236, 136, "700 66px Arial", "#ffffff", 380);
      c.strokeStyle = "#ffffff";
      c.lineWidth = 9;
      c.lineJoin = "round";
      c.strokeRect(520, 58, 168, 84);
      c.strokeRect(746, 58, 168, 84);
      c.beginPath();
      c.moveTo(688, 78);
      c.quadraticCurveTo(717, 56, 746, 78);
      c.stroke();
    }),
    cafeLight: cafe("#f4f2ea", "#1d1d1d", "CAFE  |  RESTAURANT  |  BAR"),
    cafeDark: cafe("#16191c", "#ffffff", "BREAKFAST  |  LUNCH  |  DINNER"),
    corner: artwork(500, 98, "#f2efe6", (c) => {
      c.lineWidth = 9;
      c.lineCap = "round";
      ["#e2542d", "#f0932b", "#c0392b"].forEach((color, i) => {
        c.strokeStyle = color;
        c.beginPath();
        c.moveTo(90 + i * 100, 66);
        c.bezierCurveTo(110 + i * 100, 4, 140 + i * 100, 104, 176 + i * 100, 30);
        c.stroke();
      });
      dot(c, 420, 48, 20, "#5f9e3f");
    }),
    blank: artwork(500, 98, "#f4f3ee"),
    yellow: artwork(500, 98, "#efc02b", (c) => {
      c.fillStyle = "#3a2f1a";
      for (const [x, w] of [[40, 90], [142, 60], [214, 118], [344, 44], [400, 62]]) c.fillRect(x, 26, w, 22);
      c.fillRect(90, 62, 320, 10);
    }),
    timber: artwork(380, 98, "#5b3a22", (c) => write(c, "Westfield", 190, 51, "700 74px Georgia, serif", "#ffa24a", 340)),
    westfield: artwork(500, 300, "#f5f4f1", (c) => {
      write(c, "Westfield", 250, 130, "700 104px Georgia, serif", "#a3663f", 440);
      write(c, "HORNSBY", 250, 216, "700 38px Arial", "#3f3f3f", 300);
    }),
    big: abstract(500, 300, ["#eec9ab", "#f3e3cf", "#d98d6b", "#8fb8c4", "#c86f58"]),
    fascia: artwork(500, 150, "#a5392b", (c) => {
      dot(c, 96, 78, 46, "#e98b3a");
      dot(c, 210, 84, 34, "#f3c14f");
      dot(c, 306, 70, 42, "#d95f35");
      dot(c, 412, 84, 36, "#7fa845");
    }),
    ads: [
      abstract(320, 160, ["#f2e8d8", "#e6b93c", "#c9d6df", "#6f8f9b"]),
      abstract(320, 160, ["#cfe0e6", "#ffffff", "#5e8ca6", "#e9a27a"]),
      abstract(320, 160, ["#ead3c6", "#b5533c", "#f0b35b", "#7a4636"]),
      abstract(320, 160, ["#dfe6d2", "#7da453", "#f1ead0", "#c4523f"]),
    ],
    supermarket: artwork(250, 76, "#efece4", (c) => write(c, "coles", 125, 34, "700 66px Arial", "#d3222b", 230)),
    notices: [notice("#4a7396", "#e3c768"), notice("#dfc05a", "#a9604c"), notice("#5d8a72", "#e9e2d0"), notice("#a65a4a", "#e3cf8e")],
    smoking: artwork(96, 146, "#fbfaf6", (c) => {
      c.fillStyle = "#33383c";
      c.fillRect(22, 48, 44, 9);
      c.strokeStyle = "#d9611e";
      c.lineWidth = 9;
      c.beginPath();
      c.arc(48, 52, 34, 0, 7);
      c.moveTo(24, 28);
      c.lineTo(72, 76);
      c.stroke();
      write(c, "NO", 48, 108, "700 20px Arial", "#1f2b4d");
      write(c, "SMOKING", 48, 129, "700 17px Arial", "#1f2b4d", 86);
    }),
    board: artwork(160, 220, "#7a2f1f", (c) => {
      dot(c, 78, 84, 58, "#e8dcc3");
      dot(c, 78, 84, 44, "#d9822b");
      dot(c, 62, 74, 16, "#6f9a3a");
      dot(c, 96, 92, 18, "#b23a22");
      c.fillStyle = "#e98b2f";
      c.fillRect(0, 160, 160, 60);
      c.fillStyle = "#ffffff";
      c.fillRect(24, 176, 112, 9);
      c.fillRect(40, 194, 80, 7);
    }),
    menu: artwork(160, 260, "#17191b", (c) => {
      c.fillStyle = "#e9e6dd";
      c.fillRect(46, 22, 68, 22);
      for (let y = 66; y < 240; y += 15) c.fillRect(22, y, 60 + ((y * 7) % 56), 4);
    }),
    green: banner("#8fc31f", "#e9f5c8"),
    plum: banner("#5b2f4a", "#e58a5a"),
    gold: banner("#2f3a33", "#e2c62f"),
    hours: ["XII", "III", "VI", "IX"].map(numeral),
  };

  // ---- Ground -----------------------------------------------------------------------------
  flat(900, 900, lambert("#b9c4ac"), 50, -0.1, 0);
  for (const [x0, x1, z0, z1] of [[138, 147, -150, 150], [-130, 230, -82, -73], [-130, 230, 62, 71], [-66, -57, -150, 150], [147, 230, -2, 8]]) {
    flat(x1 - x0, z1 - z0, M.asphalt, (x0 + x1) / 2, -0.05, (z0 + z1) / 2);
  }
  flat(196, 142, M.paving, 40, 0, -10);
  flat(65, 6.3, M.footpath, 101.5, 0.025, -4.85);
  flat(15, 13, M.redPaving, 76, 0.02, 4.8);
  flat(56, 10, M.asphalt, 111, 0.02, 3.3);
  box(83.5, 138, 0, 0.09, -1.85, -1.68, M.grey);
  box(83.5, 138, 0, 0.09, 8.3, 8.47, M.grey);
  for (let x = 101; x < 137; x += 5.4) for (const z of [-0.6, 7.2]) flat(0.12, 2.2, M.white, x, 0.035, z);
  // Pale bands circle the fountain and fan out across the plaza
  for (const r of [9.6, 16.4]) curve(r, r + 0.34, 0, 360, 0, 0.02, M.band);
  for (let a = 0; a < 360; a += 30) {
    place(0, 0, -a * RAD, () => box(9.9, 21, 0, 0.018, -0.09, 0.09, M.band));
  }
  flat(7.4, 17.6, lambert("#ffffff", {
    map: canvasTexture(320, 768, (c, w, h) => {
      c.fillStyle = "#b5a497";
      c.fillRect(0, 0, w, h);
      c.translate(w / 2, h / 2);
      c.rotate(0.5);
      for (let i = -16; i < 16; i += 1) {
        for (let k = -16; k < 16; k += 1) {
          c.fillStyle = ["#d8cdc2", "#a5958a", "#c7b3a6"][(((i + k) % 2) + 2) % 2 ? 1 : (((i - k) / 2) % 2 ? 2 : 0)];
          c.fillRect(i * 42 + 1, k * 42 + 1, 40, 40);
        }
      }
    }),
  }), 29.6, 0.03, -0.9);
  // The lawn, with a pale edge
  flat(34.4, 18.6, M.turf, 51, 0.04, -0.9);
  box(33.55, 33.8, 0, 0.06, -10.2, 8.4, M.white);
  box(68.2, 68.45, 0, 0.06, -10.2, 8.4, M.white);

  await pause();

  // ---- Fountain (the water clock) ---------------------------------------------------------
  curve(5.6, 6.35, 0, 360, 0, 0.64, M.stone);
  curve(5.45, 6.5, 0, 360, 0.64, 0.8, M.stone).castShadow = false;
  for (let a = 0; a < 360; a += 18) {
    place(0, 0, -a * RAD, () => box(6.34, 6.36, 0, 0.64, -0.012, 0.012, M.joint));
  }
  const water = add(new T.CircleGeometry(5.7, 48), M.water, 0, 0.5, 0, false);
  water.rotation.x = -Math.PI / 2;
  water.receiveShadow = true;
  art.hours.forEach((hour, i) => {
    const a = i * EAST - 0.6;
    const plate = print(hour, 1.5, 0.85, Math.sin(a) * 4.5, 0.56, -Math.cos(a) * 4.5);
    plate.rotation.set(-Math.PI / 2, 0, -a);
  });
  add(new T.CylinderGeometry(3.1, 3.3, 0.9, 32), M.dark, 0, 0.45, 0);
  add(new T.CylinderGeometry(3.22, 3.22, 0.07, 32), M.shade, 0, 0.92, 0);
  // Turned so its chimes face people arriving from the west
  place(0, 0, -1.62, () => {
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
      add(new T.ConeGeometry(0.06, 0.3, 5), M.bronze, p.x, p.y + 0.28, p.z);
    }
    // Toothed wheel
    const wheel = add(new T.TorusGeometry(1.35, 0.13, 8, 36), M.bronze, -2.3, 2.7, 0.2);
    wheel.rotation.y = 0.54;
    for (let i = 0; i < 6; i += 1) {
      const spoke = add(new T.CylinderGeometry(0.05, 0.05, 2.7, 6), M.bronze, -2.3, 2.7, 0.2);
      spoke.rotation.set(0, 0.54, (i * Math.PI) / 6);
    }
    for (let i = 0; i < 24; i += 1) {
      const a = (i * Math.PI) / 12;
      const tooth = box(-0.06, 0.06, -0.1, 0.1, -0.09, 0.09, M.bronze);
      tooth.position.set(-2.3 + Math.cos(a) * 1.54 * Math.cos(0.54), 2.7 + Math.sin(a) * 1.54, 0.2 - Math.cos(a) * 1.54 * Math.sin(0.54));
      tooth.rotation.set(0, 0.54, a);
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
  });

  await pause();

  // ---- Westfield: a curved glass bridge around the plaza ------------------------------------
  const FROM = -118;
  const TO = 40;
  const at = (angle, radius) => [Math.cos(angle * RAD) * radius, Math.sin(angle * RAD) * radius];
  const arc = (inner, outer, y0, y1, material, from = FROM, to = TO) => curve(inner, outer, from, to, y0, y1, material);
  const onArc = (angle, radius, y, w, h, d, material) => {
    const [x, z] = at(angle, radius);
    const mesh = box(-w / 2, w / 2, -h / 2, h / 2, -d / 2, d / 2, material);
    mesh.position.set(x, y, z);
    mesh.rotation.set(0, Math.PI / 2 - angle * RAD, 0, "YXZ");
    return mesh;
  };
  const picture = (image, w, h, angle, radius, y) => {
    const [x, z] = at(angle, radius);
    return print(image, w, h, x, y, z, -angle * RAD - Math.PI / 2);
  };
  arc(21, 33, 4.7, 4.95, M.timber);
  arc(20.9, 33.1, 4.95, 5.95, M.spandrel);
  arc(21.15, 32.85, 5.95, 8.9, M.curtain);
  arc(20.8, 33.2, 8.9, 9.7, M.metal);
  arc(21.4, 32.6, 9.7, 9.76, M.roof);
  arc(21.02, 21.12, 7.12, 7.22, M.white);
  every(FROM + 1, TO - 1, 3.5, (a, i) => {
    onArc(a, 21.08, 7.42, 0.07, 2.96, 0.12, M.white);
    onArc(a, 20.89, 5.45, 0.025, 1, 0.03, M.steel);
    onArc(a, 27, 4.69, 0.03, 0.03, 12, M.tile);
    if (i % 2) {
      for (const r of [22.6, 28.5]) {
        const [x, z] = at(a + 1.75, r);
        lamp(x, 4.68, z, 0.17);
      }
    }
  });
  // Louvred sunshade along the top edge
  for (let k = 0; k < 7; k += 1) arc(20.5 - k * 0.42, 20.64 - k * 0.42, 9.85 + k * 0.19, 9.92 + k * 0.19, M.steel);
  every(FROM + 1, TO - 1, 11, (a) => {
    onArc(a, 19.35, 10.42, 0.11, 0.14, 3.5, M.shade).rotation.x = 0.43;
  });
  [[-96, 0], [-87.5, 1], [-79, 2], [-33, 3], [-24.5, 1], [-16, 0], [6, 2], [14.5, 3]].forEach(([a, i]) => {
    onArc(a, 20.98, 8.05, 3.1, 1.6, 0.1, M.white);
    picture(art.ads[i], 2.94, 1.46, a, 20.92, 8.05);
  });
  for (const [a, image, w, h, y] of [[-58, art.westfield, 6.2, 3.7, 7.35], [32, art.westfield, 6.8, 4.1, 7.5], [-109, art.big, 7.4, 4.4, 7.6]]) {
    onArc(a, 20.38, y, w + 0.16, h + 0.16, 0.24, M.white);
    picture(image, w, h, a, 20.24, y);
  }
  // Shops under the bridge, and the way in
  for (const [from, to] of [[FROM, -24], [24, TO]]) {
    arc(27.1, 32.6, 0, 4.7, M.shade, from, to);
    arc(27, 27.12, 0.25, 3.5, M.curtain, from, to);
    arc(26.9, 27.12, 0, 0.25, M.steel, from, to);
    arc(26.88, 27.12, 3.5, 4.7, M.pale, from, to);
    every(from + 0.4, to - 0.4, 4, (a) => onArc(a, 26.96, 1.85, 0.09, 3.3, 0.14, M.white));
  }
  onArc(-46, 26.9, 1.55, 6.6, 3.1, 0.2, M.dark);
  for (const [d, y, w, h] of [[0, 2.85, 5.6, 0.1], [0, 0.03, 2.2, 0.06], [-4.4, 1.5, 1, 1.5], [-2.3, 1.7, 0.6, 1], [2.6, 1.6, 0.8, 1.2], [5.2, 1.5, 0.9, 1.6]]) {
    onArc(-46 + d, 26.79, y, w, h, 0.02, M.glow);
  }
  for (const d of [-6.9, -4.6, -2.3, 0, 2.3, 4.6, 6.9]) onArc(-46 + d, 26.78, 1.55, 0.13, 3.1, 0.14, M.white);
  for (const y of [2.45, 3.12]) onArc(-46, 26.78, y, 6.6, 0.12, 0.14, M.white);
  picture(art.supermarket, 2, 0.6, -40.5, 26.7, 3.95);
  const sign = onArc(-46, 21.9, 4.15, 3.2, 1, 0.14, M.dark);
  picture(art.timber, 3, 0.9, -46, 21.8, 4.15);
  sign.castShadow = false;
  const waves = new T.PlaneGeometry(7.4, 4, 40, 1);
  for (let i = 0; i < waves.attributes.position.count; i += 1) {
    waves.attributes.position.setZ(i, Math.sin(waves.attributes.position.getX(i) * 1.7) * 0.16);
  }
  waves.computeVertexNormals();
  waves.rotateX(Math.PI / 2);
  const [wavesX, wavesZ] = at(-46, 24.6);
  add(waves, M.sail, wavesX, 4.3, wavesZ, false).rotation.y = Math.PI / 2 + 46 * RAD;
  for (const a of [-108, -90, -72, -54, -38, -21, 21, 37]) {
    const [x, z] = at(a, 22.6);
    add(new T.CylinderGeometry(0.32, 0.32, 4.7, 18), M.navy, x, 2.35, z);
    add(new T.CylinderGeometry(0.36, 0.36, 1.25, 18), M.grey, x, 0.62, z);
  }

  // Café tents beside the plaza
  const tent = (x, z, size, posts, height = 2.7) => {
    const half = size / 2;
    const top = add(new T.ConeGeometry(half * Math.SQRT2, size * 0.3, 4), M.white, x, height + size * 0.15, z);
    top.rotation.y = Math.PI / 4;
    for (const side of [-1, 1]) {
      box(x - half, x + half, height - 0.2, height + 0.03, z + side * half - 0.03, z + side * half + 0.03, M.white);
      box(x + side * half - 0.03, x + side * half + 0.03, height - 0.2, height + 0.03, z - half, z + half, M.white);
      for (const end of [-1, 1]) {
        box(x + side * half - 0.06, x + side * half + 0.06, 0, height, z + end * half - 0.06, z + end * half + 0.06, posts);
      }
    }
  };
  const table = (x, z) => {
    add(new T.CylinderGeometry(0.42, 0.42, 0.05, 16), M.timber, x, 0.75, z);
    add(new T.CylinderGeometry(0.04, 0.04, 0.74, 8), M.dark, x, 0.37, z);
    for (const side of [-1, 1]) {
      box(x + side * 0.78 - 0.2, x + side * 0.78 + 0.2, 0.42, 0.47, z - 0.2, z + 0.2, M.dark);
      box(x + side * 0.96 - 0.02, x + side * 0.96 + 0.02, 0.47, 0.92, z - 0.2, z + 0.2, M.dark);
      for (const dx of [-0.17, 0.17]) for (const dz of [-0.17, 0.17]) {
        box(x + side * 0.78 + dx - 0.015, x + side * 0.78 + dx + 0.015, 0, 0.42, z + dz - 0.015, z + dz + 0.015, M.dark);
      }
    }
  };
  for (const [x, z] of [[15.6, 13.4], [11.8, 16.6]]) {
    place(x, z, 0.72, () => {
      tent(0, 0, 4.2, M.white);
      table(-0.9, 0.4);
      table(1.1, -0.5);
      box(-2.1, 2.1, 0, 0.95, -2.13, -2.09, M.white);
    });
  }
  const shrubs = []; // [x, y, z, size, tint]
  for (const [x, z, s] of [[11.7, 11.6, 1], [8.9, 14.2, 0.9], [13, 10.2, 0.6]]) {
    const pot = add(new T.SphereGeometry(0.55 * s, 18, 12), M.grey, x, 0.46 * s, z);
    pot.scale.y = 0.85;
    for (let i = 0; i < 6; i += 1) shrubs.push([x + (rand() - 0.5) * 0.6 * s, (1.1 + rand() * 0.5) * s, z + (rand() - 0.5) * 0.6 * s, 0.9 * s, "autumn"]);
  }

  await pause();

  // ---- Lawn, north side: sandstone building with blind arches ----------------------------------
  const WALL = -10.4;
  const BAY = 7.7;
  const bays = [0, 1, 2, 3, 4].map((i) => 31 + i * BAY);
  const face = polygon([[31, 6.1], [69.5, 6.1], [69.5, 10.4], [31, 10.4]]);
  for (const x of bays) {
    const hole = new T.Path();
    const cx = x + BAY / 2;
    hole.moveTo(cx - 3.1, 6.25);
    hole.lineTo(cx - 3.1, 7.6);
    hole.absarc(cx, 5.4, 3.8, Math.PI - 0.617, 0.617, true);
    hole.lineTo(cx + 3.1, 6.25);
    face.holes.push(hole);
    const hood = add(thick(ring(3.8, 4.1, 35.4, 144.6), 0.18), M.sandDark, cx, 5.4, WALL);
    hood.castShadow = false;
    box(cx - 3.1, cx + 3.1, 6.1, 9.4, WALL - 0.6, WALL - 0.3, M.sandPale);
    for (const dx of [-1.05, 1.05]) box(cx + dx - 0.03, cx + dx + 0.03, 6.2, 9.1, WALL - 0.32, WALL - 0.27, M.joint);
  }
  add(thick(face, 0.3), M.sand, 0, 0, WALL - 0.3);
  box(31, 69.5, 0, 10.3, -30, WALL - 0.6, M.sand);
  box(30.8, 69.7, 10.4, 10.62, WALL - 0.7, WALL + 0.14, M.sandDark);
  box(31.2, 69.3, 10.3, 10.36, -30, WALL - 0.7, M.roof);
  box(30.9, 69.6, 4.4, 6.1, WALL - 0.6, WALL + 0.32, M.sand);
  box(30.8, 69.7, 6.1, 6.24, WALL - 0.3, WALL + 0.4, M.sandDark);
  for (const x of [...bays, 69.5]) {
    box(x - 0.5, x + 0.5, 0, 4.4, WALL - 0.6, WALL + 0.12, M.sand);
    box(x - 0.42, x + 0.42, 4.4, 6.1, WALL, WALL + 0.42, M.sand);
    if (x < 69) post(x + 0.7, WALL + 0.42, 0.06, 6.2, 10.4, M.steel);
  }
  bays.forEach((x, i) => {
    const x0 = x + 0.5;
    const x1 = x + BAY - 0.5;
    if (i > 2) {
      // Louvres above the service doors
      for (let k = 0; k < 7; k += 1) box(x0 + 0.6, x1 - 0.6, 4.78 + k * 0.16, 4.86 + k * 0.16, WALL + 0.32, WALL + 0.38, M.sandPale);
      box(x0, x1, 3.4, 4.4, WALL - 0.6, WALL - 0.1, M.sand);
      box(x0, x1, 0, 3.4, WALL - 0.62, WALL - 0.58, M.dark);
      if (i === 3) {
        box(x0, x0 + 1.9, 0, 3.4, WALL - 0.5, WALL - 0.3, M.sandPale);
        for (let k = 0; k < 13; k += 1) box(x0 + 0.2, x0 + 1.7, 0.35 + k * 0.22, 0.45 + k * 0.22, WALL - 0.3, WALL - 0.25, M.sandDark);
      } else {
        for (let y = 0.1; y < 3.4; y += 0.17) box(x0 + 0.2, x1 - 0.2, y, y + 0.05, WALL - 0.58, WALL - 0.54, M.shade);
        for (const y of [0.55, 1.02]) box(x0 + 0.4, x0 + 3.4, y, y + 0.045, WALL + 0.35, WALL + 0.4, M.white);
        for (let k = 0; k < 3; k += 1) box(x0 + 0.4 + k * 1.47, x0 + 0.45 + k * 1.47, 0, 1.05, WALL + 0.35, WALL + 0.4, M.white);
      }
      return;
    }
    box(x0, x1, 0, 0.7, WALL - 0.5, WALL - 0.04, M.brick);
    box(x0, x1, 0.7, 0.78, WALL - 0.5, WALL + 0.02, M.white);
    box(x0, x1, 3.75, 4.4, WALL - 0.6, WALL - 0.04, M.sand);
    pane(x0, x1, 0.78, 3.75, WALL - 0.3);
    every(x0, x1, 2.3, (at0) => box(at0 - 0.04, at0 + 0.04, 0.78, 3.75, WALL - 0.32, WALL - 0.2, M.white));
    print(art.ads[i], 1.9, 2.1, x0 + (i === 1 ? 3.35 : 1.1), 2.1, WALL - 0.27);
  });
  // Steel canopy with downlights
  box(31.4, 69.5, 4.3, 4.38, WALL, WALL + 2.5, M.metal);
  box(31.4, 69.5, 4.2, 4.46, WALL + 2.46, WALL + 2.56, M.shade);
  every(31.8, 69.1, 1.93, (x, i) => {
    box(x - 0.05, x + 0.05, 4.16, 4.3, WALL, WALL + 2.46, M.shade);
    if (i % 2) lamp(x + 0.95, 4.29, WALL + 1.2, 0.09);
  });
  // The rest of the centre, with plant on the roof
  box(4, 69.6, 0, 12, -66, -30, M.pale);
  box(3.7, 69.9, 12, 12.5, -66.3, -65.7, M.concrete);
  box(3.7, 69.9, 12, 12.5, -30.3, -29.7, M.concrete);
  for (const x of [4, 69.6]) box(x - 0.3, x + 0.3, 12, 12.5, -66, -30, M.concrete);
  box(4.2, 69.4, 12, 12.06, -65.8, -30.2, M.roof);
  for (const [x, z, w, d, h] of [[12, -38, 5, 3, 1.6], [20, -40, 3, 3, 1.2], [30, -36, 6, 2.6, 1.5], [44, -39, 4, 4, 1.8], [58, -37, 7, 3, 1.4], [16, -56, 8, 4, 2.4], [52, -57, 6, 5, 2]]) {
    box(x, x + w, 12, 12 + h, z - d, z, M.unit);
  }
  for (const [x0, x1, z] of [[26, 48, -50], [34, 46, -16], [50, 64, -16]]) {
    const roof = z < -30 ? 12 : 10.3;
    box(x0, x1, roof, roof + 0.7, z - 3.4, z, M.white);
    box(x0 + 0.3, x1 - 0.3, roof + 0.7, roof + 0.76, z - 3.1, z - 0.3, M.glassHigh);
  }
  for (const [x, z] of [[36, -24], [41, -25], [55, -24], [61, -25]]) box(x, x + 2.6, 10.3, 11.5, z - 2, z, M.unit);

  await pause();

  // ---- Lawn, south side: brick block and offices with deep concrete balconies ---------------------
  inside(front, () => {
    const LAWN = 13.6;
    box(33.5, 42.8, 0, 11, 15, 34, M.terracotta);
    box(33.3, 43, 11, 11.3, 14.8, 34, M.sandDark);
    box(33.7, 42.6, 11.3, 11.34, 15.2, 34, M.roof);
    for (const y of [4.2, 6.4, 8.6]) box(33.5, 42.8, y, y + 0.05, 14.97, 15, M.joint);
    pane(34.2, 42.2, 0.3, 3.2, 14.96, M.glass, NORTH);
    every(34.2, 42.2, 2, (x) => box(x - 0.05, x + 0.05, 0.3, 3.2, 14.9, 14.97, M.white));
    box(33.3, 43.2, 3.3, 3.75, 12.6, 15, M.tile);

    for (const [x0, x1] of [[43.5, 55.4], [58, 70.4]]) {
      for (const [y0, y1, out] of [[4.1, 5, 2.2], [7, 8.1, 1.5], [10, 11.3, 1.9]]) box(x0 - 0.2, x1 + 0.2, y0, y1, LAWN - out, 34, M.concrete);
      box(x0 - 0.2, x1 + 0.2, 5, 5.22, LAWN - 2.3, LAWN - 0.7, M.tile);
      box(x0, x1, 0, 10, LAWN + 0.05, 34, M.shade);
      for (const [y0, y1] of [[1.15, 4.1], [5, 7], [8.1, 10]]) {
        pane(x0, x1, y0, y1, LAWN, y0 > 4 ? M.glassHigh : M.glass, NORTH);
        every(x0, x1, 2, (x) => box(x - 0.06, x + 0.06, y0, y1, LAWN - 0.1, LAWN, M.steel));
      }
      box(x0, x1, 0, 1.15, 10.7, LAWN, M.brick);
      box(x0 - 0.05, x1 + 0.05, 1.15, 1.24, 10.62, 11.15, M.concrete);
      box(x0, x1, 1.15, 1.19, 11.1, LAWN, M.concrete);
      for (let x = x0 + 0.4; x < x1; x += 0.62) shrubs.push([x, 1.42 + rand() * 0.16, 10.95, 0.85, "hedge"]);
      for (const y of [1.7, 2.1]) box(x0, x1, y, y + 0.04, 11.4, 11.44, M.grey);
      every(x0, x1, 2, (x) => box(x - 0.025, x + 0.025, 1.19, 2.1, 11.4, 11.44, M.grey));
    }
    box(55.4, 58, 0, 12, LAWN + 0.4, 34, M.terracotta);
    for (let x = 55.6; x < 58; x += 0.36) box(x, x + 0.12, 5, 12, LAWN + 0.3, LAWN + 0.4, M.joint);
    for (let i = 0; i < 7; i += 1) box(55.4, 58, 0, 1.19 - i * 0.17, LAWN - 0.4 - i * 0.36, LAWN + 0.4, M.concrete);
    for (const x of [55.45, 57.95]) tube([[x, 0.95, 10.9], [x, 2.15, 13.3]], 0.03, M.grey, 2);
    box(43.4, 70.5, 11.3, 11.36, 14.5, 34, M.roof);
    for (const [x, z] of [[46, 22], [52, 27], [62, 21], [65, 28]]) box(x, x + 3, 11.3, 12.8, z, z + 2.4, M.unit);

    // Corner building past the lawn
    const corner = (out) => polygon([[82 - out, 23.4 - out * 0.4], [86.4 - out * 0.4, 19 - out], [128 + out, 19 - out], [128 + out, 40], [82 - out, 40]]);
    slab(corner(0), 0, 11.4, M.sandDark);
    for (const [y0, y1] of [[3.4, 4.9], [7, 8.4], [10.4, 11.8]]) slab(corner(0.45), y0, y1, M.concrete);
    slab(corner(-0.6), 11.8, 11.86, M.roof);
    for (let x = 88; x < 127; x += 4.4) {
      for (const y of [5.3, 8.8]) {
        for (const dx of [0, 1.5]) {
          box(x + dx - 0.06, x + dx + 1.16, y - 0.06, y + 1.26, 18.95, 19, M.white);
          pane(x + dx, x + dx + 1.1, y, y + 1.2, 18.94, M.glassHigh, NORTH);
        }
      }
    }
    pane(87, 127, 0.5, 2.7, 18.97, M.glass, NORTH);
    for (const [x0, x1, material] of [[87, 98, M.sage], [98, 112, M.white], [112, 127, M.blue]]) {
      box(x0, x1, 2.7, 3.4, 18.8, 19, material);
      box(x0, x1, 0, 0.5, 18.9, 19, material);
    }
    for (const [x, z] of [[92, 27], [104, 30], [116, 26]]) box(x, x + 3.4, 11.8, 13.2, z, z + 2.6, M.unit);

    // Two-storey shops west of the fountain
    box(-46, -24, 0, 8.2, -14, 22, M.pale);
    plane(35.4, 3, M.glass, -23.96, 1.8, 4, EAST);
    every(-13.6, 21.6, 3.2, (z) => box(-24, -23.8, 0, 3.4, z - 0.12, z + 0.12, M.shade));
    [M.orange, M.white, M.orange, M.white, M.blue].forEach((material, i) => box(-24, -21.6, 3.4, 4.15, -14 + i * 7.2, -6.8 + i * 7.2, material));
    plane(33, 2, M.glassHigh, -23.96, 6.1, 4, EAST);
    every(-12.5, 20.5, 2.36, (z) => box(-24, -23.88, 5.1, 7.1, z - 0.08, z + 0.08, M.shade));
    box(-46.3, -23.7, 8.2, 8.6, -14.3, 22.3, M.concrete);
    const pediment = add(thick(ring(0.01, 3.6, 0, 180), 0.5), M.concrete, -24.2, 8.1, 4);
    pediment.rotation.y = EAST;
    // Apartments beyond
    for (const [x, z, floors] of [[-34, 44, 7], [-6, 48, 6]]) {
      box(x, x + 20, 0, floors * 3, z, z + 13, M.pale);
      for (let f = 0; f < floors; f += 1) {
        pane(x + 1, x + 19, f * 3 + 0.4, f * 3 + 2.5, z - 0.03, M.glassHigh, NORTH);
        for (const dx of [1, 7.4, 13.8]) box(x + dx, x + dx + 5, f * 3 - 0.1, f * 3 + 0.95, z - 1.4, z, M.white);
      }
    }
  });

  await pause();

  // ---- Florence Street shops ------------------------------------------------------------------
  const shopfront = (x0, x1, door, frame = M.white) => {
    box(x0, door, 0, 0.35, SHOPS - 0.3, SHOPS, M.cream);
    box(door + 1, x1, 0, 0.35, SHOPS - 0.3, SHOPS, M.cream);
    pane(x0, x1, 0.05, 3.1, SHOPS - 0.2);
    every(x0, x1, 1.25, (x) => {
      if (x > door - 0.2 && x < door + 1.2) return;
      box(x - 0.035, x + 0.035, 0.35, 3.1, SHOPS - 0.21, SHOPS - 0.1, frame);
    });
    for (const y of [2.34, 3.04]) box(x0, x1, y, y + 0.06, SHOPS - 0.21, SHOPS - 0.1, frame);
    box(x0, door, 0.35, 0.41, SHOPS - 0.21, SHOPS - 0.06, frame);
    box(door + 1, x1, 0.35, 0.41, SHOPS - 0.21, SHOPS - 0.06, frame);
    for (const x of [door, door + 1]) box(x - 0.05, x + 0.05, 0, 3.1, SHOPS - 0.22, SHOPS - 0.07, frame);
    box(door, door + 1, 0.02, 0.2, SHOPS - 0.21, SHOPS - 0.12, frame);
    box(door + 0.8, door + 0.84, 0.8, 1.5, SHOPS - 0.14, SHOPS - 0.07, M.steel);
  };
  const pier = (x0, x1) => box(x0, x1, 0, 3.1, SHOPS - 0.3, SHOPS, M.cream);
  box(70, 80.3, 3.1, 8.4, SHOPS - 0.3, SHOPS, M.cream);
  box(83, 95, 3.1, 8.4, SHOPS - 0.3, SHOPS, M.cream);
  box(101, 134, 3.1, 8.4, SHOPS - 0.3, SHOPS, M.cream);
  // Ribbed screen, then the open corner shop
  box(70, 71.9, 0, 4.3, SHOPS - 0.3, SHOPS + 0.02, M.sandPale);
  for (let x = 70.08; x < 71.8; x += 0.2) box(x, x + 0.09, 0, 4.3, SHOPS, SHOPS + 0.07, M.sage);
  pier(71.9, 72.25);
  pier(74.9, 75.3);
  box(72.25, 74.9, 0, 3.1, SHOPS - 1.9, SHOPS - 1.8, M.tile);
  for (const x of [72.15, 74.9]) box(x, x + 0.1, 0, 3.1, SHOPS - 1.8, SHOPS - 0.3, M.shade);
  box(72.25, 74.9, 0, 0.02, SHOPS - 1.8, SHOPS, M.shade);
  box(72.5, 74.2, 0, 1, SHOPS - 1.2, SHOPS - 0.7, M.timber);
  box(72.6, 74.1, 1, 1.35, SHOPS - 1.1, SHOPS - 0.8, M.glow);
  box(72.25, 74.9, 2.5, 3.1, SHOPS - 0.2, SHOPS - 0.02, M.red);
  print(art.fascia, 2.6, 0.78, 73.58, 2.78, SHOPS + 0.02);
  shopfront(75.3, 80.05, 77.7);
  pier(80.05, 80.3);
  print(art.notices[0], 0.46, 0.64, 75.95, 1.2, SHOPS - 0.17);
  print(art.notices[1], 0.46, 0.64, 76.95, 1.3, SHOPS - 0.17);
  print(art.notices[3], 0.46, 0.64, 79.4, 1.25, SHOPS - 0.17);
  pier(83, 83.4);
  shopfront(83.4, 87.4, 86.1);
  print(art.notices[2], 0.46, 0.64, 84.05, 1.35, SHOPS - 0.17);
  pier(87.4, 87.8);
  shopfront(87.8, 94.6, 88.9, M.metal);
  pier(94.6, 95);
  // Greengrocer just past the archway
  pier(101, 101.7);
  box(101.7, 106, 0, 3.1, SHOPS - 1.9, SHOPS - 1.8, M.pale);
  box(101.6, 101.7, 0, 3.1, SHOPS - 1.8, SHOPS - 0.3, M.pale);
  box(106, 106.1, 0, 3.1, SHOPS - 1.8, SHOPS - 0.3, M.pale);
  box(101.9, 105.8, 0, 0.62, SHOPS - 0.8, SHOPS - 0.3, M.timber);
  box(101.9, 105.8, 0, 1, SHOPS - 1.35, SHOPS - 0.8, M.timber);
  box(101.9, 105.8, 0, 1.38, SHOPS - 1.8, SHOPS - 1.35, M.timber);
  every(101.7, 106, 0.36, (x) => box(x - 0.03, x + 0.03, 0.12, 0.92, SHOPS + 0.02, SHOPS + 0.06, M.white));
  for (const y of [0.12, 0.88]) box(101.7, 106, y, y + 0.06, SHOPS + 0.01, SHOPS + 0.07, M.white);
  const fruit = [];
  [[0.62, -0.55, 0], [1, -1.08, 1], [1.38, -1.58, 2]].forEach(([y, z, row]) => {
    for (let x = 102; x < 105.75; x += 0.155) {
      for (const dz of [-0.1, 0.07]) fruit.push([x, y + 0.06, SHOPS + z + dz, ["#e2872b", "#6f9f3a", "#d8b62f", "#c33d2b", "#8bb34a"][(Math.floor((x - 102) / 0.62) + row * 2) % 5]]);
    }
  });
  const produce = new T.InstancedMesh(new T.IcosahedronGeometry(0.075, 1), lambert("#ffffff"), fruit.length);
  const spot = new T.Object3D();
  const tint = new T.Color();
  fruit.forEach(([x, y, z, color], i) => {
    spot.position.set(x, y, z);
    spot.updateMatrix();
    produce.setMatrixAt(i, spot.matrix);
    produce.setColorAt(i, tint.set(color));
  });
  produce.frustumCulled = false;
  scene.add(produce);
  pier(106, 106.6);
  for (const [x0, x1, door] of [[106.6, 112.6, 109.2], [113.1, 119.6, 114.4], [120.1, 126.6, 123], [127.1, 133.5, 128.4]]) {
    shopfront(x0, x1, door);
    pier(x1, x1 + 0.5);
  }
  print(art.notices[0], 0.46, 0.64, 107.5, 1.3, SHOPS - 0.17);
  print(art.notices[3], 0.46, 0.64, 111.6, 1.3, SHOPS - 0.17);

  // Upper floor: a long band of windows, then a set-back clerestory
  for (const [x0, x1] of [[71, 94.4], [101.8, 133.4]]) {
    pane(x0, x1, 5.3, 7.1, SHOPS + 0.03, M.glassHigh);
    for (const y of [5.2, 7.1]) box(x0 - 0.1, x1 + 0.1, y, y + 0.12, SHOPS, SHOPS + 0.17, M.white);
    every(x0, x1, 1.55, (x, i) => {
      box(x - 0.04, x + 0.04, 5.3, 7.1, SHOPS, SHOPS + 0.11, M.white);
      if (i % 3 === 1) pane(x, Math.min(x + 1.55, x1), 5.32, 5.85, SHOPS + 0.05, M.blue);
    });
  }
  box(69.8, 134.2, 8.4, 8.62, SHOPS - 0.5, SHOPS + 0.12, M.sandDark);
  box(70, 134, 8.4, 8.5, -30, SHOPS - 0.5, M.roof);
  box(69.8, 70.1, 0, 8.4, -30, SHOPS, M.cream);
  box(133.8, 134, 0, 8.4, -30, SHOPS, M.cream);
  box(70, 134, 0, 8.4, -30, -29.7, M.cream);
  box(74, 131, 8.5, 10.1, -26, -13, M.pale);
  pane(74.6, 130.4, 8.8, 9.8, -12.97, M.glassHigh);
  every(74.6, 130.4, 1.9, (x) => box(x - 0.05, x + 0.05, 8.8, 9.8, -13, -12.9, M.white));
  box(73.5, 131.5, 10.1, 10.24, -26.5, -12.3, M.metal);
  for (const [x, z] of [[80, -16], [92, -20], [108, -16], [122, -19]]) box(x, x + 3.2, 10.2, 11.3, z - 2.2, z, M.unit);

  // Yellow-based columns with a downpipe
  for (const x of [72.08, 82.72, 94.6, 101.4, 111]) {
    post(x, SHOPS + 0.14, 0.08, 0, 4, M.steel);
    box(x - 0.17, x + 0.17, 0, 1.15, SHOPS, SHOPS + 0.34, M.yellow);
    box(x - 0.13, x + 0.13, 3.9, 4.1, SHOPS, SHOPS + 0.3, M.steel);
  }
  // Glass awning on tapered steel arms, with round lights along the grey fascia
  const fin = thick(polygon([[0, -0.24], [0, 0.12], [3.3, 0.07], [3.3, 0.01]]), 0.06);
  fin.rotateY(-Math.PI / 2);
  for (const [x0, x1] of [[71, 95], [101.5, 133]]) {
    const awning = add(new T.PlaneGeometry(x1 - x0, 3.4), M.pane, (x0 + x1) / 2, 4.66, SHOPS + 1.72, false);
    awning.rotation.x = -Math.PI / 2 - 0.16;
    box(x0, x1, 4.08, 4.42, SHOPS, SHOPS + 0.34, M.steel);
    box(x0, x1, 4.9, 4.97, SHOPS + 3.36, SHOPS + 3.42, M.shade);
    every(x0, x1, 1.6, (x, i) => {
      add(fin.clone(), M.grey, x + 0.03, 4.34, SHOPS + 0.06).rotation.x = -0.16;
      if (i % 2) lamp(x + 0.8, 4.07, SHOPS + 0.18, 0.12);
    });
  }
  // Hanging signs, in the order they are passed
  const hang = (x, image) => {
    box(x - 0.045, x + 0.045, 2.77, 3.25, SHOPS + 0.35, SHOPS + 2.55, M.dark);
    print(image, 2.1, 0.41, x - 0.055, 3.01, SHOPS + 1.45, WEST);
    print(image, 2.1, 0.41, x + 0.055, 3.01, SHOPS + 1.45, EAST);
    box(x - 0.04, x + 0.04, 3.32, 3.4, SHOPS, SHOPS + 2.6, M.dark);
    for (const z of [0.5, 2.4]) box(x - 0.015, x + 0.015, 3.24, 3.33, SHOPS + z - 0.015, SHOPS + z + 0.015, M.dark);
  };
  [[72.5, art.corner], [75.5, art.bazaar], [78.7, art.bazaar], [83.2, art.optical], [88, art.cafeLight],
    [91.4, art.cafeDark], [106, art.blank], [111, art.yellow], [113.4, art.yellow], [120, art.blank]].forEach(([x, image]) => hang(x, image));
  print(art.smoking, 0.34, 0.52, 95.75, 1.95, SHOPS + 0.012);

  // Café seating on the street, behind a planter and a railing
  box(83.9, 87.7, 0, 0.92, -2.98, -2.38, M.shade);
  box(83.8, 87.8, 0.92, 0.99, -3.05, -2.31, M.grey);
  for (let x = 84.2; x < 87.6; x += 0.42) shrubs.push([x, 1.12 + rand() * 0.12, -2.68, 0.6, "hedge"]);
  every(88, 100, 0.24, (x) => box(x - 0.012, x + 0.012, 0.1, 1, -2.92, -2.89, M.dark));
  every(88, 100, 2, (x) => box(x - 0.045, x + 0.045, 0, 1.08, -2.95, -2.86, M.tile));
  for (const y of [0.12, 1]) box(88, 100, y, y + 0.05, -2.93, -2.88, M.dark);
  for (const x of [87.2, 92.3, 97.4]) {
    tent(x, -0.35, 4.6, M.tile, 2.75);
    table(x - 1.1, -1.3);
    table(x + 1.1, 0.6);
  }
  const flags = [M.yellow, M.orange, M.tile, M.white];
  every(85, 99.6, 0.3, (x, i) => box(x - 0.07, x + 0.07, 2.3 - (i % 2) * 0.05, 2.55, -2.72, -2.7, flags[i % 4], false));
  const easel = (x, z, turn, image, w, h) => place(x, z, turn, () => {
    for (const side of [-1, 1]) {
      const leaf = box(-w / 2 - 0.03, w / 2 + 0.03, -h / 2 - 0.03, h / 2 + 0.03, -0.015, 0.015, M.dark);
      leaf.position.set(0, h / 2 + 0.05, side * 0.2);
      leaf.rotation.x = side * -0.2;
      const paper = print(image, w, h, 0, h / 2 + 0.05, side * 0.222, side < 0 ? Math.PI : 0);
      paper.rotation.set(-0.2, side < 0 ? Math.PI : 0, 0, "YXZ");
    }
  });
  easel(74.3, -6.9, WEST, art.board, 0.6, 0.85);
  easel(88.4, -3.3, WEST, art.menu, 0.7, 1.2);

  await pause();

  // ---- Street furniture ---------------------------------------------------------------------
  // Slatted bench, facing south until turned
  const bench = (x, z, turn) => place(x, z, turn, () => {
    for (let i = 0; i < 5; i += 1) box(-0.95, 0.95, 0.44, 0.475, -0.2 + i * 0.09, -0.13 + i * 0.09, M.white);
    for (let i = 0; i < 4; i += 1) box(-0.95, 0.95, 0.56 + i * 0.095, 0.63 + i * 0.095, -0.27 - i * 0.022, -0.24 - i * 0.022, M.white);
    for (const side of [-0.78, 0.78]) {
      box(side - 0.03, side + 0.03, 0.4, 0.44, -0.24, 0.24, M.dark);
      box(side - 0.03, side + 0.03, 0.4, 0.94, -0.33, -0.28, M.dark);
      box(side - 0.03, side + 0.03, 0.62, 0.66, -0.28, 0.2, M.dark);
      for (const dz of [-0.24, 0.2]) box(side - 0.03, side + 0.03, 0, 0.62, dz - 0.02, dz + 0.02, M.dark);
    }
  });
  [[40.4, -4.7, 0], [47, -4.9, 0], [59.6, -4.8, 0], [65.4, -6.2, 0.7], [37.4, 5.9, NORTH], [45, 5.8, NORTH],
    [52.4, 6, NORTH], [62.4, 5.9, NORTH]].forEach(([x, z, turn]) => bench(x, z, turn));
  // Tall street light with a banner either side
  const streetLight = (x, z, turn, image) => place(x, z, turn, () => {
    post(0, 0, 0.085, 0, 7.2, M.grey, 0.06);
    box(-0.05, 1.5, 7, 7.07, -0.04, 0.04, M.grey);
    box(1.1, 1.8, 6.93, 7.05, -0.17, 0.17, M.shade);
    lamp(1.45, 6.92, 0, 0.13);
    if (!image) return;
    for (const y of [3.5, 6.3]) box(0, 1, y, y + 0.04, -0.02, 0.02, M.grey);
    print(image, 0.92, 2.7, 0.55, 4.92, 0.012);
    print(image, 0.92, 2.7, 0.55, 4.92, -0.012, Math.PI);
  });
  streetLight(51.6, -4.6, WEST, art.plum);
  streetLight(67, 7.6, EAST, art.green);
  streetLight(35.4, 7.4, EAST, art.gold);
  streetLight(100.8, -2.1, EAST);
  streetLight(116, -2.1, EAST);
  streetLight(131, -2.1, EAST);
  // Lower path light, junction box and sign post beside the parked van
  post(83.1, -2.75, 0.06, 0, 3.3, M.grey);
  box(82.94, 83.26, 3.18, 3.32, -3.5, -2.7, M.grey);
  box(81.6, 82.6, 0, 1.25, -2.75, -2.2, M.steel);
  box(81.55, 82.65, 1.25, 1.3, -2.8, -2.15, M.shade);
  post(79.2, -2.15, 0.035, 0, 2.9, M.grey);
  box(79.18, 79.22, 2, 2.8, -2.42, -1.88, M.white);
  const bin = (x, z, turn) => place(x, z, turn, () => {
    box(-0.4, 0.4, 0, 1.15, -0.33, 0.33, M.shade);
    box(-0.31, 0.31, 0.16, 0.86, 0.33, 0.35, M.tile);
    box(-0.44, 0.44, 1.36, 1.42, -0.37, 0.37, M.grey);
    for (const x of [-0.38, 0.38]) box(x - 0.03, x + 0.03, 1.15, 1.36, -0.3, 0.3, M.grey);
  });
  bin(66.2, 7.1, WEST);
  bin(36.4, 8.1, EAST);
  // Green pillar at the end of the lawn
  place(69.4, 1.6, WEST, () => {
    box(-0.5, 0.5, 0, 2.25, -0.17, 0.17, M.sage);
    for (let y = 1.25; y < 2.1; y += 0.14) box(-0.42, 0.42, y, y + 0.05, 0.17, 0.185, M.shade);
    box(-0.32, 0.32, 0.3, 0.42, 0.17, 0.185, M.shade);
  });
  for (const x of [63.4, 64]) tube([[x, 0, -8.7], [x, 0.78, -8.6], [x, 0.78, -8], [x, 0, -7.9]], 0.03, M.steel, 24);

  // Cars: a side view pushed out to the car's width, nose to the west
  const car = (x, z, paint, van) => {
    const length = van ? 4.8 : 4.2;
    const width = van ? 1.78 : 1.72;
    const body = van
      ? [[0, 0.4], [0, 1.02], [0.34, 1.16], [1, 1.92], [1.3, 2], [4.62, 2], [4.8, 1.82], [4.8, 0.4]]
      : [[0, 0.36], [0, 0.78], [0.28, 0.92], [1.1, 1.02], [1.8, 1.45], [3.1, 1.48], [3.92, 1.06], [4.2, 0.96], [4.2, 0.36]];
    const glass = van
      ? [[0.37, 1.2], [0.99, 1.86], [2.1, 1.86], [2.1, 1.2]]
      : [[1.17, 1.05], [1.82, 1.42], [3.06, 1.44], [3.72, 1.08]];
    add(thick(polygon(body), width), paint, x, 0, z - width / 2);
    add(thick(polygon(glass), width + 0.02), M.shade, x - 0.012, 0.012, z - width / 2 - 0.01);
    for (const dx of van ? [0.95, 3.85] : [0.8, 3.35]) {
      for (const side of [-1, 1]) {
        const tyre = add(new T.CylinderGeometry(0.33, 0.33, 0.2, 18), M.dark, x + dx, 0.33, z + side * (width / 2 - 0.06));
        const hub = add(new T.CylinderGeometry(0.19, 0.19, 0.22, 10), M.grey, x + dx, 0.33, z + side * (width / 2 - 0.06));
        tyre.rotation.x = hub.rotation.x = Math.PI / 2;
      }
    }
    const nose = van ? 0.86 : 0.68;
    for (const side of [-0.62, 0.62]) {
      box(x - 0.02, x + 0.1, nose - 0.08, nose + 0.08, z + side - 0.17, z + side + 0.17, M.white);
      box(x + length - 0.05, x + length + 0.02, nose - 0.05, nose + 0.14, z + side - 0.12, z + side + 0.12, M.red);
    }
    box(x - 0.03, x + 0.02, 0.44, 0.56, z - 0.2, z + 0.2, M.yellow);
  };
  const paints = ["#f4f5f5", "#2f4560", "#b7bcc0", "#8f2d2d", "#4a4f54", "#dfe3e6", "#5c7382"].map((color) => lambert(color));
  [[73.9, -0.85, 0, true], [79.6, -0.85, 1], [102, -0.75, 2], [107.3, -0.75, 4], [112.8, -0.75, 0, true], [118.4, -0.75, 3],
    [124, -0.75, 6], [86, 7.3, 5], [92, 7.3, 3], [103, 7.3, 1], [109, 7.3, 2], [120, 7.3, 0]].forEach(([x, z, i, van]) => car(x, z, paints[i], van));

  await pause();

  // ---- Trees and planting ---------------------------------------------------------------------
  const leafy = canvasTexture(1024, 1024, (c, w, h) => {
    c.fillStyle = "rgba(104,134,58,.1)";
    c.fillRect(0, 0, w, h);
    // Sprays of leaves with sky between them
    for (let i = 0; i < 150; i += 1) {
      const r = Math.sqrt(rand()) * w * 0.4;
      const a = rand() * Math.PI * 2;
      const x = w / 2 + Math.cos(a) * r;
      const y = h / 2 + Math.sin(a) * r;
      const shade = rand();
      for (let k = 0; k < 9; k += 1) {
        const size = 15 + rand() * 17;
        c.save();
        c.translate(x + (rand() - 0.5) * 104, y + (rand() - 0.5) * 104);
        c.rotate(rand() * 7);
        c.fillStyle = `hsl(${72 + rand() * 20 + shade * 8},${36 + rand() * 16}%,${27 + shade * 16 + rand() * 15}%)`;
        c.beginPath();
        for (let j = 0; j < 10; j += 1) {
          const reach = j % 2 ? size * 0.52 : size;
          c.lineTo(Math.cos((j * Math.PI) / 5) * reach, Math.sin((j * Math.PI) / 5) * reach);
        }
        c.fill();
        c.restore();
      }
    }
  });
  // Three crossed cards per clump, double-sided by hand so the light falls the same way on both sides
  const cards = [[0, 0], [1.25, 0.5], [-1.25, -0.4]].flatMap(([turn, lean]) =>
    [0, Math.PI].map((side) => {
      const card = new T.PlaneGeometry(1, 1).toNonIndexed();
      card.rotateY(side);
      card.rotateX(lean);
      card.rotateY(turn);
      const { position, normal } = card.attributes;
      for (let i = 0; i < position.count; i += 1) {
        const out = new T.Vector3(position.getX(i) * 0.8, position.getY(i) * 0.8, 0.75).normalize();
        normal.setXYZ(i, out.x, out.y, out.z);
      }
      return card;
    })
  );
  const trees = [];
  for (const [x, z, s] of [[37.6, -6.4, 1], [44, -6.9, 1.1], [50.4, -6.6, 0.95], [56.6, -7, 1.1], [62.6, -6.6, 1],
    [40, 7, 1.05], [48.6, 7.3, 1], [57.4, 7.1, 1.1], [64.4, 6.4, 0.95], [70, -1.9, 0.9], [77.4, 5.6, 1.15],
    [84.6, 1.4, 0.7], [102.2, 11.2, 1], [92, 11.4, 1.1], [83, 12.4, 0.9], [112, 11, 1.05], [122, 11.4, 1], [131, 11, 1.1],
    [105.6, -2.6, 0.8], [115, -2.5, 0.85], [122.4, -2.5, 0.8], [129, -2.4, 0.85],
    [-14, -22, 1], [-19, -14, 0.9], [-17, 24, 1], [-6, 27, 1.05], [6, 28, 0.95]]) trees.push([x, z, s, 34]);
  for (let i = 0; i < 22; i += 1) trees.push([149 + rand() * 26, -34 + rand() * 80, 1.1 + rand() * 0.5, 18]);
  for (const [x, z] of [[37.6, -6.4], [44, -6.9], [50.4, -6.6], [56.6, -7], [62.6, -6.6], [40, 7], [48.6, 7.3], [57.4, 7.1], [64.4, 6.4], [70, -1.9]]) {
    flat(2.1, 2.1, M.white, x, 0.05, z);
    flat(1.94, 1.94, M.soil, x, 0.06, z);
  }
  // Raised bed around the big tree where the road starts
  curve(2.5, 2.75, 0, 360, 0, 0.3, M.brick).position.set(77.4, 0, 5.6);
  const bed = add(new T.CircleGeometry(2.5, 24), M.soil, 77.4, 0.25, 5.6, false);
  bed.rotation.x = -Math.PI / 2;
  for (let i = 0; i < 30; i += 1) {
    const a = i * 2.4;
    const r = 0.5 + 1.8 * Math.sqrt(i / 30);
    shrubs.push([77.4 + Math.cos(a) * r, 0.5 + rand() * 0.2, 5.6 + Math.sin(a) * r, 0.95, "hedge"]);
  }

  const limb = (from, to, r0, r1) => {
    const a = new T.Vector3(...from);
    const b = new T.Vector3(...to);
    const aim = new T.Object3D();
    aim.position.copy(a);
    aim.lookAt(b);
    aim.updateMatrix();
    const geometry = new T.CylinderGeometry(r1, r0, a.distanceTo(b), 7, 1).toNonIndexed();
    geometry.rotateX(Math.PI / 2);
    geometry.translate(0, 0, a.distanceTo(b) / 2);
    return geometry.applyMatrix4(aim.matrix);
  };
  const trunk = fuse([
    limb([0, 0, 0], [0.05, 3.3, 0.05], 0.22, 0.15),
    limb([0.05, 3.2, 0.05], [1.3, 5.7, 0.5], 0.11, 0.05),
    limb([0.05, 3.1, 0.05], [-1.2, 5.5, 0.7], 0.11, 0.05),
    limb([0.05, 3.25, 0.05], [0.2, 6.3, -1.1], 0.12, 0.05),
    limb([0.02, 2.5, 0.02], [-0.8, 4.6, -1.3], 0.08, 0.04),
  ]);
  const trunks = new T.InstancedMesh(trunk, M.trunk, trees.length);
  const clumps = trees.reduce((sum, tree) => sum + tree[3], 0) + shrubs.length;
  const leaves = new T.InstancedMesh(
    fuse(cards), lambert("#ffffff", { map: leafy, alphaTest: 0.5, alphaToCoverage: true }), clumps
  );
  let next = 0;
  const clump = (x, y, z, size, out, color) => {
    spot.position.set(x, y, z);
    spot.scale.setScalar(size);
    spot.rotation.set(0, 0, 0);
    spot.lookAt(x + out[0], y + out[1], z + out[2]);
    spot.rotateZ(rand() * 7);
    spot.updateMatrix();
    leaves.setMatrixAt(next, spot.matrix);
    leaves.setColorAt(next, color);
    next += 1;
  };
  trees.forEach(([x, z, s, count], i) => {
    spot.position.set(x, 0, z);
    spot.scale.setScalar(s);
    spot.rotation.set(0, rand() * 7, 0);
    spot.updateMatrix();
    trunks.setMatrixAt(i, spot.matrix);
    const warm = 0.92 + rand() * 0.16;
    const size = count > 20 ? 2.3 : 3.2;
    for (let k = 0; k < count; k += 1) {
      // Spread evenly over a rounded crown
      const y = 1 - (1.45 * (k + 0.5)) / count;
      const r = Math.sqrt(Math.max(0, 1 - y * y));
      const a = k * 2.4 + rand() * 0.5;
      const reach = 0.72 + rand() * 0.34;
      const out = [Math.cos(a) * r, y * 0.9 + 0.25, Math.sin(a) * r];
      const light = 0.88 + rand() * 0.24;
      clump(
        x + out[0] * 2.5 * reach * s, (6.2 + y * 2.3 * reach) * s, z + out[2] * 2.5 * reach * s,
        size * s * (0.85 + rand() * 0.35), out, tint.setRGB(light * warm, light, light * 0.9)
      );
    }
  });
  for (const [x, y, z, size, kind] of shrubs) {
    const light = 0.75 + rand() * 0.3;
    clump(x, y, z, size, [rand() - 0.5, 0.9, rand() - 0.5],
      kind === "autumn" ? tint.setRGB(2.1 * light, 1.05 * light, 0.5 * light) : tint.setRGB(0.72 * light, 0.86 * light, 0.75 * light));
  }
  for (const mesh of [trunks, leaves]) {
    mesh.castShadow = mesh.receiveShadow = true;
    mesh.frustumCulled = false;
    scene.add(mesh);
  }
  // Strings of round lights between the trees on the lawn
  const bulbs = [];
  [[37.6, -6.4, 40, 7], [44, -6.9, 48.6, 7.3], [50.4, -6.6, 57.4, 7.1], [56.6, -7, 64.4, 6.4]].forEach(([x0, z0, x1, z1]) => {
    const cable = [];
    for (let i = 0; i <= 12; i += 1) {
      const t = i / 12;
      const p = [x0 + (x1 - x0) * t, 5.6 - Math.sin(t * Math.PI) * 0.9, z0 + (z1 - z0) * t];
      cable.push(p);
      if (i % 12) bulbs.push(p);
    }
    tube(cable, 0.012, M.dark, 24).castShadow = false;
  });
  const lights = new T.InstancedMesh(new T.IcosahedronGeometry(0.085, 1), M.light, bulbs.length);
  bulbs.forEach(([x, y, z], i) => {
    spot.position.set(x, y - 0.09, z);
    spot.rotation.set(0, 0, 0);
    spot.scale.setScalar(1);
    spot.updateMatrix();
    lights.setMatrixAt(i, spot.matrix);
  });
  lights.frustumCulled = false;
  scene.add(lights);

  await pause();

  // ---- Neighbouring blocks, kept plain so the route stands out ----------------------------------
  const windows = lambert("#ffffff", {
    map: canvasTexture(256, 256, (c) => {
      c.fillStyle = "#f3eee4";
      c.fillRect(0, 0, 256, 256);
      c.fillStyle = "#8fa2ad";
      for (let x = 0; x < 6; x += 1) for (let y = 0; y < 4; y += 1) c.fillRect(14 + x * 40, 24 + y * 58, 24, 30);
    }),
  });
  const block = new T.BoxGeometry(1, 1, 1);
  block.translate(0, 0.5, 0);
  for (let i = 8; i < 12; i += 1) block.attributes.uv.setXY(i, 0.01, 0.99); // plain roof
  const north = [];
  const south = [];
  for (let x = -122; x < 222; x += 19) {
    for (let z = -146; z < 146; z += 19) {
      const clear = (x > -70 && x < 150 && z > -84 && z < 74) || Math.abs(z + 77) < 13 || Math.abs(z - 66) < 13 || Math.abs(x - 142) < 13 || Math.abs(x + 61) < 13;
      if (clear || (x > 140 && Math.abs(z - 3) < 14) || rand() < 0.14) continue;
      (z > 0 ? south : north).push([x + rand() * 4, z + rand() * 4, 10 + rand() * 6, 9 + rand() * 6, 4 + rand() * 9]);
    }
  }
  for (const [list, group] of [[north, scene], [south, front]]) {
    const mesh = new T.InstancedMesh(block, windows, list.length);
    list.forEach(([x, z, w, d, h], i) => {
      spot.position.set(x, -0.1, z);
      spot.rotation.set(0, 0, 0);
      spot.scale.set(w, h, d);
      spot.updateMatrix();
      mesh.setMatrixAt(i, spot.matrix);
      mesh.setColorAt(i, tint.setHSL(0.08 + rand() * 0.03, 0.12 + rand() * 0.2, 0.78 + rand() * 0.14));
    });
    mesh.frustumCulled = false;
    group.add(mesh);
  }
}
