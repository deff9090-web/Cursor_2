const $ = (sel) => document.querySelector(sel);
const $$ = (sel) => document.querySelectorAll(sel);

const loader = $("#loader");
const toast = $("#toast");
const resultsPlaceholder = $("#results-placeholder");
const resultsContent = $("#results-content");

let selectedFile = null;

function showLoader(show) {
  loader.hidden = !show;
}

function showToast(message, type = "error") {
  toast.textContent = message;
  toast.className = "toast" + (type === "success" ? " toast--success" : "");
  toast.hidden = false;
  setTimeout(() => { toast.hidden = true; }, 4000);
}

function showResults(html) {
  resultsPlaceholder.hidden = true;
  resultsContent.hidden = false;
  resultsContent.innerHTML = html;
}

function hideResults() {
  resultsPlaceholder.hidden = false;
  resultsContent.hidden = true;
  resultsContent.innerHTML = "";
}

function renderList(title, items) {
  if (!items || !items.length) return "";
  return `
    <div class="result-block">
      <h3>${title}</h3>
      <ul class="result-list">${items.map((i) => `<li>${escapeHtml(i)}</li>`).join("")}</ul>
    </div>`;
}

function escapeHtml(str) {
  const div = document.createElement("div");
  div.textContent = str;
  return div.innerHTML;
}

function renderTextAnalysis(data) {
  return `
    <div class="result-block">
      <h3>Резюме</h3>
      <p>${escapeHtml(data.summary)}</p>
    </div>
    <div class="result-block">
      <h3>Оценки контента</h3>
      <div class="score-row">
        <div class="score-badge"><span>${data.design_score ?? "—"}</span> / 10 <small>дизайн текста</small></div>
        <div class="score-badge score-badge--alt"><span>${data.animation_potential ?? "—"}</span> / 10 <small>анимация</small></div>
      </div>
      ${data.animation_notes ? `<p style="margin-top:12px">${escapeHtml(data.animation_notes)}</p>` : ""}
    </div>
    ${renderList("Сильные стороны", data.strengths)}
    ${renderList("Слабые стороны", data.weaknesses)}
    ${renderList("Уникальные предложения", data.unique_offers)}
    ${renderList("Рекомендации", data.recommendations)}
  `;
}

function renderImageAnalysis(data) {
  const designScore = data.design_score ?? data.visual_style_score;
  return `
    <div class="result-block">
      <h3>Описание</h3>
      <p>${escapeHtml(data.description)}</p>
    </div>
    <div class="result-block">
      <h3>Оценка визуального стиля</h3>
      <div class="score-row">
        <div class="score-badge"><span>${designScore ?? "—"}</span> / 10 <small>design_score</small></div>
        <div class="score-badge score-badge--alt"><span>${data.animation_potential ?? "—"}</span> / 10 <small>анимация</small></div>
      </div>
      <p style="margin-top:12px">${escapeHtml(data.visual_style_assessment)}</p>
      ${data.animation_notes ? `<p style="margin-top:8px"><strong>Идеи для motion:</strong> ${escapeHtml(data.animation_notes)}</p>` : ""}
    </div>
    ${renderList("Маркетинговые инсайты", data.marketing_insights)}
    <div class="result-block">
      <h3>Цветовая палитра</h3>
      <div class="color-chips">
        ${(data.color_palette || []).map((c) => `<span class="color-chip">${escapeHtml(c)}</span>`).join("")}
      </div>
    </div>
    ${renderList("Рекомендации", data.suggestions)}
  `;
}

function renderParseResult(data) {
  const p = data.parsed;
  return `
    <div class="result-block">
      <h3>Извлечённые данные</h3>
      <dl class="parsed-meta">
        <dt>URL</dt><dd>${escapeHtml(data.url)}</dd>
        <dt>Title</dt><dd>${escapeHtml(p.title)}</dd>
        <dt>H1</dt><dd>${escapeHtml(p.h1)}</dd>
        <dt>Первый абзац</dt><dd>${escapeHtml(p.first_paragraph)}</dd>
      </dl>
    </div>
    <div class="result-block"><h3>AI-анализ</h3></div>
    ${renderTextAnalysis(data.analysis)}
  `;
}

async function apiPost(url, body, isForm = false) {
  const opts = { method: "POST" };
  if (isForm) {
    opts.body = body;
  } else {
    opts.headers = { "Content-Type": "application/json" };
    opts.body = JSON.stringify(body);
  }
  const res = await fetch(url, opts);
  const data = await res.json();
  if (!res.ok) {
    throw new Error(data.detail || `HTTP ${res.status}`);
  }
  return data;
}

