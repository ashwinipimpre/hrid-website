// Mobile menu
(function () {
  var btn = document.querySelector(".menu-btn");
  var nav = document.getElementById("site-nav");
  if (!btn || !nav) return;
  btn.addEventListener("click", function () {
    var open = nav.classList.toggle("open");
    btn.setAttribute("aria-expanded", open ? "true" : "false");
    btn.textContent = open ? "Close" : "Menu";
  });
})();

// Forms: sent to Netlify Forms on the live site (they arrive in the Netlify dashboard and by email).
(function () {
  var live = /(^|\.)hriddigitalgroup\.com$|\.netlify\.app$/.test(location.hostname);
  document.querySelectorAll("form.site-form").forEach(function (form) {
    var status = form.querySelector(".form-status");
    form.addEventListener("submit", function (e) {
      e.preventDefault();
      if (!form.reportValidity()) return;
      var btn = form.querySelector("button[type=submit]");
      var say = function (msg, ok) {
        status.textContent = msg;
        status.className = "form-status " + (ok ? "ok" : "err");
      };
      var thanks = form.dataset.thanks;
      if (!live) {
        // Preview: nothing is sent, but show the thank-you page so it can be reviewed.
        if (thanks) { window.location.href = thanks; return; }
        say("Preview only: this form starts sending once the site is live on hriddigitalgroup.com.", true);
        return;
      }
      btn.disabled = true;
      var data = new URLSearchParams(new FormData(form)).toString();
      fetch("/", { method: "POST", headers: { "Content-Type": "application/x-www-form-urlencoded" }, body: data })
        .then(function (r) {
          if (!r.ok) throw new Error(r.status);
          form.reset();
          var formName = form.getAttribute("name");
          if (window.gtag) gtag("event", "generate_lead", { form_name: formName });
          window.dataLayer = window.dataLayer || [];
          window.dataLayer.push({ event: "form_submitted", form_name: formName });
          if (thanks) {
            // Short pause so the analytics events above are sent before leaving the page.
            setTimeout(function () { window.location.href = thanks; }, 400);
            return;
          }
          say(form.dataset.success || "Thanks! We will get back to you within one working day.", true);
        })
        .catch(function () {
          say("Your message could not be sent. Please email info@hriddigitalgroup.com or WhatsApp +91 94041 26138.", false);
        })
        .finally(function () { btn.disabled = false; });
    });
  });
})();

// Home hero slider: rotates every 6s on its own; only the Pause button stops it.
(function () {
  var root = document.querySelector(".hero-slider");
  if (!root) return;
  var slides = root.querySelectorAll(".slide");
  var dots = root.querySelectorAll(".slider-dots button");
  var pauseBtn = root.querySelector(".slider-pause");
  var MS = 6000, i = 0, timer = null;
  var userPaused = false;
  root.style.setProperty("--slide-ms", MS + "ms");

  function show(n) {
    i = (n + slides.length) % slides.length;
    slides.forEach(function (s, k) {
      var on = k === i;
      s.classList.toggle("is-active", on);
      if (on) { s.removeAttribute("aria-hidden"); s.removeAttribute("inert"); }
      else { s.setAttribute("aria-hidden", "true"); s.setAttribute("inert", ""); }
    });
    // clear, force a reflow, then set: restarts the progress bar animation
    dots.forEach(function (d) { d.removeAttribute("aria-current"); });
    void root.offsetWidth;
    dots[i].setAttribute("aria-current", "true");
    restart();
  }
  function stop() { clearTimeout(timer); timer = null; }
  function restart() { stop(); if (!userPaused) timer = setTimeout(function () { show(i + 1); }, MS); }
  function setPaused(p) {
    userPaused = p;
    root.classList.toggle("paused", p);
    pauseBtn.textContent = p ? "Play" : "Pause";
    pauseBtn.setAttribute("aria-label", p ? "Resume rotation" : "Pause rotation");
    restart();
  }
  root.querySelectorAll(".slider-arrow").forEach(function (b) {
    b.addEventListener("click", function () { show(i + Number(b.dataset.dir)); });
  });
  dots.forEach(function (d, k) { d.addEventListener("click", function () { show(k); }); });
  pauseBtn.addEventListener("click", function () { setPaused(!userPaused); });

  // swipe on phones
  var x0 = null;
  root.addEventListener("touchstart", function (e) { x0 = e.touches[0].clientX; }, { passive: true });
  root.addEventListener("touchend", function (e) {
    if (x0 === null) return;
    var dx = e.changedTouches[0].clientX - x0; x0 = null;
    if (Math.abs(dx) > 50) show(i + (dx < 0 ? 1 : -1));
  });

  setPaused(userPaused);
})();

// Stats band: cards fade in and numbers count up when scrolled into view
(function () {
  var cards = document.querySelectorAll(".stat-card");
  if (!cards.length) return;
  var still = window.matchMedia("(prefers-reduced-motion: reduce)").matches;
  function count(el) {
    var end = Number(el.dataset.count), t0 = null, dur = 1400;
    function step(t) {
      if (!t0) t0 = t;
      var k = Math.min(1, (t - t0) / dur);
      el.textContent = Math.round(end * (1 - Math.pow(1 - k, 3)));
      if (k < 1) requestAnimationFrame(step);
    }
    requestAnimationFrame(step);
  }
  if (still || !("IntersectionObserver" in window)) { cards.forEach(function (c) { c.classList.add("in"); }); return; }
  var io = new IntersectionObserver(function (entries) {
    entries.forEach(function (e) {
      if (!e.isIntersecting) return;
      e.target.classList.add("in");
      var n = e.target.querySelector("[data-count]");
      if (n) count(n);
      io.unobserve(e.target);
    });
  }, { threshold: 0.3 });
  cards.forEach(function (c) { io.observe(c); });
})();

