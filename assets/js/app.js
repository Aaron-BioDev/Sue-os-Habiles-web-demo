const menuToggle = document.getElementById("menuToggle");
const mainNav = document.getElementById("mainNav");
const contactForm = document.getElementById("contactForm");
const formFeedback = document.getElementById("formFeedback");
const themeToggle = document.getElementById("themeToggle");
const themeToggleText = document.getElementById("themeToggleText");

function getPreferredTheme() {
  const stored = localStorage.getItem("armonia-theme");
  if (stored === "dark" || stored === "light") return stored;
  return window.matchMedia && window.matchMedia("(prefers-color-scheme: dark)").matches ? "dark" : "light";
}

function applyTheme(theme) {
  document.documentElement.setAttribute("data-theme", theme);
  if (!themeToggle) return;
  const isDark = theme === "dark";
  themeToggle.setAttribute("aria-pressed", String(isDark));
  themeToggle.setAttribute("aria-label", isDark ? "Activar modo claro" : "Activar modo oscuro");
  if (themeToggleText) themeToggleText.textContent = isDark ? "Modo claro" : "Modo oscuro";
}

applyTheme(document.documentElement.getAttribute("data-theme") || getPreferredTheme());

if (themeToggle) {
  themeToggle.addEventListener("click", () => {
    const current = document.documentElement.getAttribute("data-theme") === "dark" ? "dark" : "light";
    const next = current === "dark" ? "light" : "dark";
    localStorage.setItem("armonia-theme", next);
    applyTheme(next);
  });
}

const fields = {
  name: document.getElementById("name"),
  email: document.getElementById("email"),
  phone: document.getElementById("phone"),
  service: document.getElementById("service"),
  message: document.getElementById("message"),
};

const errors = {
  name: document.getElementById("errorName"),
  email: document.getElementById("errorEmail"),
  phone: document.getElementById("errorPhone"),
  service: document.getElementById("errorService"),
  message: document.getElementById("errorMessage"),
};

if (menuToggle && mainNav) {
  const closeMenu = () => {
    mainNav.classList.remove("is-open");
    menuToggle.classList.remove("is-open");
    menuToggle.setAttribute("aria-expanded", "false");
    menuToggle.setAttribute("aria-label", "Abrir menú");
  };

  menuToggle.addEventListener("click", () => {
    const isOpen = mainNav.classList.toggle("is-open");
    menuToggle.classList.toggle("is-open", isOpen);
    menuToggle.setAttribute("aria-expanded", String(isOpen));
    menuToggle.setAttribute("aria-label", isOpen ? "Cerrar menú" : "Abrir menú");
  });

  mainNav.querySelectorAll("a").forEach((link) => {
    link.addEventListener("click", closeMenu);
  });

  window.addEventListener("resize", () => {
    if (window.innerWidth > 760) closeMenu();
  });
}

function clearErrors() {
  Object.values(errors).forEach((errorEl) => {
    errorEl.textContent = "";
  });
  formFeedback.textContent = "";
  formFeedback.className = "form-feedback";
}

const legalModal = document.getElementById("legalModal");
const legalModalClose = document.getElementById("legalModalClose");
const legalModalTitle = document.getElementById("legalModalTitle");
const legalTerms = document.getElementById("legalTerms");
const legalPrivacy = document.getElementById("legalPrivacy");
const legalOpeners = document.querySelectorAll("[data-legal-open]");

function openLegalModal(type) {
  if (!legalModal) return;
  const isPrivacy = type === "privacy";
  if (legalModalTitle) legalModalTitle.textContent = isPrivacy ? "Aviso de privacidad" : "Términos y condiciones";
  if (legalTerms) legalTerms.hidden = isPrivacy;
  if (legalPrivacy) legalPrivacy.hidden = !isPrivacy;
  legalModal.classList.add("is-open");
  legalModal.setAttribute("aria-hidden", "false");
  document.body.style.overflow = "hidden";
}

function closeLegalModal() {
  if (!legalModal) return;
  legalModal.classList.remove("is-open");
  legalModal.setAttribute("aria-hidden", "true");
  document.body.style.overflow = "";
}

legalOpeners.forEach((btn) => {
  btn.addEventListener("click", () => openLegalModal(btn.getAttribute("data-legal-open")));
});

if (legalModalClose) legalModalClose.addEventListener("click", closeLegalModal);
if (legalModal) {
  legalModal.addEventListener("click", (e) => {
    if (e.target && e.target.matches("[data-legal-close]")) closeLegalModal();
  });
}
document.addEventListener("keydown", (e) => {
  if (e.key === "Escape" && legalModal && legalModal.classList.contains("is-open")) closeLegalModal();
});

function isValidEmail(email) {
  return /^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(email);
}

if (contactForm) {
  contactForm.addEventListener("submit", async (event) => {
    event.preventDefault();
    clearErrors();

    let isValid = true;
    const nameValue = fields.name.value.trim();
    const emailValue = fields.email.value.trim();
    const phoneValue = fields.phone.value.trim();
    const serviceValue = fields.service.value;
    const messageValue = fields.message.value.trim();

    if (nameValue.length < 3) {
      errors.name.textContent = "Escribe tu nombre completo.";
      isValid = false;
    }

    if (!isValidEmail(emailValue)) {
      errors.email.textContent = "Escribe un correo electronico valido.";
      isValid = false;
    }

    if (phoneValue.length < 8) {
      errors.phone.textContent = "Escribe un telefono de contacto valido.";
      isValid = false;
    }

    if (!serviceValue) {
      errors.service.textContent = "Selecciona un servicio.";
      isValid = false;
    }

    if (messageValue.length < 10) {
      errors.message.textContent = "Cuéntanos un poco más para poder atenderte mejor (mínimo 10 caracteres).";
      isValid = false;
    }

    if (!isValid) {
      formFeedback.textContent = "Revisa los campos marcados para poder enviar tu solicitud.";
      formFeedback.classList.add("error");
      return;
    }

    const submitButton = contactForm.querySelector('button[type="submit"]');
    submitButton.disabled = true;
    submitButton.textContent = "Enviando...";

    try {
      const response = await fetch(contactForm.action, {
        method: "POST",
        headers: {
          Accept: "application/json",
        },
        body: new FormData(contactForm),
      });

      const result = await response.json();

      if (!response.ok || !result.success) {
        throw new Error(result.message || "No se pudo enviar tu solicitud.");
      }

      contactForm.reset();
      formFeedback.textContent = result.message || "Solicitud enviada correctamente.";
      formFeedback.classList.add("success");
    } catch (error) {
      formFeedback.textContent =
        error.message || "Ocurrio un error al enviar el formulario.";
      formFeedback.classList.add("error");
    } finally {
      submitButton.disabled = false;
      submitButton.textContent = "Enviar solicitud";
    }
  });
}