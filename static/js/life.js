(function () {
  "use strict";

  document.querySelectorAll(".nav-book").forEach(function (el) {
    var trigger = el.querySelector(".nav-book__trigger");
    if (!trigger) return;
    trigger.addEventListener("click", function (e) {
      if (window.matchMedia("(hover: hover) and (pointer: fine)").matches) return;
      e.preventDefault();
      var open = el.classList.toggle("is-open");
      trigger.setAttribute("aria-expanded", open ? "true" : "false");
    });
  });
  document.addEventListener("click", function (e) {
    document.querySelectorAll(".nav-book.is-open").forEach(function (el) {
      if (!el.contains(e.target)) el.classList.remove("is-open");
    });
  });

  document.querySelectorAll(".essay__row").forEach(function (btn) {
    btn.addEventListener("click", function () {
      var item = btn.closest(".essay");
      if (!item) return;
      var open = item.classList.toggle("is-open");
      btn.setAttribute("aria-expanded", open ? "true" : "false");
    });
  });

  var box = document.querySelector(".lightbox");
  var boxImg = document.querySelector(".lightbox__img");
  var boxCap = document.querySelector(".lightbox__cap");
  var boxClose = document.querySelector(".lightbox__close");

  function closeBox() {
    if (!box) return;
    box.hidden = true;
    if (boxImg) boxImg.removeAttribute("src");
  }

  document.querySelectorAll(".photo").forEach(function (btn) {
    btn.addEventListener("click", function () {
      if (!box || !boxImg) return;
      boxImg.src = btn.getAttribute("data-src") || "";
      boxImg.alt = btn.getAttribute("aria-label") || "";
      var title = btn.getAttribute("data-title") || "";
      var place = btn.getAttribute("data-place") || "";
      var date = btn.getAttribute("data-date") || "";
      var bits = [title, place, date].filter(Boolean);
      if (boxCap) boxCap.textContent = bits.join(" · ");
      box.hidden = false;
    });
  });

  if (boxClose) boxClose.addEventListener("click", closeBox);
  if (box) {
    box.addEventListener("click", function (e) {
      if (e.target === box) closeBox();
    });
  }
  document.addEventListener("keydown", function (e) {
    if (e.key === "Escape") closeBox();
  });
})();
