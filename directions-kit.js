// Shared tools for the 3D directions model: drawn textures, materials and simple building blocks.
// Units are metres: x runs east along Florence Street, z runs south, y is up.
import * as T from "/assets/vendor/three-0.188.min.js";

function random(seed) {
  let s = seed;
  return () => {
    s = (s * 16807) % 2147483647;
    return s / 2147483647;
  };
}

// Let the page breathe between heavy steps, so scrolling stays smooth while the model is built.
export const pause = () => new Promise((resolve) => setTimeout(resolve));

export function createKit(scene) {
  const rand = random(11);

  // ---- Drawn textures ---------------------------------------------------------
  const canvasTexture = (w, h, draw, repeat) => {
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
  };
  const pick = (list) => list[Math.floor(rand() * list.length)];

  // Rendered walls: faint blotches, tinted by the material colour.
  const weathered = canvasTexture(512, 512, (c, w, h) => {
    c.fillStyle = "#f5f3ef";
    c.fillRect(0, 0, w, h);
    for (let i = 0; i < 70; i += 1) {
      const r = 24 + rand() * 70;
      const x = rand() * w;
      const y = rand() * h;
      for (const dx of [-w, 0, w]) {
        for (const dy of [-h, 0, h]) {
          const g = c.createRadialGradient(x + dx, y + dy, 0, x + dx, y + dy, r);
          g.addColorStop(0, "rgba(112,92,70,.04)");
          g.addColorStop(1, "rgba(112,92,70,0)");
          c.fillStyle = g;
          c.fillRect(x + dx - r, y + dy - r, r * 2, r * 2);
        }
      }
    }
  }, [1, 1]);
  const bricks = (colors, joint) => canvasTexture(256, 256, (c) => {
    c.fillStyle = joint;
    c.fillRect(0, 0, 256, 256);
    for (let row = 0; row < 8; row += 1) {
      const shift = (row % 2) * 32;
      for (let col = 0; col < 4; col += 1) {
        c.fillStyle = pick(colors);
        for (const wrap of [0, -256]) c.fillRect(col * 64 + shift + 1.5 + wrap, row * 32 + 1.5, 61, 29);
      }
    }
  }, [1, 1]);
  const herringbone = (colors, joint) => canvasTexture(256, 256, (c) => {
    c.fillStyle = joint;
    c.fillRect(0, 0, 256, 256);
    const wrap = (v) => ((v % 8) + 8) % 8;
    const lay = (x, y, w, h) => {
      c.fillStyle = colors[(wrap(x) * 7 + wrap(y) * 13 + w * 3) % colors.length];
      c.fillRect(x * 32 + 1.2, y * 32 + 1.2, w * 32 - 2.4, h * 32 - 2.4);
    };
    for (let n = -10; n < 20; n += 1) {
      for (let m = -8; m < 8; m += 1) {
        lay(n + 2 * m, n - 2 * m, 2, 1);
        lay(n + 2 * m + 2, n - 2 * m - 1, 1, 2);
      }
    }
  }, [1, 1]);
  // What the shop glass mirrors: sky above, trees and shade across the street below.
  const mirrored = canvasTexture(1024, 256, (c, w, h) => {
    const g = c.createLinearGradient(0, 0, 0, h);
    g.addColorStop(0, "#c3dcea");
    g.addColorStop(0.34, "#8fb3c6");
    g.addColorStop(0.6, "#58747f");
    g.addColorStop(1, "#33434b");
    c.fillStyle = g;
    c.fillRect(0, 0, w, h);
    for (let i = 0; i < 90; i += 1) {
      const x = rand() * w;
      const y = h * (0.34 + rand() * 0.36);
      const r = 12 + rand() * 40;
      for (const dx of [-w, 0, w]) {
        const p = c.createRadialGradient(x + dx, y, r * 0.2, x + dx, y, r);
        p.addColorStop(0, "rgba(58,88,66,.3)");
        p.addColorStop(1, "rgba(58,88,66,0)");
        c.fillStyle = p;
        c.fillRect(x + dx - r, y - r, r * 2, r * 2);
      }
    }
    c.fillStyle = "rgba(255,255,255,.09)";
    for (let i = 0; i < 9; i += 1) {
      const x = 80 + rand() * (w - 200);
      const wide = 10 + rand() * 46;
      c.beginPath();
      c.moveTo(x, 0);
      c.lineTo(x + wide, 0);
      c.lineTo(x + wide - 70, h);
      c.lineTo(x - 70, h);
      c.fill();
    }
  }, [1, 1]);
  const speckled = (base, flecks, count) => canvasTexture(256, 256, (c) => {
    c.fillStyle = base;
    c.fillRect(0, 0, 256, 256);
    for (let i = 0; i < count; i += 1) {
      c.fillStyle = pick(flecks);
      c.fillRect(rand() * 254, rand() * 253, 2, 3);
    }
  }, [1, 1]);

  // ---- Materials --------------------------------------------------------------
  const lambert = (color, extra) => new T.MeshLambertMaterial({ color, ...extra });
  // `size` is how many metres one copy of the texture covers; mergeStatic() lays it out.
  const tiled = (color, size, map, extra) => {
    const material = lambert(color, { map });
    Object.assign(material.userData, { tile: [size, size] }, extra);
    return material;
  };
  const indoor = (color, extra) =>
    new T.MeshLambertMaterial({
      color: new T.Color(color).multiplyScalar(0.6), emissive: color, emissiveIntensity: 0.27, ...extra,
    });
  const M = {
    cream: tiled("#e0cdab", 6, weathered),
    sand: tiled("#cdb089", 6, weathered),
    sandPale: tiled("#d9c09a", 6, weathered),
    sandDark: tiled("#a88d6b", 6, weathered),
    concrete: tiled("#c3b8a6", 5, weathered),
    pale: tiled("#dcd6ca", 7, weathered),
    terracotta: tiled("#cb8659", 6, weathered),
    brick: tiled("#ffffff", 1, bricks(["#8f5d49", "#855441", "#9b6a55", "#7d4f3f"], "#b3a294")),
    paving: tiled("#ffffff", 2, bricks(["#c3b2a4", "#b9a99c", "#cbbcae", "#bfafa3"], "#94887e")),
    footpath: tiled("#ffffff", 1.3, herringbone(["#8a8481", "#7d7774", "#95908c", "#837c79"], "#5f5a58")),
    redPaving: tiled("#ffffff", 1.3, herringbone(["#a78676", "#9c7b6c", "#b19182", "#a07f73"], "#84695d")),
    asphalt: tiled("#ffffff", 4, speckled("#777b7e", ["#7f8386", "#6f7376", "#84888a"], 2600)),
    turf: tiled("#ffffff", 3, speckled("#75a84c", ["#649a3d", "#87b85c", "#6da244"], 2800)),
    water: tiled("#ffffff", 5, speckled("#2b5266", ["#39677c", "#234657", "#4d7f92"], 900)),
    glass: tiled("#ffffff", 0, mirrored, { tile: [15, 4.4] }),
    glassHigh: tiled("#ffffff", 0, mirrored, { tile: [15, 12] }),
    curtain: tiled("#dcecf6", 0, mirrored, { tile: [15, 11], arc: 21 }),
    white: lambert("#f1f1ec"),
    grey: lambert("#b9bec2"),
    steel: lambert("#8d979e"),
    metal: lambert("#a3abb0"),
    dark: lambert("#2c3338"),
    shade: lambert("#3b4348"),
    joint: lambert("#8c7c68"),
    bronze: lambert("#4b4a47"),
    navy: lambert("#26384f"),
    roof: lambert("#c9cdcf"),
    unit: lambert("#b3b9bc"),
    timber: lambert("#93613a", { emissive: "#93613a", emissiveIntensity: 0.25 }),
    spandrel: lambert("#b7d3d3"),
    pane: lambert("#a9cbd8", { transparent: true, opacity: 0.4, side: T.DoubleSide }),
    sail: lambert("#f4f3ee", { side: T.DoubleSide, emissive: "#f4f3ee", emissiveIntensity: 0.2 }),
    stone: lambert("#dcc9a0"),
    tile: lambert("#6b5148"),
    band: lambert("#d9cfc4"),
    yellow: lambert("#efa12b"),
    orange: lambert("#e2692c"),
    blue: lambert("#3f8fc0"),
    red: lambert("#b8352f"),
    sage: lambert("#a9bf9a"),
    soil: lambert("#34322f"),
    trunk: lambert("#a3957f"),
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
    glow: new T.MeshBasicMaterial({ color: "#f6ead2" }),
  };

  // ---- Building blocks ----------------------------------------------------------
  let root = scene;
  // Everything made while `build` runs goes into `group` instead of the scene.
  const inside = (group, build) => {
    root = group;
    build();
    root = scene;
  };
  const up = new T.Vector3(0, 1, 0);
  // Build something around the origin, then set it down at a spot, turned as needed.
  const place = (x, z, turn, build) => {
    const first = root.children.length;
    build();
    for (const mesh of root.children.slice(first)) {
      mesh.position.applyAxisAngle(up, turn);
      mesh.position.x += x;
      mesh.position.z += z;
      mesh.rotateOnWorldAxis(up, turn);
    }
  };

  const add = (geometry, material, x = 0, y = 0, z = 0, shadow = true) => {
    const mesh = new T.Mesh(geometry, material);
    mesh.position.set(x, y, z);
    mesh.castShadow = shadow;
    mesh.receiveShadow = shadow;
    root.add(mesh);
    return mesh;
  };
  // Axis-aligned box from its two corners.
  const box = (x0, x1, y0, y1, z0, z1, material, shadow = true) =>
    add(
      new T.BoxGeometry(Math.abs(x1 - x0), Math.abs(y1 - y0), Math.abs(z1 - z0)),
      material, (x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2, shadow
    );
  const room = (...args) => box(...args, false);
  const post = (x, z, radius, y0, y1, material, top = radius) =>
    add(new T.CylinderGeometry(top, radius, y1 - y0, 12), material, x, (y0 + y1) / 2, z);
  const plane = (w, h, material, x, y, z, turn = 0) => {
    const mesh = add(new T.PlaneGeometry(w, h), material, x, y, z, false);
    mesh.rotation.y = turn;
    return mesh;
  };
  const flat = (w, d, material, x, y, z) => {
    const mesh = add(new T.PlaneGeometry(w, d), material, x, y, z, false);
    mesh.rotation.x = -Math.PI / 2;
    mesh.receiveShadow = true;
    return mesh;
  };
  const tube = (points, radius, material, segments = 40) =>
    add(
      new T.TubeGeometry(
        new T.CatmullRomCurve3(points.map((p) => new T.Vector3(...p))), segments, radius, 8
      ),
      material
    );
  const polygon = (points) => {
    const shape = new T.Shape();
    points.forEach(([x, y], i) => (i ? shape.lineTo(x, y) : shape.moveTo(x, y)));
    return shape;
  };
  const ring = (inner, outer, from, to) => {
    const shape = new T.Shape();
    const rad = Math.PI / 180;
    shape.absarc(0, 0, outer, from * rad, to * rad, false);
    shape.absarc(0, 0, inner, to * rad, from * rad, true);
    return shape;
  };
  const thick = (shape, depth) => new T.ExtrudeGeometry(shape, { depth, bevelEnabled: false, curveSegments: 40 });
  // Horizontal slab between two heights from a plan-view shape.
  const slab = (shape, y0, y1, material) => {
    const geometry = thick(shape, y1 - y0);
    geometry.rotateX(Math.PI / 2);
    return add(geometry, material, 0, y1, 0);
  };
  // Curved band between two radii and two angles (degrees, seen from above), built directly
  // because cutting it from a flat shape is far slower.
  const curve = (inner, outer, from, to, y0, y1, material) => {
    const position = [];
    const normal = [];
    const quad = (points, normals) => {
      for (const i of [0, 1, 2, 0, 2, 3]) {
        position.push(...points[i]);
        normal.push(...normals[i % normals.length]);
      }
    };
    const steps = Math.max(2, Math.round((to - from) / 3));
    const spoke = (i) => {
      const a = ((from + ((to - from) * i) / steps) * Math.PI) / 180;
      const [x, z] = [Math.cos(a), Math.sin(a)];
      return { x, z, at: (r, y) => [x * r, y, z * r] };
    };
    for (let i = 0; i < steps; i += 1) {
      const [a, b] = [spoke(i), spoke(i + 1)];
      quad([a.at(outer, y1), a.at(inner, y1), b.at(inner, y1), b.at(outer, y1)], [[0, 1, 0]]);
      quad([a.at(outer, y0), b.at(outer, y0), b.at(inner, y0), a.at(inner, y0)], [[0, -1, 0]]);
      const [na, nb] = [[a.x, 0, a.z], [b.x, 0, b.z]];
      quad([a.at(outer, y0), a.at(outer, y1), b.at(outer, y1), b.at(outer, y0)], [na, na, nb, nb]);
      const [ma, mb] = [[-a.x, 0, -a.z], [-b.x, 0, -b.z]];
      quad([a.at(inner, y0), b.at(inner, y0), b.at(inner, y1), a.at(inner, y1)], [ma, mb, mb, ma]);
    }
    if (to - from < 360) {
      const [a, b] = [spoke(0), spoke(steps)];
      quad([a.at(inner, y0), a.at(inner, y1), a.at(outer, y1), a.at(outer, y0)], [[a.z, 0, -a.x]]);
      quad([b.at(inner, y0), b.at(outer, y0), b.at(outer, y1), b.at(inner, y1)], [[-b.z, 0, b.x]]);
    }
    const geometry = new T.BufferGeometry();
    geometry.setAttribute("position", new T.Float32BufferAttribute(position, 3));
    geometry.setAttribute("normal", new T.Float32BufferAttribute(normal, 3));
    geometry.setAttribute("uv", new T.Float32BufferAttribute(new Float32Array((position.length / 3) * 2), 2));
    return add(geometry, material);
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

  return {
    scene, rand, M, canvasTexture, lambert, indoor, inside, place,
    add, box, room, post, plane, flat, tube, polygon, ring, thick, slab, curve, label,
  };
}

// One geometry from several (non-indexed) ones.
export function fuse(parts) {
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
  return merged;
}

// Spread a texture over a shape in metres, so bricks are the same size on every wall.
function layOut(geometry, { tile: [w, h], arc }) {
  const { position, normal, uv } = geometry.attributes;
  for (let i = 0; i < uv.count; i += 1) {
    const x = position.getX(i);
    const z = position.getZ(i);
    if (Math.abs(normal.getY(i)) > 0.7) {
      uv.setXY(i, x / w, -z / h);
    } else {
      const sideways = Math.abs(normal.getX(i)) > Math.abs(normal.getZ(i));
      uv.setXY(i, (arc ? Math.atan2(z, x) * arc : sideways ? z : x) / w, position.getY(i) / h);
    }
  }
}

// Fuse everything that shares a material, so the whole street takes a few dozen draw calls.
export function mergeStatic(root) {
  const groups = new Map();
  root.updateMatrixWorld(true);
  for (const mesh of [...root.children]) {
    if (!mesh.isMesh || mesh.isInstancedMesh || mesh.material.transparent) continue;
    const key = `${mesh.material.uuid}${mesh.castShadow}${mesh.receiveShadow}`;
    if (!groups.has(key)) groups.set(key, []);
    groups.get(key).push(mesh);
  }
  for (const meshes of groups.values()) {
    const { material, castShadow, receiveShadow } = meshes[0];
    if (meshes.length < 2 && !material.userData.tile) continue;
    const geometry = fuse(meshes.map((mesh) => {
      const part = mesh.geometry.index ? mesh.geometry.toNonIndexed() : mesh.geometry.clone();
      mesh.geometry.dispose();
      root.remove(mesh);
      return part.applyMatrix4(mesh.matrixWorld);
    }));
    if (material.userData.tile) layOut(geometry, material.userData);
    const mesh = new T.Mesh(geometry, material);
    Object.assign(mesh, { castShadow, receiveShadow });
    root.add(mesh);
  }
}
