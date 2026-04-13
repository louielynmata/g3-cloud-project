const EMAIL_REGEX = /^[^\s@]+@[^\s@]+\.[^\s@]+$/;
const NAME_REGEX = /^[A-Za-z ,.'-]+$/;
const SAFE_PASSWORD_REGEX = /^[A-Za-z0-9!@#$%^&*()_\-+=[\]{}|:;,.?/~]+$/;
const PASSWORD_SPECIAL_REGEX = /[!@#$%^&*()_\-+=[\]{}|:;,.?/~]/;

export function normalizeEmail(value) {
  return value.trim().toLowerCase();
}

export function validateEmail(value) {
  const normalized = normalizeEmail(value);

  if (!normalized) {
    return "Email is required.";
  }

  if (!EMAIL_REGEX.test(normalized)) {
    return "Enter a valid email address.";
  }

  return "";
}

export function validatePassword(value, { minLength = 6 } = {}) {
  if (!value) {
    return "Password is required.";
  }

  if (value.length < minLength) {
    return `Password must be at least ${minLength} characters.`;
  }

  return "";
}

export function validateStrongPassword(value, { minLength = 6 } = {}) {
  const basicError = validatePassword(value, { minLength });
  if (basicError) {
    return basicError;
  }

  if (/\s/.test(value)) {
    return "Password cannot contain spaces.";
  }

  if (!SAFE_PASSWORD_REGEX.test(value)) {
    return "Password contains unsupported characters.";
  }

  if (!/[A-Z]/.test(value)) {
    return "Password must include at least one uppercase letter.";
  }

  if (!/[a-z]/.test(value)) {
    return "Password must include at least one lowercase letter.";
  }

  if (!/\d/.test(value)) {
    return "Password must include at least one number.";
  }

  if (!PASSWORD_SPECIAL_REGEX.test(value)) {
    return "Password must include at least one special character.";
  }

  return "";
}

export function validateName(value) {
  const trimmed = value.trim();

  if (!trimmed) {
    return "Full name is required.";
  }

  if (trimmed.length < 2) {
    return "Full name must be at least 2 characters.";
  }

  if (trimmed.length > 50) {
    return "Full name must be 50 characters or fewer.";
  }

  if (!NAME_REGEX.test(trimmed)) {
    return "Use letters, spaces, and simple punctuation only.";
  }

  return "";
}

export function validateLoginForm({ email, password }) {
  return {
    email: validateEmail(email),
    password: validateLoginPassword(password),
  };
}

export function validateRegisterForm({ name, email, password }) {
  return {
    name: validateName(name),
    email: validateEmail(email),
    password: validateStrongPassword(password),
  };
}

export function validateLoginPassword(value) {
  return value ? "" : "Password is required.";
}

export function getDietSearchError(value) {
  if (value.trim().length > 40) {
    return "Search must be 40 characters or fewer.";
  }

  return "";
}

export function sanitizeTwoFactorCode(value) {
  return value.replace(/[^A-Za-z0-9]/g, "").toUpperCase().slice(0, 6);
}

export function validateTwoFactorCode(value) {
  if (!value) {
    return "";
  }

  if (value.length !== 6) {
    return "2FA code must be 6 letters or numbers.";
  }

  return "";
}
