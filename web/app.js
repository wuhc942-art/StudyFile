const els = {
  input: document.querySelector("#searchInput"),
  button: document.querySelector("#searchButton"),
  resultArea: document.querySelector("#resultArea"),
  statusPanel: document.querySelector("#statusPanel"),
  tabs: Array.from(document.querySelectorAll(".mobile-tabs button")),
};

let currentProduct = null;
let activeTab = "product";

function escapeHtml(value) {
  return String(value ?? "")
    .replaceAll("&", "&amp;")
    .replaceAll("<", "&lt;")
    .replaceAll(">", "&gt;")
    .replaceAll('"', "&quot;");
}

function setStatus(kind, title, detail) {
  els.statusPanel.className = `status-panel ${kind || ""}`.trim();
  els.statusPanel.innerHTML = `<strong>${escapeHtml(title)}</strong><span>${escapeHtml(detail || "")}</span>`;
}

function renderEmpty(message) {
  els.resultArea.innerHTML = `
    <article class="panel product-card">
      <div class="panel-head">
        <div>
          <span class="meta">PRODUCT</span>
          <h1>没有结果</h1>
          <p>${escapeHtml(message)}</p>
        </div>
      </div>
    </article>
  `;
}

function renderDocumentResults(query, documents) {
  els.resultArea.innerHTML = `
    <article class="panel">
      <div class="panel-head">
        <div>
          <span class="meta">DOCUMENTS</span>
          <h1>资料结果</h1>
          <p>${escapeHtml(query)} · ${documents.length} 项</p>
        </div>
      </div>
      <div class="doc-grid">
        ${documents.map((doc) => {
          const tone = doc.customer_ready === "true" ? "ready" : (doc.status === "ready" ? "warning" : "error");
          const label = doc.customer_ready === "true" ? "客户可发" : (doc.status === "ready" ? "待标记" : doc.status);
          return `
            <div class="doc-tile ${tone}">
              <b>${escapeHtml(doc.document_type)}</b><br>
              <span>${escapeHtml(doc.file_name)} · ${escapeHtml(label)}</span>
              <div class="doc-actions">
                <button class="doc-action" type="button" data-doc-open="${escapeHtml(doc.document_id)}">打开</button>
                <button class="doc-action" type="button" data-doc-ready="${escapeHtml(doc.document_id)}">标记可发</button>
              </div>
            </div>`;
        }).join("")}
      </div>
    </article>
  `;
}

function metric(label, value) {
  return `<div class="metric"><span>${escapeHtml(label)}</span><br><b>${escapeHtml(value ?? "-")}</b></div>`;
}

function documentTiles(product) {
  const documents = product.documents || [];
  if (!documents.length) {
    return `<div class="doc-tile error"><b>× 资料</b><br><span>未关联</span></div>`;
  }
  return documents.map((doc) => {
    const tone = doc.customer_ready === "true" ? "ready" : (doc.status === "ready" ? "warning" : "error");
    const label = doc.customer_ready === "true" ? "客户可发" : (doc.status === "ready" ? "待标记" : "需确认");
    const readyAction = doc.customer_ready === "true"
      ? ""
      : `<button class="doc-action" type="button" data-doc-ready="${escapeHtml(doc.document_id)}">标记可发</button>`;
    return `
      <div class="doc-tile ${tone}">
        <b>${escapeHtml(doc.document_type)}</b><br>
        <span>${escapeHtml(label)}</span>
        <div class="doc-actions">
          <button class="doc-action" type="button" data-doc-open="${escapeHtml(doc.document_id)}">打开</button>
          ${readyAction}
        </div>
      </div>`;
  }).join("");
}

function renderProductDesktop(product) {
  const movement = product.movement || {};
  const learning = product.learning || {};
  els.resultArea.innerHTML = `
    <article class="panel product-card">
      <div class="panel-head">
        <div>
          <span class="meta">PRODUCT</span>
          <h1>${escapeHtml(product.internal_code)}</h1>
          <p>${escapeHtml(product.product_name)}</p>
        </div>
        <div>
          <span class="badge">${escapeHtml(product.category)}</span>
        </div>
      </div>
      <div class="metric-grid">
        ${metric("PI", product.pi_thickness)}
        ${metric("AD", product.ad_thickness)}
        ${metric("宽度", product.width)}
        ${metric("供应", product.supplier || "-")}
      </div>
      <p style="margin-top:10px">${escapeHtml(product.product_spec)}</p>
    </article>

    <article class="panel">
      <div class="panel-head"><strong>库存 / 出货</strong><span class="meta">${escapeHtml(movement.period || "")}</span></div>
      <div class="metric-grid">
        ${metric("上月", movement.opening_qty)}
        ${metric("进货", movement.in_qty)}
        ${metric("出货", movement.out_qty)}
        ${metric("结存", movement.closing_qty)}
      </div>
    </article>

    <article class="panel">
      <div class="panel-head"><strong>资料状态矩阵</strong><span class="meta">${escapeHtml((product.documents || []).length)} 项</span></div>
      <div class="doc-grid">${documentTiles(product)}</div>
    </article>

    <article class="panel insight-card" data-mobile-tab="learning">
      <strong>▣ 学习解释</strong>
      <p>${escapeHtml(learning.summary || "暂无学习卡片。")}</p>
    </article>

    <article class="panel insight-card" data-mobile-tab="customers">
      <strong>◇ 销售话术</strong>
      <p>${escapeHtml(learning.sales_talk || "先确认客户用途、规格参数和资料要求。")}</p>
    </article>

    <article class="panel insight-card" data-mobile-tab="documents">
      <strong>▲ 下一步</strong>
      <p>补齐资料状态，学习同系列产品差异。</p>
    </article>
  `;
}

