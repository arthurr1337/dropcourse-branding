/* DropCourse brand guidelines — portal behaviour.
   Pages are the <section class="page"> elements in index.html.
   Navigation, previous/next links, colour values and contrast checks are generated from them. */
(function () {
  "use strict";

  const pages = Array.from(document.querySelectorAll("section.page"));
  // Move ids to data-id so the browser never jump-scrolls to a section on hash change.
  pages.forEach((p) => { p.dataset.id = p.id; p.removeAttribute("id"); });
  const nav = document.getElementById("nav");
  const pager = document.getElementById("pager");
  const sidebar = document.querySelector(".sidebar");

  /* ---------- Navigation ---------- */
  const groups = [];
  pages.forEach((p) => {
    const g = p.dataset.group;
    if (!g) return; // cover has no group
    let group = groups.find((x) => x.name === g);
    if (!group) groups.push((group = { name: g, pages: [] }));
    group.pages.push(p);
  });

  groups.forEach((group) => {
    const wrap = document.createElement("div");
    wrap.className = "nav__group";
    wrap.dataset.group = group.name;
    const btn = document.createElement("button");
    btn.className = "nav__group-btn";
    btn.type = "button";
    btn.textContent = group.name;
    btn.addEventListener("click", () => wrap.classList.toggle("is-open"));
    const ul = document.createElement("ul");
    ul.className = "nav__items";
    group.pages.forEach((p) => {
      const li = document.createElement("li");
      const a = document.createElement("a");
      a.href = "#" + p.dataset.id;
      a.textContent = p.dataset.title;
      if (p.dataset.proposal !== undefined) {
        const d = document.createElement("span");
        d.className = "tag-proposal";
        d.textContent = "Proposal";
        a.appendChild(d);
      }
      li.appendChild(a);
      ul.appendChild(li);
    });
    wrap.append(btn, ul);
    nav.appendChild(wrap);
  });

  const ordered = pages; // document order = reading order

  function show(id) {
    const target = pages.find((p) => p.dataset.id === id) || pages[0];
    pages.forEach((p) => p.classList.toggle("is-active", p === target));
    nav.querySelectorAll("a").forEach((a) => a.classList.toggle("is-active", a.hash === "#" + target.dataset.id));
    nav.querySelectorAll(".nav__group").forEach((g) => {
      if (g.dataset.group === target.dataset.group) g.classList.add("is-open");
    });
    // Pager
    const i = ordered.indexOf(target);
    const prev = ordered[i - 1];
    const next = ordered[i + 1];
    pager.innerHTML = "";
    pager.hidden = target.dataset.id === "cover";
    if (prev) pager.appendChild(pagerLink(prev, "← Previous"));
    if (next) pager.appendChild(pagerLink(next, "Next →", "pager__next"));
    document.title = (target.dataset.id === "cover" ? "" : target.dataset.title + " · ") + "DropCourse brand guidelines";
    window.scrollTo(0, 0);
    sidebar.classList.remove("is-open");
  }

  function pagerLink(p, label, cls) {
    const a = document.createElement("a");
    if (cls) a.className = cls;
    a.href = "#" + p.dataset.id;
    a.innerHTML = "<span>" + label + "</span><strong></strong>";
    a.querySelector("strong").textContent = p.dataset.id === "cover" ? "Cover" : p.dataset.title;
    return a;
  }

  window.addEventListener("hashchange", () => show(location.hash.slice(1)));
  show(location.hash.slice(1) || "cover");

  /* ---------- Mobile menu ---------- */
  document.querySelectorAll("[data-menu-open]").forEach((b) => b.addEventListener("click", () => sidebar.classList.add("is-open")));
  document.querySelectorAll("[data-menu-close]").forEach((b) => b.addEventListener("click", () => sidebar.classList.remove("is-open")));

  /* ---------- Colour maths ---------- */
  function hexToRgb(hex) {
    const h = hex.replace("#", "");
    return [0, 2, 4].map((i) => parseInt(h.slice(i, i + 2), 16));
  }
  function rgbToCmyk([r, g, b]) {
    // Naive device-independent conversion. Confirm with your printer's ICC profile before print runs.
    const R = r / 255, G = g / 255, B = b / 255;
    const k = 1 - Math.max(R, G, B);
    if (k >= 1) return [0, 0, 0, 100];
    return [(1 - R - k) / (1 - k), (1 - G - k) / (1 - k), (1 - B - k) / (1 - k), k].map((v) => Math.round(v * 100));
  }
  function luminance(hex) {
    return hexToRgb(hex)
      .map((c) => c / 255)
      .map((c) => (c <= 0.03928 ? c / 12.92 : Math.pow((c + 0.055) / 1.055, 2.4)))
      .reduce((acc, c, i) => acc + c * [0.2126, 0.7152, 0.0722][i], 0);
  }
  function contrast(a, b) {
    const [x, y] = [luminance(a), luminance(b)].sort((m, n) => n - m);
    return (x + 0.05) / (y + 0.05);
  }

  /* Swatches: <div class="swatch" data-hex="#208DE8" data-name="Drop Blue" data-use="..."> */
  document.querySelectorAll(".swatch[data-hex]").forEach((el) => {
    const hex = el.dataset.hex.toUpperCase();
    const rgb = hexToRgb(hex);
    const cmyk = rgbToCmyk(rgb);
    const light = luminance(hex) > 0.45;
    el.style.background = hex;
    el.style.color = light ? "#000" : "#fff";
    if (light) el.classList.add("swatch--light");
    if (hex === "#FFFFFF") el.style.boxShadow = "inset 0 0 0 1px var(--line)";
    el.innerHTML =
      '<div><div class="swatch__name"></div><div class="swatch__use"></div></div>' +
      '<div><div class="swatch__vals">' +
      "<b>R</b><span>" + rgb[0] + "</span><b>C</b><span>" + cmyk[0] + "</span>" +
      "<b>G</b><span>" + rgb[1] + "</span><b>M</b><span>" + cmyk[1] + "</span>" +
      "<b>B</b><span>" + rgb[2] + "</span><b>Y</b><span>" + cmyk[2] + "</span>" +
      "<b></b><span></span><b>K</b><span>" + cmyk[3] + "</span>" +
      '</div><button class="copy" type="button" data-copy="' + hex + '">' + hex + "</button></div>";
    el.querySelector(".swatch__name").textContent = el.dataset.name;
    el.querySelector(".swatch__use").textContent = el.dataset.use || "";
  });

  /* Contrast grid: <div class="contrast__item" data-fg="#fff" data-bg="#208DE8" data-label="..."> */
  document.querySelectorAll(".contrast__item[data-fg]").forEach((el) => {
    const fg = el.dataset.fg, bg = el.dataset.bg;
    const r = contrast(fg, bg);
    // One badge style everywhere: filled with the text colour, lettered in the background colour
    const grade = r >= 7 ? "AAA" : r >= 4.5 ? "AA" : "Below AA";
    el.style.background = bg;
    el.style.color = fg;
    el.innerHTML =
      '<div class="contrast__sample">Start selling</div>' +
      '<div class="contrast__meta"><span></span><span><span class="badge" style="background:' + fg + ';color:' + bg + '">' + grade + "</span> " + r.toFixed(2) + ":1</span></div>";
    el.querySelector(".contrast__meta > span").textContent = el.dataset.label;
  });

  /* ---------- Copy buttons ---------- */
  document.addEventListener("click", (e) => {
    const btn = e.target.closest("[data-copy], [data-copy-from]");
    if (!btn) return;
    const text = btn.dataset.copy || document.querySelector(btn.dataset.copyFrom).textContent.trim();
    const done = () => {
      btn.classList.add("is-done");
      setTimeout(() => btn.classList.remove("is-done"), 1200);
    };
    if (navigator.clipboard) navigator.clipboard.writeText(text).then(done, done);
    else done();
  });

  /* ---------- Download as PDF (browser print dialog → Save as PDF) ---------- */
  document.querySelectorAll("[data-print]").forEach((b) =>
    b.addEventListener("click", () => {
      const all = b.dataset.print === "all";
      document.body.classList.toggle("print-all", all);
      window.print();
      setTimeout(() => document.body.classList.remove("print-all"), 500);
    })
  );
})();
