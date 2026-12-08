const menuToggle = document.querySelector(".menu-toggle");
const mainNav = document.querySelector(".main-nav");

const navGroups = mainNav
  ? [...mainNav.querySelectorAll(".nav-group")]
  : [];

const closeOtherNavGroups = (activeGroup) => {
  navGroups.forEach((group) => {
    if (group !== activeGroup) group.open = false;
  });
};

const setMobileMenuOpen = (isOpen) => {
  if (!menuToggle || !mainNav) return;

  menuToggle.setAttribute("aria-expanded", String(isOpen));
  menuToggle.querySelector(".sr-only").textContent = isOpen
    ? "Закрыть меню"
    : "Открыть меню";
  mainNav.classList.toggle("is-open", isOpen);
  document.body.classList.toggle("menu-open", isOpen);
};

if (menuToggle && mainNav) {
  menuToggle.addEventListener("click", () => {
    const isOpen = menuToggle.getAttribute("aria-expanded") === "true";
    setMobileMenuOpen(!isOpen);
  });

  mainNav.addEventListener("click", (event) => {
    if (event.target.closest("a")) {
      setMobileMenuOpen(false);
      navGroups.forEach((group) => {
        group.open = false;
      });
    }
  });

  navGroups.forEach((group) => {
    group.addEventListener("toggle", () => {
      if (group.open) closeOtherNavGroups(group);
    });
  });

  if (
    window.matchMedia(
      "(min-width: 761px) and (hover: hover) and (pointer: fine)"
    ).matches
  ) {
    navGroups.forEach((group) => {
      group.addEventListener("pointerenter", (event) => {
        if (event.pointerType === "touch") return;
        closeOtherNavGroups(group);
        group.open = true;
      });

      group.addEventListener("pointerleave", (event) => {
        if (
          event.pointerType === "touch" ||
          group.contains(document.activeElement)
        ) {
          return;
        }
        group.open = false;
      });
    });
  }

  mainNav.addEventListener("keydown", (event) => {
    if (event.key !== "Escape") return;

    const openGroup = navGroups.find((group) => group.open);
    if (openGroup) {
      event.preventDefault();
      openGroup.open = false;
      openGroup.querySelector("summary").focus();
      return;
    }

    if (menuToggle.getAttribute("aria-expanded") === "true") {
      event.preventDefault();
      setMobileMenuOpen(false);
      menuToggle.focus();
    }
  });
}

const revealItems = document.querySelectorAll("[data-reveal]");

if ("IntersectionObserver" in window) {
  const observer = new IntersectionObserver((entries) => {
    entries.forEach((entry) => {
      if (entry.isIntersecting) {
        entry.target.classList.add("is-visible");
        observer.unobserve(entry.target);
      }
    });
  }, { threshold: 0.12 });

  revealItems.forEach((item) => observer.observe(item));
} else {
  revealItems.forEach((item) => item.classList.add("is-visible"));
}

const timer = document.querySelector("[data-focus-timer]");
const timerDisplay = document.querySelector("[data-timer-display]");
const timerStatus = document.querySelector("[data-timer-status]");
const timerStart = document.querySelector("[data-timer-start]");
const timerReset = document.querySelector("[data-timer-reset]");
const timerDuration = document.querySelector("#focus-duration");
const taskInput = document.querySelector("#focus-task");

if (timer && timerDisplay && timerStatus && timerStart && timerReset && timerDuration) {
  let remainingSeconds = Number(timer.dataset.seconds);
  let countdown = null;
  let hasStarted = false;

  const renderTime = () => {
    const minutes = Math.floor(remainingSeconds / 60);
    const seconds = remainingSeconds % 60;
    timerDisplay.textContent = `${String(minutes).padStart(2, "0")}:${String(seconds).padStart(2, "0")}`;
  };

  timerDuration.addEventListener("change", () => {
    if (countdown || hasStarted) return;
    remainingSeconds = Number(timerDuration.value) * 60;
    renderTime();
  });

  timerStart.addEventListener("click", () => {
    if (countdown) {
      clearInterval(countdown);
      countdown = null;
      timerStart.textContent = "Продолжить";
      timerStatus.textContent = "Таймер на паузе.";
      return;
    }

    if (!hasStarted) {
      remainingSeconds = Number(timerDuration.value) * 60;
      hasStarted = true;
    }
    if (remainingSeconds <= 0) return;

    timerStart.textContent = "Пауза";
    const task = taskInput ? taskInput.value.trim() : "";
    timerStatus.textContent = task
      ? `Фокус-блок начался: ${task}`
      : "Фокус-блок начался. Можно сосредоточиться на одном небольшом шаге.";

    countdown = window.setInterval(() => {
      remainingSeconds -= 1;
      renderTime();
      if (remainingSeconds <= 0) {
        clearInterval(countdown);
        countdown = null;
        timerStart.textContent = "Интервал завершён";
        timerStart.disabled = true;
        timerStatus.textContent = "Время вышло. Можно сделать паузу или отметить, что получилось.";
      }
    }, 1000);
  });

  timerReset.addEventListener("click", () => {
    if (countdown) clearInterval(countdown);
    countdown = null;
    hasStarted = false;
    remainingSeconds = Number(timerDuration.value) * 60;
    timerStart.disabled = false;
    timerStart.textContent = "Начать";
    timerStatus.textContent = "Можно начать, когда будете готовы.";
    renderTime();
  });

  renderTime();
}
