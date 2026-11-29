(() => {
  "use strict";

  const STORAGE_KEY = "clickcabinet.shortcuts.v1";
  const MAX_RECENT = 6;
  const MAX_SAVED = 12;
  const readState = () => {
    try {
      const value = JSON.parse(localStorage.getItem(STORAGE_KEY) || "{}");
      return {
        saved: Array.isArray(value.saved) ? value.saved.filter(x => typeof x === "string").slice(0, MAX_SAVED) : [],
        recent: Array.isArray(value.recent) ? value.recent.filter(x => typeof x === "string").slice(0, MAX_RECENT) : []
      };
    } catch (_) {
      return { saved: [], recent: [] };
    }
  };
  const writeState = state => {
    try { localStorage.setItem(STORAGE_KEY, JSON.stringify(state)); } catch (_) {}
  };
  const cleanPath = path => path.replace(/\/+$/, "") || "/";
  const currentPath = cleanPath(location.pathname);
  const base = "/UnderKB/";
  const relativePath = currentPath.startsWith(base.slice(0, -1))
    ? currentPath.slice(base.length - 1).replace(/^\/+/, "")
    : currentPath.replace(/^\/+/, "");
  const slug = relativePath.split("/")[0] || "";
  const isHome = !slug;
  const isInfoPage = ["about", "privacy", "404"].includes(slug);

  const assetBase = new URL(".", document.currentScript.src);
  const iconSprite = new URL("tool-icons.svg", assetBase).href;
  const brandImage = new URL("brand-mark.svg", assetBase).href;
  function renderIdentityAndIcons() {
    document.querySelectorAll(".brand-mark").forEach(mark => { const img = document.createElement("img"); img.src = brandImage; img.alt = ""; img.width = 38; img.height = 38; img.decoding = "async"; mark.replaceChildren(img); mark.setAttribute("aria-hidden", "true"); });
    document.querySelectorAll(".tool-card[href]").forEach(card => { const key = (card.getAttribute("href") || "").replace(/\\/+$/, "").split("/").pop(); const icon = card.querySelector(".tool-icon"); if (!icon || !key) return; const svg = document.createElementNS("http://www.w3.org/2000/svg", "svg"); svg.setAttribute("viewBox", "0 0 24 24"); svg.setAttribute("aria-hidden", "true"); const use = document.createElementNS("http://www.w3.org/2000/svg", "use"); use.setAttribute("href", iconSprite + "#icon-" + key); svg.appendChild(use); icon.replaceChildren(svg); icon.setAttribute("aria-hidden", "true"); });
    const heading = document.querySelector(".tool-heading"); if (heading && !isInfoPage && !heading.querySelector(".cc-tool-heading-icon")) { const eyebrow = heading.querySelector(".eyebrow"); if (eyebrow) { const badge = document.createElement("span"); badge.className = "cc-tool-heading-icon"; badge.setAttribute("aria-hidden", "true"); const svg = document.createElementNS("http://www.w3.org/2000/svg", "svg"); svg.setAttribute("viewBox", "0 0 24 24"); const use = document.createElementNS("http://www.w3.org/2000/svg", "use"); use.setAttribute("href", iconSprite + "#icon-" + slug); svg.appendChild(use); badge.appendChild(svg); eyebrow.insertAdjacentElement("beforebegin", badge); } }
  }

  const aliases = {
    "image-compressor": "reduce image file size, compress photo, kb, mb, target size, shrink image",
    "image-resizer": "resize photo, dimensions, pixels, width, height, scale",
    "image-converter": "jpg jpeg png webp format change",
    "image-rotator": "rotate photo, turn, flip, mirror image",
    "image-cropper": "crop photo, trim, cut image, aspect ratio",
    "image-watermark": "stamp, brand, overlay text, protect image",
    "image-metadata": "exif, remove metadata, remove location data, image privacy",
    "image-to-pdf": "photos to pdf, jpg to pdf, combine images, document",
    "merge-pdf": "combine pdf, join pdf, append documents",
    "split-pdf": "extract pdf pages, separate pages, page range",
    "rotate-pdf": "turn pdf pages, orientation",
    "reorder-pdf": "sort pdf pages, rearrange pages",
    "pdf-to-images": "pdf to png, render pages, export images",
    "word-counter": "characters, paragraphs, sentences, writing",
    "case-converter": "uppercase lowercase title camel snake kebab text",
    "json-formatter": "pretty print, validate, minify json",
    "base64-tool": "encode decode base64 text",
    "url-encoder": "percent encoding, url encode decode",
    "uuid-generator": "guid, unique identifier, random id",
    "qr-code-generator": "qr, barcode, scan, link",
    "unit-converter": "measurement, length, mass, temperature, storage, conversion",
    "file-info": "file size, properties, metadata, sha256, checksum"
  };

  function addSearchAliases() {
    document.querySelectorAll(".tool-card").forEach(card => {
      const href = card.getAttribute("href") || "";
      const key = href.replace(/\/+$/, "").split("/").pop();
      if (aliases[key]) card.dataset.search = (card.dataset.search || "") + " " + aliases[key];
    });
  }

  function getCatalog() {
    const result = new Map();
    document.querySelectorAll(".tool-card[href]").forEach(card => {
      const href = card.getAttribute("href");
      const key = href.replace(/\/+$/, "").split("/").pop();
      if (!key) return;
      const title = card.querySelector("strong")?.textContent?.trim() || key;
      result.set(key, { href, title });
    });
    return result;
  }

  function recordRecent(state) {
    if (isHome || isInfoPage || !slug) return state;
    const recent = [slug, ...state.recent.filter(item => item !== slug)].slice(0, MAX_RECENT);
    const next = { ...state, recent };
    writeState(next);
    return next;
  }

  function makeGroup(title, values, catalog, emptyMessage) {
    const section = document.createElement("div");
    section.className = "cc-shortcut-group";
    const heading = document.createElement("h3");
    heading.textContent = title;
    section.appendChild(heading);
    const list = document.createElement("div");
    list.className = "cc-shortcut-list";
    let count = 0;
    values.forEach(key => {
      const item = catalog.get(key);
      if (!item) return;
      const link = document.createElement("a");
      link.href = item.href;
      link.textContent = item.title;
      list.appendChild(link);
      count++;
    });
    if (!count) {
      const empty = document.createElement("p");
      empty.className = "cc-shortcut-empty";
      empty.textContent = emptyMessage;
      section.appendChild(empty);
    } else {
      section.appendChild(list);
    }
    return section;
  }

  function renderShortcuts() {
    if (!isHome) return;
    const catalog = getCatalog();
    const state = readState();
    const searchBand = document.querySelector(".search-band");
    const toolsSection = document.querySelector("#tools");
    if (!searchBand || !toolsSection || document.querySelector(".cc-shortcuts")) return;
    const section = document.createElement("section");
    section.className = "cc-shortcuts";
    section.setAttribute("aria-label", "Your saved and recently used tools");
    const head = document.createElement("div");
    head.className = "cc-shortcuts-head";
    const title = document.createElement("h2");
    title.textContent = "Your cabinet";
    const hint = document.createElement("p");
    hint.textContent = "Shortcuts stay in this browser.";
    head.append(title, hint);
    const groups = document.createElement("div");
    groups.className = "cc-shortcut-groups";
    groups.append(
      makeGroup("Saved tools", state.saved, catalog, "Save a tool from its page and it will appear here."),
      makeGroup("Recently used", state.recent, catalog, "Tools you open will appear here.")
    );
    section.append(head, groups);
    searchBand.insertAdjacentElement("afterend", section);
  }

  function addSaveControl(state) {
    if (isHome || isInfoPage || !slug || document.querySelector(".cc-save-tool")) return;
    const catalog = new Map();
    const title = document.querySelector(".tool-heading h1, .hero h1")?.textContent?.trim().replace(/\s+/g, " ") || slug;
    const target = document.querySelector(".tool-heading") || document.querySelector(".hero") || document.querySelector(".workbench-head");
    if (!target) return;
    const actions = document.createElement("div");
    actions.className = "cc-tool-actions";
    const button = document.createElement("button");
    button.type = "button";
    button.className = "cc-save-tool";
    const update = () => {
      const active = state.saved.includes(slug);
      button.setAttribute("aria-pressed", String(active));
      button.textContent = active ? "★ Saved to your cabinet" : "☆ Save this tool";
    };
    button.addEventListener("click", () => {
      state.saved = state.saved.includes(slug)
        ? state.saved.filter(item => item !== slug)
        : [slug, ...state.saved.filter(item => item !== slug)].slice(0, MAX_SAVED);
      writeState(state);
      update();
    });
    update();
    actions.appendChild(button);
    target.appendChild(actions);
  }

  function updateYear() {
    const year = document.getElementById("year");
    if (year) year.textContent = String(new Date().getFullYear());
  }

  const state = recordRecent(readState());
  renderIdentityAndIcons();
  addSearchAliases();
  addSaveControl(state);
  renderShortcuts();
  updateYear();
})();