// The pictures behind the walking route: a model of the street seen from above, a photo at every stop
// that can be turned all the way round, and a short film for each walk in between. All of them were
// rendered beforehand from one 3D model of the street, so a phone only has to show them.
import { MAPS, AHEAD } from "/directions-map.js";

const DIR = "/assets/route/";
const TURN = Math.PI * 2;
const TALL = Math.tan((31 * Math.PI) / 180); // photos and films show 62 degrees from bottom to top
const WIDE = TALL * 1.5; // and are 3:2
const BAND = (62 * Math.PI) / 180; // the all-round pictures reach this far above and below the horizon

const clamp = (v, low, high) => Math.min(high, Math.max(low, v));
const wait = (ms) => new Promise((resolve) => setTimeout(resolve, ms));

function tween(ms, step) {
  return new Promise((resolve) => {
    let start;
    const tick = (now) => {
      start ??= now;
      const t = clamp((now - start) / ms, 0, 1);
      step(t * t * (3 - 2 * t));
      if (t < 1) requestAnimationFrame(tick);
      else resolve();
    };
    requestAnimationFrame(tick);
  });
}

// ---- Turning around in a photo ---------------------------------------------------------------

const VERTEX = `
attribute vec2 at;
varying vec2 spot;
void main() {
  spot = at;
  gl_Position = vec4(at, 0., 1.);
}`;

// The sharp photo where there is one, the all-round picture everywhere else.
const FRAGMENT = `
precision highp float;
varying vec2 spot;
uniform vec2 span;
uniform mat3 view, photoView;
uniform sampler2D photo, around;
void main() {
  vec3 way = view * vec3(spot * span, 1.);
  vec3 local = way * photoView;
  vec2 place = local.xy / max(local.z, .0001) / vec2(${WIDE.toFixed(6)}, ${TALL.toFixed(6)});
  float edge = local.z > 0. ? max(abs(place.x), abs(place.y)) : 9.;
  vec3 n = normalize(way);
  vec2 round = vec2(.5 + atan(n.z, n.x) / ${TURN.toFixed(6)}, .5 - asin(n.y) / ${(2 * BAND).toFixed(6)});
  vec3 color = texture2D(around, round).rgb;
  if (edge < 1.) color = mix(texture2D(photo, vec2(.5, -.5) * place + .5).rgb, color, smoothstep(.98, 1., edge));
  gl_FragColor = vec4(color, 1.);
}`;

function axes([yaw, pitch]) {
  const [cy, sy, cp, sp] = [Math.cos(yaw), Math.sin(yaw), Math.cos(pitch), Math.sin(pitch)];
  return new Float32Array([-sy, 0, cy, -sp * cy, cp, -sp * sy, cp * cy, sp, cp * sy]);
}

function createTurner(canvas) {
  const gl = canvas.getContext("webgl", { alpha: false, antialias: false });
  if (!gl) return null;
  const program = gl.createProgram();
  for (const [type, source] of [[gl.VERTEX_SHADER, VERTEX], [gl.FRAGMENT_SHADER, FRAGMENT]]) {
    const shader = gl.createShader(type);
    gl.shaderSource(shader, source);
    gl.compileShader(shader);
    gl.attachShader(program, shader);
  }
  gl.linkProgram(program);
  if (!gl.getProgramParameter(program, gl.LINK_STATUS)) return null;
  gl.useProgram(program);
  gl.bindBuffer(gl.ARRAY_BUFFER, gl.createBuffer());
  gl.bufferData(gl.ARRAY_BUFFER, new Float32Array([-1, -1, 3, -1, -1, 3]), gl.STATIC_DRAW);
  const at = gl.getAttribLocation(program, "at");
  gl.enableVertexAttribArray(at);
  gl.vertexAttribPointer(at, 2, gl.FLOAT, false, 0, 0);

  const input = (name) => gl.getUniformLocation(program, name);
  const [span, view, photoView] = ["span", "view", "photoView"].map(input);
  const picture = (name, unit) => {
    gl.activeTexture(gl.TEXTURE0 + unit);
    gl.bindTexture(gl.TEXTURE_2D, gl.createTexture());
    for (const side of [gl.TEXTURE_WRAP_S, gl.TEXTURE_WRAP_T]) {
      gl.texParameteri(gl.TEXTURE_2D, side, gl.CLAMP_TO_EDGE);
    }
    gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MIN_FILTER, gl.LINEAR);
    gl.uniform1i(input(name), unit);
    return (image) => {
      gl.activeTexture(gl.TEXTURE0 + unit);
      gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGB, gl.RGB, gl.UNSIGNED_BYTE, image);
    };
  };

  return {
    largest: gl.getParameter(gl.MAX_TEXTURE_SIZE),
    setPhoto: picture("photo", 0),
    setAround: picture("around", 1),
    setAhead: (ahead) => gl.uniformMatrix3fv(photoView, false, axes(ahead)),
    draw(direction, size) {
      gl.viewport(0, 0, canvas.width, canvas.height);
      gl.uniform2f(span, ...size);
      gl.uniformMatrix3fv(view, false, axes(direction));
      gl.drawArrays(gl.TRIANGLES, 0, 3);
    },
  };
}

