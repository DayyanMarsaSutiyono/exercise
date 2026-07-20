const taskInput = document.getElementById("task-input");
const addButton = document.getElementById("add-button");
const tasksContainer = document.getElementById("tasks");
const taskCounter = document.getElementById("task-counter");

const API_BASE = "/api/tasks";

async function fetchTasks() {
    const response = await fetch(API_BASE);
    const tasks = await response.json();
    renderTasks(tasks);
}

function formatCreatedAt(timestamp) {
    try {
        const date = new Date(timestamp);
        return date.toLocaleString("id-ID", {
            day: "2-digit",
            month: "short",
            year: "numeric",
            hour: "2-digit",
            minute: "2-digit",
        });
    } catch {
        return "-";
    }
}

function renderTasks(tasks) {
    tasksContainer.innerHTML = "";
    if (!tasks.length) {
        tasksContainer.innerHTML = `<div class="task-card"><p class="task-title">Belum ada tugas. Tambahkan tugas baru untuk mulai.</p></div>`;
        taskCounter.textContent = "0 tugas ditemukan.";
        return;
    }

    taskCounter.textContent = `${tasks.length} tugas total`;

    tasks.forEach((task) => {
        const card = document.createElement("article");
        card.className = `task-card${task.completed ? " completed" : ""}`;

        const checkbox = document.createElement("input");
        checkbox.type = "checkbox";
        checkbox.checked = task.completed;
        checkbox.className = "task-checkbox";
        checkbox.addEventListener("change", () => toggleTask(task.id, checkbox.checked));

        const info = document.createElement("div");
        info.innerHTML = `
            <p class="task-title${task.completed ? " completed" : ""}">${escapeHtml(task.title)}</p>
            <p class="task-meta">Ditambahkan: ${formatCreatedAt(task.created_at)}</p>
        `;

        const actions = document.createElement("div");
        actions.className = "task-actions";

        const deleteButton = document.createElement("button");
        deleteButton.type = "button";
        deleteButton.className = "icon-button";
        deleteButton.textContent = "Hapus";
        deleteButton.addEventListener("click", () => deleteTask(task.id));

        actions.appendChild(deleteButton);
        card.appendChild(checkbox);
        card.appendChild(info);
        card.appendChild(actions);

        tasksContainer.appendChild(card);
    });
}

function escapeHtml(text) {
    return text
        .replace(/&/g, "&amp;")
        .replace(/</g, "&lt;")
        .replace(/>/g, "&gt;")
        .replace(/"/g, "&quot;")
        .replace(/'/g, "&#039;");
}

async function addTask() {
    const title = taskInput.value.trim();
    if (!title) {
        taskInput.focus();
        return;
    }

    await fetch(API_BASE, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ title }),
    });

    taskInput.value = "";
    await fetchTasks();
}

async function toggleTask(id, completed) {
    await fetch(`${API_BASE}/${id}`, {
        method: "PUT",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ completed }),
    });
    await fetchTasks();
}

async function deleteTask(id) {
    if (!confirm("Hapus tugas ini?")) {
        return;
    }

    await fetch(`${API_BASE}/${id}`, { method: "DELETE" });
    await fetchTasks();
}

addButton.addEventListener("click", addTask);
taskInput.addEventListener("keydown", (event) => {
    if (event.key === "Enter") {
        addTask();
    }
});

fetchTasks();
