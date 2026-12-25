// Interactive 3D walking route on the directions pages.
// The model itself lives in directions-scene.js and only loads when it is about to be seen.
(() => {
  const root = document.querySelector("[data-route]");
  if (!root) return;

  const stage = root.querySelector("[data-route-stage]");
  const canvas = root.querySelector("canvas");
  const steps = [...root.querySelectorAll("[data-step]")];
  const pins = [...root.querySelectorAll("[data-pin]")];
  const count = root.querySelector("[data-route-count]");
  const title = root.querySelector("[data-route-title]");
  const text = root.querySelector("[data-route-text]");
  const overview = root.querySelector("[data-route-overview]");
  const prev = root.querySelector("[data-route-prev]");
  const next = root.querySelector("[data-route-next]");
  const intro = { title: title.textContent, text: text.textContent };
  const last = steps.length - 1;
  const reducedMotion = window.matchMedia("(prefers-reduced-motion: reduce)");
  const wait = (ms) => new Promise((resolve) => setTimeout(resolve, ms));

  let scene = null;
  let current = null; // null while looking from above
  let busy = false;

  function render() {
    const above = current === null;
    steps.forEach((step, i) => {
      if (i === current) step.setAttribute("aria-current", "step");
      else step.removeAttribute("aria-current");
    });
    count.textContent = above ? "" : `${current + 1} / ${steps.length}`;
    title.textContent = above ? intro.title : steps[current].querySelector("strong").textContent;
    text.textContent = above ? intro.text : steps[current].querySelector("span").textContent;
    overview.disabled = busy || above;
    prev.disabled = busy || above || current === 0;
    next.disabled = busy;
    next.textContent = above ? next.dataset.start : current === last ? next.dataset.restart : next.dataset.next;
  }

  async function act(index, move) {
    if (!scene || busy) return;
    const pressed = document.activeElement;
    busy = true;
    current = index;
    render();
    try {
      await move();
    } finally {
      busy = false;
      render();
      // Browsers drop focus from a button that is disabled or hidden, so give it back for keyboard users.
      if (stage.parentElement.contains(pressed) && [document.body, pressed].includes(document.activeElement)) {
        (pressed.disabled || !pressed.offsetParent ? next : pressed).focus({ preventScroll: true });
      }
    }
  }

  // Blink to the new view, for jumps that would otherwise fly through walls.
  async function cut(change) {
    if (reducedMotion.matches) return change();
    stage.classList.add("is-cutting");
    await wait(180);
    change();
    stage.classList.remove("is-cutting");
  }

  function go(index) {
    const fromAbove = current === null;
    act(index, () =>
      fromAbove && index < scene.outdoor && !reducedMotion.matches
        ? scene.descend(index)
        : cut(() => scene.show(index))
    );
  }

  function forward() {
    if (current === null) return go(0);
    if (current === last) return go(0);
    const index = current + 1;
    act(index, () => (reducedMotion.matches ? cut(() => scene.show(index)) : scene.walk(index)));
  }

  function placePins(mode) {
    if (mode !== "overview") return;
    const spots = pins.map((pin, i) => scene.pin(i));
    pins.forEach((pin, i) => {
      let { x, y } = spots[i];
      if (i >= scene.outdoor) {
        // The indoor stops share one spot on the street, so stack them above the entrance.
        y -= (i - scene.outdoor + 1) * 38;
      } else if (pin.classList.contains("is-skip") && Math.hypot(x - spots[i - 1].x, y - spots[i - 1].y) < 42) {
        // On a phone the West Entrance sits too close to its neighbours; set its pin on the road.
        x += 24;
        y += 38;
      }
      pin.style.transform = `translate(${x}px, ${y}px) translate(-50%, -50%)`;
    });
  }

  async function start() {
    // Listen before building: the graphics can also be lost half way through.
    canvas.addEventListener("webglcontextlost", () => root.classList.remove("is-ready"));
    try {
      const { createScene } = await import("/directions-scene.js");
      scene = await createScene(canvas, {
        onFrame: (mode) => scene && placePins(mode),
        onState: (mode) => { stage.dataset.mode = mode; },
      });
    } catch (error) {
      // No WebGL or a failed download: the written steps and the video still cover the route.
      console.warn("3D route unavailable", error);
      root.classList.remove("is-ready");
      return;
    }
    stage.dataset.mode = "overview";
    new ResizeObserver(() => {
      if (stage.clientWidth) scene.resize(stage.clientWidth, stage.clientHeight);
    }).observe(stage);
    busy = false;
    stage.classList.remove("is-loading");
    render();
  }

  steps.forEach((step, i) =>
    step.addEventListener("click", () => {
      // The list sits below the model, so bring the model back into view on small screens.
      if (stage.getBoundingClientRect().top < 0) {
        stage.parentElement.scrollIntoView({ behavior: reducedMotion.matches ? "auto" : "smooth" });
      }
      go(i);
    })
  );
  pins.forEach((pin, i) => pin.addEventListener("click", () => go(i)));
  prev.addEventListener("click", () => go(current - 1));
  next.addEventListener("click", forward);
  overview.addEventListener("click", () => act(null, () => cut(() => scene.overview())));

  // Drag to look around. Vertical swipes on a phone still scroll the page.
  let drag = null;
  canvas.addEventListener("pointerdown", (event) => {
    drag = { id: event.pointerId, x: event.clientX, y: event.clientY };
    canvas.setPointerCapture(event.pointerId);
  });
  canvas.addEventListener("pointermove", (event) => {
    if (!scene || !drag || drag.id !== event.pointerId) return;
    scene.look(event.clientX - drag.x, event.clientY - drag.y);
    drag.x = event.clientX;
    drag.y = event.clientY;
  });
  for (const type of ["pointerup", "pointercancel"]) {
    canvas.addEventListener(type, () => { drag = null; });
  }
  canvas.addEventListener("keydown", (event) => {
    const move = { ArrowLeft: [40, 0], ArrowRight: [-40, 0], ArrowUp: [0, 40], ArrowDown: [0, -40] }[event.key];
    if (!scene || !move) return;
    event.preventDefault();
    scene.look(...move);
  });

  root.classList.add("is-ready");
  stage.classList.add("is-loading");
  busy = true;
  render();
  const observer = new IntersectionObserver(
    (entries) => {
      if (entries.some((entry) => entry.isIntersecting)) {
        observer.disconnect();
        start();
      }
    },
    { rootMargin: "300px" }
  );
  observer.observe(stage);
})();