async function analyzeText() {
  const text = $("#text-input").value.trim();
  if (text.length < 10) {
    showToast("Введите текст не менее 10 символов");
    return;
  }
  showLoader(true);
  try {
    const data = await apiPost("/analyze_text", { text });
    showResults(renderTextAnalysis(data));
    showToast("Анализ текста завершён", "success");
  } catch (err) {
    showToast(err.message);
  } finally {
    showLoader(false);
  }
}

async function analyzeImage() {
  if (!selectedFile) {
    showToast("Выберите изображение");
    return;
  }
  showLoader(true);
  try {
    const form = new FormData();
    form.append("file", selectedFile);
    const data = await apiPost("/analyze_image", form, true);
    showResults(renderImageAnalysis(data));
    showToast("Анализ изображения завершён", "success");
  } catch (err) {
    showToast(err.message);
  } finally {
    showLoader(false);
  }
}

async function parseUrl() {
  const url = $("#url-input").value.trim();
  if (!url) {
    showToast("Введите URL");
    return;
  }
  showLoader(true);
  try {
    const data = await apiPost("/parse_demo", { url });
    showResults(renderParseResult(data));
    showToast("Парсинг и анализ завершены", "success");
  } catch (err) {
    showToast(err.message);
  } finally {
    showLoader(false);
  }
}

async function loadHistory() {
  try {
    const data = await fetch("/history").then((r) => r.json());
    const list = $("#history-list");
    if (!data.entries || !data.entries.length) {
      list.innerHTML = '<p class="empty-state">История пуста</p>';
      return;
    }
    list.innerHTML = data.entries
      .map(
        (e) => `
        <div class="history-item" data-id="${e.id}">
          <div class="history-item__type">${typeLabel(e.type)}</div>
          <div class="history-item__preview">${escapeHtml(e.input_preview)}</div>
          <div class="history-item__time">${formatDate(e.timestamp)}</div>
        </div>`
      )
      .join("");

    list.querySelectorAll(".history-item").forEach((el, idx) => {
      el.addEventListener("click", () => showHistoryEntry(data.entries[idx]));
    });
  } catch (err) {
    showToast("Не удалось загрузить историю");
  }
}

function typeLabel(type) {
  return { text: "Текст", image: "Изображение", parse: "Парсинг URL" }[type] || type;
}

function formatDate(iso) {
  return new Date(iso).toLocaleString("ru-RU");
}

function showHistoryEntry(entry) {
  const r = entry.full_result;
  if (entry.type === "text") showResults(renderTextAnalysis(r));
  else if (entry.type === "image") showResults(renderImageAnalysis(r));
  else if (entry.type === "parse") showResults(renderParseResult(r));
}

function setupTabs() {
  $$(".tab").forEach((tab) => {
    tab.addEventListener("click", () => {
      $$(".tab").forEach((t) => t.classList.remove("tab--active"));
      tab.classList.add("tab--active");
      const name = tab.dataset.tab;
      $$(".panel").forEach((p) => p.classList.remove("panel--active"));
      $(`#panel-${name}`).classList.add("panel--active");
      if (name === "history") loadHistory();
    });
  });
}

function setupImageUpload() {
  const zone = $("#upload-zone");
  const input = $("#image-input");
  const preview = $("#image-preview");
  const placeholder = $("#upload-placeholder");
  const btnAnalyze = $("#btn-analyze-image");

  $("#btn-browse").addEventListener("click", (e) => {
    e.stopPropagation();
    input.click();
  });

  zone.addEventListener("click", () => input.click());

  zone.addEventListener("dragover", (e) => {
    e.preventDefault();
    zone.classList.add("upload-zone--dragover");
  });

  zone.addEventListener("dragleave", () => {
    zone.classList.remove("upload-zone--dragover");
  });

  zone.addEventListener("drop", (e) => {
    e.preventDefault();
    zone.classList.remove("upload-zone--dragover");
    const file = e.dataTransfer.files[0];
    if (file && file.type.startsWith("image/")) setFile(file);
  });

  input.addEventListener("change", () => {
    if (input.files[0]) setFile(input.files[0]);
  });

  function setFile(file) {
    selectedFile = file;
    btnAnalyze.disabled = false;
    placeholder.hidden = true;
    preview.hidden = false;
    preview.src = URL.createObjectURL(file);
  }
}

$("#btn-analyze-text").addEventListener("click", analyzeText);
$("#btn-analyze-image").addEventListener("click", analyzeImage);
$("#btn-parse").addEventListener("click", parseUrl);
$("#btn-refresh-history").addEventListener("click", loadHistory);

setupTabs();
setupImageUpload();
