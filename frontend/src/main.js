import "./style.css";
import { createItem, deleteItem, listEvents, listItems } from "./api.js";

const apiUrl = import.meta.env.VITE_API_URL;
const appEnv = import.meta.env.VITE_APP_ENV;

const app = document.querySelector("#app");

app.innerHTML = `
  <header class="hero">
    <h1 class="brand">Verwaltung</h1>
    <p class="lead">
      Interne Projektverwaltung über FastAPI mit PostgreSQL
      (lokal / AWS RDS) und optionalen Event-Logs in MongoDB.
    </p>
    <span class="badge">Umgebung: ${appEnv} · API: ${apiUrl}</span>
  </header>

  <section class="panel">
    <h2>Neues Projekt</h2>
    <form id="create-form">
      <label>
        Name
        <input name="name" required maxlength="200" placeholder="Website Relaunch" />
      </label>
      <label>
        Verantwortlicher
        <input name="owner" required maxlength="120" placeholder="Anna Müller" />
      </label>
      <label>
        Status
        <select name="status">
          <option value="planned">planned</option>
          <option value="active">active</option>
          <option value="on_hold">on_hold</option>
          <option value="done">done</option>
        </select>
      </label>
      <button type="submit">Speichern</button>
    </form>
    <p class="error" id="form-error" hidden></p>
  </section>

  <section class="panel">
    <h2>Projekte</h2>
    <div id="items-table"></div>
  </section>

  <section class="panel">
    <h2>Letzte Events (MongoDB)</h2>
    <div id="events-list"></div>
  </section>
`;

const form = document.querySelector("#create-form");
const formError = document.querySelector("#form-error");
const itemsTable = document.querySelector("#items-table");
const eventsList = document.querySelector("#events-list");

function showError(message) {
  formError.hidden = !message;
  formError.textContent = message || "";
}

function renderItems(items) {
  if (!items.length) {
    itemsTable.innerHTML = `<p class="empty">Noch keine Projekte vorhanden.</p>`;
    return;
  }
  itemsTable.innerHTML = `
    <table>
      <thead>
        <tr>
          <th>ID</th>
          <th>Name</th>
          <th>Owner</th>
          <th>Status</th>
          <th></th>
        </tr>
      </thead>
      <tbody>
        ${items
          .map(
            (item) => `
          <tr>
            <td>${item.id}</td>
            <td>${escapeHtml(item.name)}</td>
            <td>${escapeHtml(item.owner)}</td>
            <td class="status">${escapeHtml(item.status)}</td>
            <td>
              <button class="danger" data-delete="${item.id}" type="button">Löschen</button>
            </td>
          </tr>`
          )
          .join("")}
      </tbody>
    </table>
  `;
  itemsTable.querySelectorAll("[data-delete]").forEach((btn) => {
    btn.addEventListener("click", async () => {
      try {
        await deleteItem(btn.dataset.delete);
        await refresh();
      } catch (err) {
        showError(err.message);
      }
    });
  });
}

function renderEvents(events) {
  if (!events.length) {
    eventsList.innerHTML = `<p class="empty">Keine Events (MongoDB offline oder leer).</p>`;
    return;
  }
  eventsList.innerHTML = `
    <table>
      <thead>
        <tr><th>Zeit</th><th>Event</th><th>User</th></tr>
      </thead>
      <tbody>
        ${events
          .map(
            (e) => `
          <tr>
            <td>${escapeHtml(e.timestamp || "")}</td>
            <td>${escapeHtml(e.event || "")}</td>
            <td>${escapeHtml(e.user || "")}</td>
          </tr>`
          )
          .join("")}
      </tbody>
    </table>
  `;
}

function escapeHtml(value) {
  return String(value)
    .replaceAll("&", "&amp;")
    .replaceAll("<", "&lt;")
    .replaceAll(">", "&gt;")
    .replaceAll('"', "&quot;");
}

async function refresh() {
  showError("");
  try {
    const items = await listItems();
    renderItems(items);
  } catch (err) {
    itemsTable.innerHTML = `<p class="error">${escapeHtml(err.message)}</p>`;
  }
  try {
    const events = await listEvents();
    renderEvents(events);
  } catch {
    renderEvents([]);
  }
}

form.addEventListener("submit", async (event) => {
  event.preventDefault();
  const data = Object.fromEntries(new FormData(form).entries());
  try {
    await createItem(data);
    form.reset();
    await refresh();
  } catch (err) {
    showError(err.message);
  }
});

refresh();
