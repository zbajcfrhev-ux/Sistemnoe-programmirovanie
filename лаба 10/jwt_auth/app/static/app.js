function showMessage(text) {
  document.getElementById("message").textContent = text;
}

function showForm(name) {
  document.getElementById("login-form").classList.toggle("hidden", name !== "login");
  document.getElementById("register-form").classList.toggle("hidden", name !== "register");
}

async function register(event) {
  event.preventDefault();
  const username = document.getElementById("reg-username").value;
  const password = document.getElementById("reg-password").value;

  const response = await fetch("/auth/register", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ username, password }),
  });
  const data = await response.json();

  if (!response.ok) {
    showMessage(data.detail || "Ошибка регистрации");
    return;
  }
  showMessage("Пользователь создан, теперь войдите");
  showForm("login");
}

async function login(event) {
  event.preventDefault();
  const username = document.getElementById("login-username").value;
  const password = document.getElementById("login-password").value;
  const body = new URLSearchParams({ username, password });

  const response = await fetch("/auth/login", { method: "POST", body });
  const data = await response.json();

  if (!response.ok) {
    showMessage(data.detail || "Неверный логин или пароль");
    return;
  }
  localStorage.setItem("token", data.access_token);
  showMessage("Вход выполнен");
  await loadMe();
}

async function loadMe() {
  const token = localStorage.getItem("token");
  const response = await fetch("/users/me", {
    headers: { Authorization: `Bearer ${token}` },
  });

  if (!response.ok) {
    localStorage.removeItem("token");
    return;
  }
  const user = await response.json();
  document.getElementById("me-name").textContent = user.username;
  document.getElementById("me-id").textContent = user.id;
  document.getElementById("me-username").textContent = user.username;
  document.getElementById("me-role").textContent = user.role;
  document.getElementById("auth").classList.add("hidden");
  document.getElementById("profile").classList.remove("hidden");
}

async function loadUsers() {
  const token = localStorage.getItem("token");
  const response = await fetch("/users/", {
    headers: { Authorization: `Bearer ${token}` },
  });
  const data = await response.json();

  if (!response.ok) {
    showMessage(data.detail || "Ошибка");
    return;
  }
  const list = document.getElementById("users");
  list.innerHTML = "";
  for (const user of data) {
    const item = document.createElement("li");
    item.textContent = `${user.username} — ${user.role}`;
    list.appendChild(item);
  }
}

function logout() {
  localStorage.removeItem("token");
  document.getElementById("profile").classList.add("hidden");
  document.getElementById("auth").classList.remove("hidden");
  showMessage("Вы вышли из системы");
}

if (localStorage.getItem("token")) {
  loadMe();
}
