// Interactive 3D walking route on the directions pages.
// The pictures are handled by directions-view.js and only load when they are about to be seen.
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

  let view = null;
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
    if (!view || busy) return;
    const pressed = document.activeElement;
    const from = current;
    busy = true;
    current = index;
    render();
    try {
      await move();
    } catch (error) {
      console.warn("This view could not be loaded", error);
      current = from;
    } finally {
      busy = false;
      render();
      // Browsers drop focus from a button that is disabled or hidden, so give it back for keyboard users.
      if (stage.parentElement.contains(pressed) && [document.body, pressed].includes(document.activeElement)) {
        (pressed.disabled || !pressed.offsetParent ? next : pressed).focus({ preventScroll: true });
      }
    }
  }

  function go(index) {
    const fromAbove = current === null;
    act(index, () => (fromAbove ? view.descend(index) : view.show(index)));
  }

  function forward() {
    if (current === null || current === last) return go(0);
    const index = current + 1;
    act(index, () => view.walk(index));
  }

  async function start() {
    try {
      const { createView } = await import("/directions-view.js");
      view = await createView(canvas, {
        onLayout: (spots) =>
          spots.forEach(({ x, y }, i) => {
            pins[i].style.transform = `translate(${x}px, ${y}px) translate(-50%, -50%)`;
          }),
        onState: (mode) => { stage.dataset.mode = mode; },
      });
    } catch (error) {
      // A failed download or an old browser: the written steps and the video still cover the route.
      console.warn("3D route unavailable", error);
      root.classList.remove("is-ready");
      return;
    }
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
  overview.addEventListener("click", () => act(null, () => view.overview()));

  // Drag to look around. Vertical swipes on a phone still scroll the page.
  let drag = null;
  canvas.addEventListener("pointerdown", (event) => {
    drag = { id: event.pointerId, x: event.clientX, y: event.clientY };
    canvas.setPointerCapture(event.pointerId);
  });
  canvas.addEventListener("pointermove", (event) => {
    if (!view || !drag || drag.id !== event.pointerId) return;
    view.look(event.clientX - drag.x, event.clientY - drag.y);
    drag.x = event.clientX;
    drag.y = event.clientY;
  });
  for (const type of ["pointerup", "pointercancel"]) {
    canvas.addEventListener(type, () => { drag = null; });
  }
  canvas.addEventListener("keydown", (event) => {
    const move = { ArrowLeft: [40, 0], ArrowRight: [-40, 0], ArrowUp: [0, 40], ArrowDown: [0, -40] }[event.key];
    if (!view || !move) return;
    event.preventDefault();
    view.look(...move);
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