// ---- The view --------------------------------------------------------------------------------

export async function createView(canvas, { onLayout, onState }) {
  const stage = canvas.parentElement;
  const calm = window.matchMedia("(prefers-reduced-motion: reduce)");
  const { saveData, effectiveType } = navigator.connection || {};
  const saving = Boolean(saveData || /2g/.test(effectiveType)); // no films on a slow or limited connection

  const add = (tag, name) => Object.assign(document.createElement(tag), { className: name });
  const photos = add("div", "route-photos");
  const film = Object.assign(add("video", "route-film"), { muted: true, playsInline: true });
  film.setAttribute("aria-hidden", "true");
  const map = add("div", "route-map");
  canvas.before(photos);
  canvas.after(film, map);

  let stop = null; // the stop on screen, or null while moving or looking from above
  let turner = createTurner(canvas);
  let ready = false; // the canvas holds the stop on screen, so it can be turned
  let sharp = false; // and its sharp all-round picture is loaded or on its way
  let frame = 0;
  let before = 0;
  let size = [WIDE, TALL]; // how much of the world fits in the view, as slopes from its middle
  let now = [0, 0]; // where the view looks
  let goal = [0, 0]; // where it is turning to

  // ---- Loading

  const kept = new Map();
  function picture(name) {
    if (!kept.has(name)) {
      const image = new Image();
      image.alt = "";
      image.src = `${DIR}${name}.webp`;
      const loaded = image.decode().then(() => image);
      loaded.catch(() => kept.delete(name));
      kept.set(name, loaded);
    }
    return kept.get(name);
  }

  const films = new Map();
  function walkFilm(from) {
    // Tall screens cut off the sides, so they get a square film that is quicker to load.
    const name = `walk-${from + 1}${stage.clientWidth <= stage.clientHeight ? "-square" : ""}`;
    if (!films.has(name)) {
      const loaded = fetch(`${DIR}${name}.mp4`).then(async (response) => {
        if (!response.ok) throw new Error(`${name}: ${response.status}`);
        return URL.createObjectURL(await response.blob());
      });
      loaded.catch(() => films.delete(name));
      films.set(name, loaded);
    }
    return films.get(name);
  }

  // Say that something is loading, but only if it takes long enough to notice.
  async function patiently(loading) {
    const timer = setTimeout(() => stage.classList.add("is-loading"), 400);
    try {
      return await loading;
    } finally {
      clearTimeout(timer);
      stage.classList.remove("is-loading");
    }
  }

  // ---- Looking around

  const draw = () => turner.draw(now, size);

  function setReady(value) {
    ready = value;
    stage.classList.toggle("can-turn", value);
  }

  function turn(time) {
    const part = 1 - Math.exp(-clamp(time - before, 1, 50) / 80);
    before = time;
    now = now.map((v, i) => v + (goal[i] - v) * part);
    const arrived = Math.abs(goal[0] - now[0]) + Math.abs(goal[1] - now[1]) < 0.0003;
    if (arrived) now = [...goal];
    draw();
    frame = arrived ? 0 : requestAnimationFrame(turn);
  }

  function look(dx, dy) {
    if (!ready) return;
    canvas.classList.add("is-on");
    const perPixel = (2.4 * size[1]) / stage.clientHeight;
    const limit = BAND - Math.atan(size[1]);
    goal = [goal[0] - dx * perPixel, clamp(goal[1] + dy * perPixel, -limit, limit)];
    if (!frame) {
      before = performance.now();
      frame = requestAnimationFrame(turn);
    }
    if (!sharp) sharpen(stop);
    stage.classList.add("is-turned");
  }

  // The first drag at a stop fetches the all-round picture in full size.
  async function sharpen(index) {
    sharp = true;
    try {
      const response = await fetch(`${DIR}around-${index + 1}.webp`);
      if (!response.ok) throw new Error(`around-${index + 1}: ${response.status}`);
      const image = await createImageBitmap(await response.blob());
      if (stop === index && ready && image.width <= turner.largest) {
        turner.setAround(image);
        draw();
      }
      image.close();
    } catch (error) {
      console.warn("All-round picture unavailable", error);
    }
  }

  // Settle at a stop: get ready to look around, then fetch what comes next. The next film is only
  // fetched early for those who are walking, not for those who jump from number to number.
  async function settle(index, walking = index === 0) {
    stop = index;
    onState("stop");
    const names = [`stop-${index + 1}`, `around-${index + 1}-small`];
    try {
      const [photo, around] = await Promise.all(names.map(picture));
      if (stop !== index) return;
      if (turner) {
        turner.setPhoto(photo);
        turner.setAround(around);
        turner.setAhead(AHEAD[index]);
        now = [...AHEAD[index]];
        goal = [...now];
        sharp = false;
        draw();
        setReady(true);
      }
    } catch (error) {
      console.warn("This stop cannot be turned", error);
    }
    if (index + 1 < AHEAD.length) {
      names.push(`stop-${index + 2}`);
      picture(names[2]).catch(() => {});
      if (walking && !calm.matches && !saving) walkFilm(index).catch(() => {});
    }
    for (const name of kept.keys()) if (!names.includes(name)) kept.delete(name);
  }

  // From here on nothing that was started for the old stop may touch the screen.
  function leave() {
    stop = null;
    setReady(false);
    cancelAnimationFrame(frame);
    frame = 0;
  }

  // Turn back to where the photo looks, then show the plain photo again.
  async function faceAhead() {
    const [index, turned, from] = [stop, ready, now];
    leave();
    if (!turned) return;
    const [yaw, pitch] = AHEAD[index];
    const to = [yaw + Math.round((from[0] - yaw) / TURN) * TURN, pitch];
    const far = Math.abs(to[0] - from[0]) + Math.abs(to[1] - from[1]);
    if (far > 0.001 && !calm.matches) {
      await tween(260 + 140 * far, (t) => {
        now = from.map((v, i) => v + (to[i] - v) * t);
        draw();
      });
    }
    canvas.classList.remove("is-on");
  }

  // ---- Changing pictures

  // Animate, put the page in its new state, and only then let go of the last frame.
  async function animate(element, frames, options, done) {
    const animation = element.animate(frames, { easing: "ease", fill: "both", ...options });
    await animation.finished;
    done?.();
    animation.cancel();
  }

  function place(photo) {
    photos.replaceChildren(photo);
    canvas.classList.remove("is-on");
  }

  async function show(index) {
    const photo = await patiently(picture(`stop-${index + 1}`));
    leave();
    onState("moving");
    if (calm.matches) {
      place(photo);
    } else {
      photos.append(photo);
      const [top, frames] = canvas.classList.contains("is-on")
        ? [canvas, [{ opacity: 1 }, { opacity: 0 }]]
        : [photo, [{ opacity: 0 }, { opacity: 1 }]];
      await animate(top, frames, { duration: 260 }, () => place(photo));
    }
    map.hidden = true;
    settle(index);
  }

  async function walk(index) {
    if (calm.matches || saving) return show(index);
    onState("moving");
    const photo = picture(`stop-${index + 1}`);
    photo.catch(() => {});
    const source = walkFilm(index - 1).catch(() => null);
    await faceAhead();
    const address = await patiently(Promise.race([source, wait(4000)]));
    if (!address || !(await play(address, photo))) return show(index);
    settle(index, true);
  }

  // Play a film over the stage and leave the next photo behind it. False if the browser will not play it.
  async function play(address, photo) {
    const over = new Promise((resolve) => (film.onended = resolve));
    try {
      film.src = address;
      await film.play();
      await Promise.race([new Promise((resolve) => film.requestVideoFrameCallback?.(resolve)), wait(300)]);
      film.classList.add("is-on");
      // A phone may pause the film when it goes to sleep, so do not wait for ever.
      await Promise.race([over, wait(film.duration * 1000 + 1500)]);
      place(await patiently(photo));
      await wait(30);
      film.classList.remove("is-on");
      await wait(220);
      return true;
    } catch (error) {
      console.warn("Film unavailable", error);
      film.classList.remove("is-on");
      return false;
    } finally {
      film.pause();
      film.removeAttribute("src");
      film.load();
    }
  }

  // ---- From above

  const [art, line] = [new Image(), document.createElementNS("http://www.w3.org/2000/svg", "svg")];
  art.alt = "";
  line.setAttribute("aria-hidden", "true");
  map.append(art, line);
  let drawn = null;
  let spots = []; // where each stop lies on the stage

  function layout() {
    const [width, height] = [stage.clientWidth, stage.clientHeight];
    if (!width || !height) return;
    const next = width / height > 1.5 ? MAPS.wide : MAPS.tall;
    if (next !== drawn) {
      drawn = next;
      art.src = `${DIR}${next.name}.webp`;
      line.setAttribute("viewBox", `0 0 ${next.size.join(" ")}`);
      line.innerHTML = `
        <path class="route-line-edge" d="${next.seen}"/>
        <path class="route-line is-hidden" d="${next.hidden}"/>
        <path class="route-line" d="${next.seen}"/>
        <path class="route-leads" d="${next.pins.map(([x, y, px, py]) => `M${x} ${y}L${px} ${py}`).join("")}"/>
        <path class="route-spots" d="${next.pins.map(([x, y]) => `M${x} ${y}h.01`).join("")}"/>`;
    }
    const scale = Math.min(width / next.size[0], height / next.size[1]);
    const onStage = (x, y) => ({
      x: width / 2 + (x - next.size[0] / 2) * scale,
      y: height / 2 + (y - next.size[1] / 2) * scale,
    });
    spots = next.pins.map(([x, y]) => onStage(x, y));

    const shape = width / height;
    size = shape < 1.5 ? [TALL * shape, TALL] : [WIDE, WIDE / shape];
    const density = clamp(window.devicePixelRatio, 1.5, 2);
    canvas.width = Math.round(width * density);
    canvas.height = Math.round(height * density);
    if (ready) draw();
    onLayout(next.pins.map(([, , x, y]) => onStage(x, y)));
  }

  // Dive from the map to a stop, or climb back up from it.
  function zoom(index, options, done) {
    const { x, y } = spots[index];
    const scale = 3.4;
    const [dx, dy] = [stage.clientWidth / 2 - x * scale, stage.clientHeight / 2 - y * scale];
    const close = `translate(${dx}px, ${dy}px) scale(${scale})`;
    const frames = [
      { transform: "none", opacity: 1 },
      { opacity: 1, offset: 0.55 },
      { transform: close, opacity: 0 },
    ];
    return animate(map, frames, { easing: "cubic-bezier(.5, 0, .9, .7)", ...options }, done);
  }

  async function descend(index) {
    if (calm.matches) return show(index);
    const photo = await patiently(picture(`stop-${index + 1}`));
    onState("moving");
    place(photo);
    animate(photo, [{ transform: "scale(1.2)" }, { transform: "none" }], { duration: 1100, easing: "ease-out" });
    await zoom(index, { duration: 1000 }, () => { map.hidden = true; });
    settle(index);
  }

  async function overview() {
    const from = stop;
    leave();
    onState("moving");
    map.hidden = false;
    if (from !== null && !calm.matches) await zoom(from, { duration: 800, direction: "reverse" });
    canvas.classList.remove("is-on");
    onState("overview");
  }

  canvas.addEventListener("webglcontextlost", (event) => {
    // The photo behind the canvas stays. Phones drop graphics when they are short of memory.
    event.preventDefault();
    turner = null;
    setReady(false);
    canvas.classList.remove("is-on");
  });
  canvas.addEventListener("webglcontextrestored", () => {
    turner = createTurner(canvas);
    if (stop !== null) settle(stop);
  });

  const drawnFirst = new Promise((resolve, reject) => Object.assign(art, { onload: resolve, onerror: reject }));
  new ResizeObserver(layout).observe(stage);
  layout();
  await drawnFirst;
  onState("overview");
  if (!saving) picture("stop-1").catch(() => {});
  return { show, walk, descend, overview, look };
}
