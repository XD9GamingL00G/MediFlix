(function () {
  const API_BASE = (typeof window !== "undefined" && window.MEDIFLIX_API) || "";

  const $ = (sel) => document.querySelector(sel);
  const form = $("#search-form");
  const input = $("#med-input");
  const status = $("#status");
  const resultSection = $("#result-section");
  const resultCard = $("#result-card");
  const listSection = $("#list-section");
  const medList = $("#med-list");
  const listLink = $("#list-link");
  const closeList = $("#close-list");

  function apiUrl(path) {
    return API_BASE.replace(/\/$/, "") + path;
  }

  function setStatus(msg, isError) {
    status.textContent = msg || "";
    status.classList.toggle("error", !!isError);
  }

  function renderResult(data) {
    const high = data.confidence === "High";
    if (!high && !data.name) {
      resultCard.innerHTML =
        '<p class="confidence low">Not found</p><p>No medication matched that name. Try the list of available names or check spelling.</p>';
      resultSection.classList.remove("hidden");
      return;
    }

    const esc = (s) =>
      String(s)
        .replace(/&/g, "&amp;")
        .replace(/</g, "&lt;")
        .replace(/>/g, "&gt;");

    const listItems = (arr) =>
      (arr || []).map((x) => `<li>${esc(x)}</li>`).join("");

    resultCard.innerHTML = `
      <span class="confidence ${high ? "high" : "low"}">${esc(data.confidence || "")} confidence</span>
      <h3>${esc(data.name || "—")}</h3>
      <p>${esc(data.what_it_is || "")}</p>
      <p class="section-title">Common uses</p>
      <ul>${listItems(data.what_people_use_it_for)}</ul>
      <p class="section-title">Common side effects</p>
      <ul>${listItems(data.common_side_effects)}</ul>
      <p class="section-title">Important notes</p>
      <ul>${listItems(data.important_notes)}</ul>
    `;
    const disc = $("#disclaimer");
    if (disc && data.disclaimer) disc.textContent = data.disclaimer;
    resultSection.classList.remove("hidden");
  }

  form.addEventListener("submit", async (e) => {
    e.preventDefault();
    const name = input.value.trim();
    if (name.length < 2) {
      setStatus("Enter at least 2 characters.", true);
      return;
    }
    setStatus("Searching…");
    resultSection.classList.add("hidden");
    try {
      const url =
        apiUrl("/medication") +
        "?medication_name=" +
        encodeURIComponent(name);
      const res = await fetch(url);
      if (!res.ok) throw new Error("Request failed: " + res.status);
      const data = await res.json();
      setStatus("");
      renderResult(data);
    } catch (err) {
      setStatus(
        "Could not reach the API. If you are on GitHub Pages, set window.MEDIFLIX_API to your backend URL in index.html.",
        true
      );
      console.error(err);
    }
  });

  async function loadList() {
    medList.innerHTML = "";
    try {
      const res = await fetch(apiUrl("/medications"));
      if (!res.ok) throw new Error(res.status);
      const data = await res.json();
      const items = data.medications || [];
      items.forEach((m) => {
        const li = document.createElement("li");
        li.innerHTML = `<strong>${escapeHtml(m.name)}</strong> <span>(${escapeHtml(m.key)})</span>`;
        medList.appendChild(li);
      });
      listSection.classList.remove("hidden");
      resultSection.classList.add("hidden");
    } catch (e) {
      setStatus("Could not load medication list.", true);
    }
  }

  function escapeHtml(s) {
    const d = document.createElement("div");
    d.textContent = s;
    return d.innerHTML;
  }

  listLink.addEventListener("click", (e) => {
    e.preventDefault();
    loadList();
  });

  closeList.addEventListener("click", () => {
    listSection.classList.add("hidden");
  });
})();