function renderProductMobile(product) {
  const movement = product.movement || {};
  const learning = product.learning || {};
  const panels = {
    product: `
      <article class="panel product-card">
        <div class="panel-head">
          <div>
            <span class="meta">PRODUCT</span>
            <h1>${escapeHtml(product.internal_code)}</h1>
            <p>${escapeHtml(product.product_name)}</p>
          </div>
          <span class="badge">${escapeHtml(product.category)}</span>
        </div>
        <div class="metric-grid">
          ${metric("PI", product.pi_thickness)}
          ${metric("AD", product.ad_thickness)}
          ${metric("库存", movement.closing_qty)}
          ${metric("资料", `${(product.documents || []).length} 项`)}
        </div>
      </article>`,
    learning: `
      <article class="panel insight-card">
        <strong>▣ 学习解释</strong>
        <p>${escapeHtml(learning.summary || "暂无学习卡片。")}</p>
      </article>
      <article class="panel insight-card">
        <strong>◇ 销售话术</strong>
        <p>${escapeHtml(learning.sales_talk || "先确认客户用途、规格参数和资料要求。")}</p>
      </article>`,
    documents: `
      <article class="panel">
        <div class="panel-head"><strong>资料状态矩阵</strong><span class="meta">${escapeHtml((product.documents || []).length)} 项</span></div>
        <div class="doc-grid">${documentTiles(product)}</div>
      </article>`,
    customers: `
      <article class="panel insight-card">
        <strong>▲ 下一步</strong>
        <p>补齐资料状态，学习同系列产品差异。后续会接入客户发货画像。</p>
      </article>`,
  };
  els.resultArea.innerHTML = panels[activeTab] || panels.product;
}

function renderProduct(product) {
  currentProduct = product;
  if (window.matchMedia("(max-width: 900px)").matches) {
    renderProductMobile(product);
  } else {
    renderProductDesktop(product);
  }
}

async function search() {
  const query = els.input.value.trim();
  if (!query) {
    renderEmpty("请输入内部编码、型号、规格或资料关键词。");
    return;
  }
  els.button.disabled = true;
  setStatus("", "查询中", query);
  try {
    const response = await fetch(`/api/search?q=${encodeURIComponent(query)}`);
    const payload = await response.json();
    if (!payload.results || !payload.results.length) {
      if (payload.documents && payload.documents.length) {
        currentProduct = null;
        renderDocumentResults(query, payload.documents);
        setStatus("ready", "已找到资料", `${payload.documents.length} 项资料匹配 ${query}`);
        return;
      }
      currentProduct = null;
      renderEmpty(`没有找到：${query}`);
      setStatus("error", "没有结果", "请确认已经导入库存表，或换一个编码/型号关键词。");
      return;
    }
    renderProduct(payload.results[0]);
    setStatus("ready", "已找到产品", `${payload.results[0].internal_code} · ${payload.results[0].category}`);
  } catch (error) {
    renderEmpty(error.message);
    setStatus("error", "查询失败", error.message);
  } finally {
    els.button.disabled = false;
  }
}

els.button.addEventListener("click", search);
els.input.addEventListener("keydown", (event) => {
  if (event.key === "Enter") search();
});

els.tabs.forEach((tab) => {
  tab.addEventListener("click", () => {
    activeTab = tab.dataset.tab;
    els.tabs.forEach((item) => item.classList.toggle("active", item === tab));
    if (currentProduct) renderProduct(currentProduct);
  });
});

window.addEventListener("resize", () => {
  if (currentProduct) renderProduct(currentProduct);
});

els.resultArea.addEventListener("click", async (event) => {
  const openButton = event.target.closest("[data-doc-open]");
  const readyButton = event.target.closest("[data-doc-ready]");
  try {
    if (openButton) {
      const id = openButton.dataset.docOpen;
      const response = await fetch(`/api/open-document?id=${encodeURIComponent(id)}`);
      const payload = await response.json();
      setStatus(payload.ok ? "ready" : "error", payload.ok ? "已打开资料" : "打开失败", payload.file_path || payload.error);
    }
    if (readyButton) {
      const id = readyButton.dataset.docReady;
      const response = await fetch(`/api/mark-document-ready?id=${encodeURIComponent(id)}&ready=true`);
      const payload = await response.json();
      setStatus(payload.ok ? "ready" : "error", payload.ok ? "已标记客户可发" : "标记失败", `资料 ID ${id}`);
      if (currentProduct) search();
    }
  } catch (error) {
    setStatus("error", "资料操作失败", error.message);
  }
});