// Why choose us and Industries: one row of cards that slides by one card every few seconds, looping forever
document.querySelectorAll(".why, .industries-home").forEach(function (root) {
  var track = root.querySelector(".why-track");
  var dots = root.querySelectorAll(".why-dots span");
  var total = track.children.length, idx = 0, busy = false, timer = null, MS = 3500;
  var still = window.matchMedia("(prefers-reduced-motion: reduce)").matches;
  function step() { var c = track.children[0]; return c.getBoundingClientRect().width + parseFloat(getComputedStyle(track).columnGap || 0); }
  function mark() { dots.forEach(function (d, k) { d.classList.toggle("on", k === idx); }); }
  function go(dir) {
    if (busy) return; busy = true;
    var s = step();
    if (dir > 0) {
      track.style.transition = "transform .7s cubic-bezier(.65,0,.35,1)";
      track.style.transform = "translateX(" + -s + "px)";
      track.addEventListener("transitionend", function done() {
        track.removeEventListener("transitionend", done);
        track.style.transition = "none"; track.appendChild(track.firstElementChild); track.style.transform = "none";
        busy = false;
      });
    } else {
      track.style.transition = "none"; track.insertBefore(track.lastElementChild, track.firstElementChild);
      track.style.transform = "translateX(" + -s + "px)"; void track.offsetWidth;
      track.style.transition = "transform .7s cubic-bezier(.65,0,.35,1)"; track.style.transform = "none";
      track.addEventListener("transitionend", function done() { track.removeEventListener("transitionend", done); busy = false; });
    }
    idx = (idx + dir + total) % total; mark(); restart();
  }
  function restart() { clearTimeout(timer); if (!still) timer = setTimeout(function () { go(1); }, MS); }
  root.querySelectorAll(".why-arrow").forEach(function (b) { b.addEventListener("click", function () { go(Number(b.dataset.dir)); }); });
  var x0 = null;
  track.addEventListener("touchstart", function (e) { x0 = e.touches[0].clientX; }, { passive: true });
  track.addEventListener("touchend", function (e) {
    if (x0 === null) return; var dx = e.changedTouches[0].clientX - x0; x0 = null;
    if (Math.abs(dx) > 40) go(dx < 0 ? 1 : -1);
  });
  document.addEventListener("visibilitychange", function () { if (document.hidden) clearTimeout(timer); else restart(); });
  mark(); restart();
});

// Our Process and Who we work with: animate in once scrolled into view
(function () {
  var secs = document.querySelectorAll(".process, .fit");
  if (!secs.length) return;
  if (!("IntersectionObserver" in window)) { secs.forEach(function (s) { s.classList.add("in"); }); return; }
  var io = new IntersectionObserver(function (es) {
    es.forEach(function (e) { if (e.isIntersecting) { e.target.classList.add("in"); io.unobserve(e.target); } });
  }, { threshold: 0.25 });
  secs.forEach(function (s) { io.observe(s); });
})();

// Services page: reveal blocks on scroll and light cards under the cursor
(function () {
  var els = document.querySelectorAll(".svp-reveal");
  if (els.length) {
    if (!("IntersectionObserver" in window)) { els.forEach(function (el) { el.classList.add("in"); }); }
    else {
      var io = new IntersectionObserver(function (es) {
        es.forEach(function (e) { if (e.isIntersecting) { e.target.classList.add("in"); io.unobserve(e.target); } });
      }, { threshold: 0.12 });
      els.forEach(function (el) { io.observe(el); });
    }
  }
  document.querySelectorAll(".svp-card").forEach(function (card) {
    card.addEventListener("pointermove", function (e) {
      var r = card.getBoundingClientRect();
      card.style.setProperty("--mx", (e.clientX - r.left) + "px");
      card.style.setProperty("--my", (e.clientY - r.top) + "px");
    });
  });
})();


/* WhatsApp links: open the WhatsApp app directly instead of the wa.me page.
   Phones go straight to the app. Computers try the WhatsApp desktop app and
   fall back to WhatsApp Web if the app doesn't open. */
(function () {
  var links = document.querySelectorAll('a[href*="wa.me/"]');
  if (!links.length) return;
  var mobile = /Android|iPhone|iPad|iPod|Mobile/i.test(navigator.userAgent);
  links.forEach(function (a) {
    a.addEventListener("click", function (e) {
      var m = a.getAttribute("href").match(/wa\.me\/(\d+)/);
      if (!m) return;
      e.preventDefault();
      var phone = m[1];
      var app = "whatsapp://send?phone=" + phone;
      if (mobile) { window.location.href = app; return; }
      var left = false;
      var onBlur = function () { left = true; };
      window.addEventListener("blur", onBlur);
      document.addEventListener("visibilitychange", onBlur);
      window.location.href = app;
      setTimeout(function () {
        window.removeEventListener("blur", onBlur);
        document.removeEventListener("visibilitychange", onBlur);
        if (!left) window.open("https://web.whatsapp.com/send?phone=" + phone, "_blank", "noopener");
      }, 1200);
    });
  });
})();
