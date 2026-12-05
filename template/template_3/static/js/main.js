/* Мобильное меню и мелкие улучшения формы.
   Скрипт необязателен: без JS сайт полностью работает,
   просто меню в мобильной версии останется раскрытым через CSS-фолбэк. */
(function () {
  "use strict";

  const toggle = document.querySelector("[data-nav-toggle]");
  const nav = document.querySelector("[data-nav]");

  if (toggle && nav) {
    toggle.addEventListener("click", function () {
      const isOpen = nav.classList.toggle("is-open");
      toggle.setAttribute("aria-expanded", String(isOpen));
      toggle.setAttribute("aria-label", isOpen ? "Закрыть меню" : "Открыть меню");
    });

    // Клик по ссылке на мобильном закрывает меню
    nav.addEventListener("click", function (event) {
      if (event.target.tagName === "A" && window.innerWidth <= 760) {
        nav.classList.remove("is-open");
        toggle.setAttribute("aria-expanded", "false");
      }
    });
  }

  // Запрещаем выбирать прошедшую дату в форме заявки
  const dateInput = document.querySelector('input[name="preferred_date"]');
  if (dateInput && !dateInput.min) {
    dateInput.min = new Date().toISOString().slice(0, 10);
  }
})();
