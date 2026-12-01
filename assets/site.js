(() => {
  const root = document.documentElement;
  const themeButton = document.getElementById("theme-toggle");

  function updateThemeButton() {
    const isDark = root.dataset.theme === "dark";
    const label = isDark ? "Switch to light mode" : "Switch to dark mode";
    themeButton.setAttribute("aria-label", label);
    themeButton.setAttribute("aria-pressed", String(isDark));
    themeButton.title = label;
  }

  themeButton.addEventListener("click", () => {
    root.dataset.theme = root.dataset.theme === "dark" ? "light" : "dark";
    try {
      localStorage.setItem("theme", root.dataset.theme);
    } catch {
      // The selected theme still works when storage is unavailable.
    }
    updateThemeButton();
  });
  window.addEventListener("storage", (event) => {
    if (event.key === "theme" || event.key === null) {
      root.dataset.theme = event.newValue === "dark" ? "dark" : "light";
      updateThemeButton();
    }
  });
  updateThemeButton();

  const photoLink = document.getElementById("portrait-link");
  const dialog = document.getElementById("photo-dialog");
  const original = dialog.querySelector(".full-photo");
  if (typeof dialog.showModal === "function") {
    photoLink.setAttribute("aria-haspopup", "dialog");
    photoLink.addEventListener("click", (event) => {
      if (event.ctrlKey || event.metaKey || event.shiftKey || event.altKey || event.button !== 0) return;
      event.preventDefault();
      if (!original.hasAttribute("src")) original.src = original.dataset.src;
      dialog.showModal();
    });
    document.getElementById("close-photo").addEventListener("click", () => dialog.close());
    dialog.addEventListener("click", (event) => {
      if (event.target === dialog) dialog.close();
    });
    dialog.addEventListener("close", () => photoLink.focus({ preventScroll: true }));
  }

  const header = document.querySelector(".site-header");
  const links = Array.from(document.querySelectorAll(".site-nav a"));
  const navSections = links.map((link) => document.getElementById(link.hash.slice(1)));
  let selectedAnchor = "";
  let pendingFrame = false;

  function highlight(hash) {
    for (const link of links) {
      if (link.hash === hash) link.setAttribute("aria-current", "location");
      else link.removeAttribute("aria-current");
    }
  }

  function updateNav() {
    pendingFrame = false;
    if (selectedAnchor) {
      highlight(selectedAnchor);
      return;
    }
    const readingLine = header.getBoundingClientRect().bottom + 58;
    let current = navSections[0];
    for (const section of navSections) {
      if (section.getBoundingClientRect().top <= readingLine) current = section;
    }
    if (window.scrollY > 0 && window.scrollY + window.innerHeight >= root.scrollHeight - 3) {
      current = navSections[navSections.length - 1];
    }
    highlight("#" + current.id);
  }

  function queueNavUpdate() {
    if (!pendingFrame) {
      pendingFrame = true;
      requestAnimationFrame(updateNav);
    }
  }

  function followHash() {
    selectedAnchor = links.some((link) => link.hash === location.hash) ? location.hash : "";
    updateNav();
  }

  // Near the bottom, several sections can share the same final scroll position.
  // Keep the visitor's chosen section active until they scroll again.
  for (const link of links) {
    link.addEventListener("click", (event) => {
      if (event.ctrlKey || event.metaKey || event.shiftKey || event.altKey) return;
      selectedAnchor = link.hash;
      highlight(selectedAnchor);
    });
  }
  function resumeReading() { selectedAnchor = ""; }
  window.addEventListener("wheel", resumeReading, { passive: true });
  window.addEventListener("touchmove", resumeReading, { passive: true });
  window.addEventListener("pointerdown", (event) => {
    if (!header.contains(event.target)) resumeReading();
  });
  window.addEventListener("keydown", (event) => {
    if (["PageDown", "PageUp", "ArrowDown", "ArrowUp", "Home", "End", " "].includes(event.key)) resumeReading();
  });
  window.addEventListener("hashchange", followHash);
  window.addEventListener("scroll", queueNavUpdate, { passive: true });
  window.addEventListener("resize", queueNavUpdate);
  followHash();
})();
