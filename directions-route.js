// Interactive walking route on the directions pages.
// Tap a stop to see the view from there; "next" plays the walk to the following stop.
(() => {
  const root = document.querySelector("[data-route]");
  if (!root) return;

  const video = root.querySelector("video");
  const steps = [...root.querySelectorAll("[data-time]")];
  const pins = [...root.querySelectorAll("[data-pin]")];
  const path = root.querySelector("[data-route-path]");
  const done = root.querySelector("[data-route-done]");
  const walker = root.querySelector("[data-route-walker]");
  const count = root.querySelector("[data-route-count]");
  const title = root.querySelector("[data-route-title]");
  const text = root.querySelector("[data-route-text]");
  const prev = root.querySelector("[data-route-prev]");
  const next = root.querySelector("[data-route-next]");
  const times = steps.map((step) => Number(step.dataset.time));
  const last = steps.length - 1;
  const reducedMotion = window.matchMedia("(prefers-reduced-motion: reduce)");
  const total = path.getTotalLength();
  const lengths = pins.map((pin) => lengthAt(Number(pin.dataset.x), Number(pin.dataset.y)));

  let current = 0;
  let target = null;
  let frame = 0;
  let ready = null;
  let request = 0;

  // Distance along the drawn path that is closest to a pin.
  function lengthAt(x, y) {
    let best = 0;
    let bestDistance = Infinity;
    for (let l = 0; l <= total; l += 2) {
      const point = path.getPointAtLength(l);
      const distance = Math.hypot(point.x - x, point.y - y);
      if (distance < bestDistance) {
        best = l;
        bestDistance = distance;
      }
    }
    return best;
  }

  // Jumping around needs a seekable file, so hold the whole (1 MB) clip in memory
  // rather than relying on the server supporting range requests.
  function load() {
    if (!ready) {
      ready = (async () => {
        try {
          const response = await fetch(video.currentSrc || video.querySelector("source").src);
          if (!response.ok) throw new Error(String(response.status));
          video.src = URL.createObjectURL(await response.blob());
        } catch {
          video.preload = "auto";
        }
        if (video.readyState < 2) {
          video.load();
          await new Promise((resolve) => {
            video.addEventListener("loadeddata", resolve, { once: true });
            video.addEventListener("error", resolve, { once: true });
          });
        }
      })();
    }
    return ready;
  }

  function moveWalker(length) {
    const point = path.getPointAtLength(length);
    // Face the way we have just been walking (or, at the start, the way ahead).
    const ahead = path.getPointAtLength(Math.max(4, length));
    const behind = path.getPointAtLength(Math.max(0, length - 4));
    const angle = (Math.atan2(ahead.y - behind.y, ahead.x - behind.x) * 180) / Math.PI;
    walker.setAttribute("transform", `translate(${point.x} ${point.y}) rotate(${angle})`);
    done.style.strokeDasharray = `${length} ${total}`;
  }

  function show(index) {
    current = index;
    steps.forEach((step, i) => {
      if (i === index) step.setAttribute("aria-current", "step");
      else step.removeAttribute("aria-current");
    });
    pins.forEach((pin, i) => {
      pin.classList.toggle("is-current", i === index);
      pin.classList.toggle("is-done", i < index);
    });
    count.textContent = `${index + 1} / ${steps.length}`;
    title.textContent = steps[index].querySelector("strong").textContent;
    text.textContent = steps[index].querySelector("span").textContent;
    prev.disabled = index === 0;
    next.textContent = index === last ? next.dataset.restart : next.dataset.next;
  }

  function stop() {
    cancelAnimationFrame(frame);
    target = null;
    video.pause();
    root.classList.remove("is-walking");
  }

  async function jump(index) {
    const id = ++request;
    stop();
    show(index);
    moveWalker(lengths[index]);
    await load();
    if (id === request) video.currentTime = times[index];
  }

  async function walk(index) {
    if (reducedMotion.matches) return jump(index);
    const id = ++request;
    const from = current;
    stop();
    show(index);
    root.classList.add("is-walking");
    await load();
    if (id !== request) return;
    target = index;
    // Start from the exact stop, unless we were already part-way along.
    if (video.currentTime < times[from] || video.currentTime > times[index]) {
      video.currentTime = times[from];
    }
    video.playbackRate = 0.6;
    try {
      await video.play();
    } catch {
      if (id === request) jump(index);
      return;
    }
    if (id === request) frame = requestAnimationFrame(tick);
  }

  function tick() {
    if (target === null) return;
    const now = video.currentTime;
    if (now >= times[target] || video.ended) {
      const arrived = target;
      stop();
      moveWalker(lengths[arrived]);
      return;
    }
    let segment = 0;
    while (segment < last - 1 && times[segment + 1] <= now) segment += 1;
    const share = (now - times[segment]) / (times[segment + 1] - times[segment]);
    moveWalker(lengths[segment] + (lengths[segment + 1] - lengths[segment]) * share);
    frame = requestAnimationFrame(tick);
  }

  steps.forEach((step, i) => step.addEventListener("click", () => jump(i)));
  pins.forEach((pin, i) => pin.addEventListener("click", () => jump(i)));
  prev.addEventListener("click", () => jump(Math.max(0, current - 1)));
  next.addEventListener("click", () => (current === last ? jump(0) : walk(current + 1)));

  video.removeAttribute("controls");
  root.classList.add("is-ready");
  show(0);
  moveWalker(lengths[0]);

  if ("IntersectionObserver" in window) {
    const observer = new IntersectionObserver(
      (entries) => {
        if (entries.some((entry) => entry.isIntersecting)) {
          observer.disconnect();
          load();
        }
      },
      { rootMargin: "300px" }
    );
    observer.observe(root);
  }
})();
