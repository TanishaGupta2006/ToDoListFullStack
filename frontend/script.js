const API = "http://127.0.0.1:8000";
let isSignup = false;

/* ---------- ELEMENTS ---------- */
const auth = document.getElementById("auth");
const app = document.getElementById("app");
const msg = document.getElementById("msg");

const nameInput = document.getElementById("name");
const emailInput = document.getElementById("email");
const usernameInput = document.getElementById("username");
const passwordInput = document.getElementById("password");

const hello = document.getElementById("hello");
const dateInput = document.getElementById("date");
const taskInput = document.getElementById("task");
const list = document.getElementById("list");

/* ---------- AUTH ---------- */

function toggleAuth() {
  isSignup = !isSignup;

  document.getElementById("authTitle").innerText = isSignup ? "Signup" : "Login";
  document.getElementById("toggleLink").innerText =
    isSignup ? "Switch to Login" : "Switch to Signup";

  nameInput.style.display = isSignup ? "block" : "none";
  emailInput.style.display = isSignup ? "block" : "none";

  msg.innerText = "";
}

function submitAuth() {
  const payload = isSignup
    ? {
        name: nameInput.value.trim(),
        email: emailInput.value.trim(),
        username: usernameInput.value.trim(),
        password: passwordInput.value
      }
    : {
        login: usernameInput.value.trim(),
        password: passwordInput.value
      };

  fetch(`${API}/${isSignup ? "signup" : "login"}`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(payload)
  })
    .then(res => res.json())
    .then(data => {
      if (data.access_token) {
        localStorage.setItem("token", data.access_token);
        localStorage.setItem("name", data.user.name);
        startApp();
      } else {
        msg.innerText = data.detail || data.message || "Error";
      }
    })
    .catch(() => {
      msg.innerText = "Server not reachable";
    });
}

/* ---------- APP ---------- */

function startApp() {
  auth.style.display = "none";
  app.style.display = "block";

  hello.innerText = "Hi, " + localStorage.getItem("name") + " 👋";
  dateInput.valueAsDate = new Date();

  loadTodos();
}

function logout() {
  localStorage.clear();
  location.reload();
}

/* ---------- TODOS ---------- */

function addTodo() {
  if (!taskInput.value.trim()) return;

  fetch(`${API}/todos`, {
    method: "POST",
    headers: {
      "Authorization": "Bearer " + localStorage.getItem("token"),
      "Content-Type": "application/json"
    },
    body: JSON.stringify({
      title: taskInput.value.trim(),
      date: dateInput.value
    })
  }).then(() => {
    taskInput.value = "";
    loadTodos();
  });
}

function loadTodos() {
  fetch(`${API}/todos?todo_date=${dateInput.value}`, {
    headers: {
      "Authorization": "Bearer " + localStorage.getItem("token")
    }
  })
    .then(res => res.json())
    .then(todos => {
      list.innerHTML = "";

      todos.forEach(todo => {
        const li = document.createElement("li");

        const title = document.createElement("span");
        title.innerText = todo.title;
        if (todo.is_completed) title.style.textDecoration = "line-through";

        const actions = document.createElement("div");

        const completeBtn = document.createElement("button");
        completeBtn.innerText = "Complete";
        completeBtn.onclick = () => completeTodo(todo.todo_id);

        const editBtn = document.createElement("button");
        editBtn.innerText = "Edit";
        editBtn.onclick = () => editTodo(todo.todo_id);

        const deleteBtn = document.createElement("button");
        deleteBtn.innerText = "Delete";
        deleteBtn.onclick = () => deleteTodo(todo.todo_id);

        actions.appendChild(completeBtn);
        actions.appendChild(editBtn);
        actions.appendChild(deleteBtn);

        li.appendChild(title);
        li.appendChild(actions);
        list.appendChild(li);
      });
    });
}

function completeTodo(id) {
  fetch(`${API}/todos/${id}`, {
    method: "PUT",
    headers: {
      "Authorization": "Bearer " + localStorage.getItem("token"),
      "Content-Type": "application/json"
    },
    body: JSON.stringify({ is_completed: 1 })
  }).then(loadTodos);
}

function editTodo(id) {
  const newTitle = prompt("Edit task");
  if (!newTitle) return;

  fetch(`${API}/todos/${id}`, {
    method: "PUT",
    headers: {
      "Authorization": "Bearer " + localStorage.getItem("token"),
      "Content-Type": "application/json"
    },
    body: JSON.stringify({ title: newTitle })
  }).then(loadTodos);
}

function deleteTodo(id) {
  fetch(`${API}/todos/${id}`, {
    method: "DELETE",
    headers: {
      "Authorization": "Bearer " + localStorage.getItem("token")
    }
  }).then(loadTodos);
}

/* ---------- AUTO LOGIN ---------- */
if (localStorage.getItem("token")) {
  startApp();
}
