const els = {
  input: document.querySelector("#searchInput"),
  button: document.querySelector("#searchButton"),
  resultArea: document.querySelector("#resultArea"),
  statusPanel: document.querySelector("#statusPanel"),
  tabs: Array.from(document.querySelectorAll(".mobile-tabs button")),
  progressPercent: document.querySelector("#progressPercent"),
  progressFill: document.querySelector("#progressFill"),
  progressDetail: document.querySelector("#progressDetail"),
  todayQueue: document.querySelector("#todayQueue"),
  productLibrary: document.querySelector("#productLibrary"),
  parameterLibrary: document.querySelector("#parameterLibrary"),
  advisorInput: document.querySelector("#advisorInput"),
  advisorButton: document.querySelector("#advisorButton"),
  advisorChips: document.querySelector("#advisorChips"),
  advisorResult: document.querySelector("#advisorResult"),
};

let currentProduct = null;
let activeTab = "product";

const learningLabels = {
  new: "待学习",
  learning: "学习中",
  reviewing: "复习中",
  mastered: "已掌握",
};

const documentLabels = {
  missing: "缺资料",
  needs_extraction: "待整理",
  ready: "有资料",
  customer_ready: "客户可发",
};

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

function renderAdvisor(advice) {
  const terms = (advice.search_terms || []).map((term) =>
    `<button type="button" data-advice-search="${escapeHtml(term)}">${escapeHtml(term)}</button>`
  ).join("");
  const secondary = (advice.secondary_families || []).length
    ? `<p class="advisor-secondary">备选：${escapeHtml(advice.secondary_families.join(" / "))}</p>`
    : "";
  const evidenceProfiles = advice.evidence_profiles || [];
  const missingParameters = advice.missing_parameters || [];
  const evidenceSection = evidenceProfiles.length
    ? `<section class="advisor-evidence">
        <b>资料证据</b>
        <div class="advisor-evidence-list">
          ${evidenceProfiles.map((profile) => {
            const counts = profileParameterCounts(profile);
            return `
              <button type="button" data-profile-id="${escapeHtml(profile.id || profile.profile_id || "")}">
                <strong>${escapeHtml(profile.material_name || "-")}</strong>
                <span>${escapeHtml([profile.supplier, profile.material_family].filter(Boolean).join(" / ") || "-")}</span>
                <i>${escapeHtml(counts.known)} 个已知参数</i>
              </button>`;
          }).join("")}
        </div>
      </section>`
    : "";
  const missingSection = missingParameters.length
    ? `<section class="advisor-missing">
        <b>待确认参数</b>
        <div>${missingParameters.map((item) => `<span class="state-chip doc-needs_extraction">${escapeHtml(item)}</span>`).join("")}</div>
      </section>`
    : "";
  els.advisorResult.innerHTML = `
    <article class="advisor-card">
      <div class="panel-head">
        <div>
          <span class="meta">ADVISOR</span>
          <strong>${escapeHtml(advice.primary_family)}</strong>
        </div>
        <span class="meta">Score ${escapeHtml(advice.score)}</span>
      </div>
      <p>${escapeHtml(advice.why)}</p>
      ${secondary}
      <div class="advisor-columns">
        <section><b>追问客户</b><ul>${(advice.questions || []).map((item) => `<li>${escapeHtml(item)}</li>`).join("")}</ul></section>
        <section><b>风险确认</b><ul>${(advice.risk_checks || []).map((item) => `<li>${escapeHtml(item)}</li>`).join("")}</ul></section>
        <section><b>产品库搜索</b><div class="advisor-term-list">${terms}</div></section>
      </div>
      ${evidenceSection}
      ${missingSection}
    </article>`;
}

async function runAdvisor(text = els.advisorInput.value.trim()) {
  els.advisorButton.disabled = true;
  setStatus("", "诊断中", text || "等待客户需求描述");
  try {
    const response = await fetch(`/api/advice?q=${encodeURIComponent(text)}`);
    const payload = await response.json();
    if (!response.ok) {
      throw new Error(payload.error || "客户需求诊断失败");
    }
    renderAdvisor(payload.advice);
    if (currentProduct && window.matchMedia("(max-width: 900px)").matches && activeTab === "customers") {
      renderProductMobile(currentProduct);
    }
    setStatus("ready", "诊断完成", payload.advice.primary_family);
  } catch (error) {
    setStatus("error", "诊断失败", error.message);
  } finally {
    els.advisorButton.disabled = false;
  }
}

async function loadAdvisorPresets() {
  try {
    const response = await fetch("/api/advice-presets");
    const payload = await response.json();
    if (!response.ok) {
      throw new Error(payload.error || "客户诊断预设读取失败");
    }
    const values = [...(payload.presets?.intents || []), ...(payload.presets?.problems || [])];
    els.advisorChips.innerHTML = values.map((item) =>
      `<button type="button" data-advice-chip="${escapeHtml(item)}">${escapeHtml(item)}</button>`
    ).join("");
  } catch (error) {
    els.advisorChips.innerHTML = "";
    setStatus("error", "预设读取失败", error.message);
  }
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

function learningControls(product) {
  const status = product.learning_status?.status || "new";
  return `
    <div class="learning-controls" data-learning-code="${escapeHtml(product.internal_code)}">
      ${["new", "learning", "reviewing", "mastered"].map((item) =>
        `<button type="button" class="${item === status ? "active" : ""}" data-learning-status="${item}">${escapeHtml(learningLabels[item])}</button>`
      ).join("")}
    </div>`;
}

async function loadLearningSummary() {
  try {
    const response = await fetch("/api/learning-summary");
    const payload = await response.json();
    const counts = payload.counts || {};
    const total = Object.values(counts).reduce((sum, value) => sum + Number(value || 0), 0);
    const mastered = Number(counts.mastered || 0);
    const percent = total ? Math.round((mastered / total) * 100) : 0;
    els.progressPercent.textContent = `${percent}%`;
    els.progressFill.style.width = `${percent}%`;
    els.progressDetail.textContent = `待学：${counts.new || 0} 个；复习：${counts.reviewing || 0} 个；已掌握：${counts.mastered || 0} 个。`;
    els.todayQueue.innerHTML = (payload.queue || []).slice(0, 4).map((item) =>
      `<button type="button" data-product-code="${escapeHtml(item.internal_code)}">${escapeHtml(item.internal_code)}<span>${escapeHtml(item.category || "-")}</span></button>`
    ).join("");
  } catch (error) {
    els.progressDetail.textContent = `进度读取失败：${error.message}`;
    els.todayQueue.innerHTML = "";
  }
}

async function loadProductLibrary(query = "") {
  try {
    const response = await fetch(`/api/products?q=${encodeURIComponent(query)}&limit=80`);
    const payload = await response.json();
    if (!response.ok) {
      throw new Error(payload.error || "产品库读取失败");
    }
    renderProductLibrary(payload.products || []);
  } catch (error) {
    els.productLibrary.innerHTML = `
      <article class="panel table-panel">
        <div class="panel-head"><strong>产品库</strong><span class="meta">ERROR</span></div>
        <p>${escapeHtml(error.message)}</p>
      </article>`;
  }
}

function renderProductLibrary(products) {
  if (!products.length) {
    els.productLibrary.innerHTML = `
      <article class="panel table-panel">
        <div class="panel-head"><strong>产品库</strong><span class="meta">0 项</span></div>
        <p>暂无产品数据。</p>
      </article>`;
    return;
  }
  els.productLibrary.innerHTML = `
    <article class="panel table-panel">
      <div class="panel-head">
        <strong>产品库</strong>
        <span class="meta">${products.length} 项</span>
      </div>
      <div class="product-table" role="table">
        <div class="product-row product-row-head" role="row">
          <span>编码</span><span>品名</span><span>分类</span><span>供应</span><span>规格</span><span>结存</span><span>资料</span><span>学习</span>
        </div>
        ${products.map((item) => {
          const docState = item.document_state || "missing";
          const learnState = item.learning_status?.status || "new";
          const spec = [item.pi_thickness, item.ad_thickness, item.width].filter(Boolean).join(" / ") || item.product_spec || "-";
          return `
            <button class="product-row" type="button" data-product-code="${escapeHtml(item.internal_code)}" role="row">
              <span><b>${escapeHtml(item.internal_code)}</b></span>
              <span>${escapeHtml(item.product_name)}</span>
              <span>${escapeHtml(item.category)}</span>
              <span>${escapeHtml(item.supplier || "-")}</span>
              <span>${escapeHtml(spec)}</span>
              <span>${escapeHtml(item.movement?.closing_qty ?? "-")}</span>
              <span><i class="state-chip doc-${escapeHtml(docState)}">${escapeHtml(documentLabels[docState] || docState)}</i></span>
              <span><i class="state-chip learn-${escapeHtml(learnState)}">${escapeHtml(learningLabels[learnState] || learnState)}</i></span>
            </button>`;
        }).join("")}
      </div>
    </article>`;
}

function profileId(profile) {
  return profile.id || profile.profile_id || profile.material_profile_id || profile.material_name || "";
}

function safeCount(value, fallback = 0) {
  if (value === undefined || value === null || value === "") return fallback;
  const number = Number(value);
  return Number.isFinite(number) ? number : fallback;
}

function profileParameterCounts(profile) {
  const source = profile.parameters || profile.known_parameters || profile.parameter_values || [];
  const parameters = Array.isArray(source)
    ? source
    : Object.entries(source).map(([name, value]) => ({ name, value }));
  const knownFallback = parameters.filter((item) =>
    item.value !== undefined && item.value !== null && item.value !== ""
  ).length;
  const known = safeCount(
    profile.parameter_summary?.known ?? profile.known_parameters_count ?? profile.known_count,
    knownFallback
  );
  const total = safeCount(
    profile.parameter_summary?.total ?? profile.total_parameters_count ?? profile.total_count ?? profile.parameter_count,
    parameters.length
  );
  return { known, total };
}

function reviewLabel(profile) {
  const status = profile.review_status || profile.status || "";
  return status === "reviewed" || status === "approved" || status === "已审核" ? "已审核" : "需确认";
}

function parameterStatusLabel(status, confidence = "") {
  if (status === "reviewed" || status === "approved" || status === "已审核") return "已审核";
  if (confidence === "low") return "需确认";
  const labels = {
    reviewed: "已审核",
    approved: "已审核",
    known: "已知",
    needs_review: "需确认",
    needs_correction: "需确认",
    unreviewed: "需确认",
    pending: "需确认",
    missing: "待补充",
  };
  return labels[status] || status || "需确认";
}

function normalizeParameters(profile) {
  const source = profile.parameters || profile.known_parameters || profile.parameter_values || [];
  if (Array.isArray(source)) return source;
  return Object.entries(source).map(([name, value]) => ({ name, value }));
}

async function loadMaterialProfiles(query = "") {
  const response = await fetch(`/api/material-profiles?q=${encodeURIComponent(query)}&limit=40`);
  const payload = await response.json();
  if (!response.ok) {
    throw new Error(payload.error || "材料参数库读取失败");
  }
  renderMaterialProfiles(payload.profiles || payload.material_profiles || []);
}

async function loadMaterialProfileDetail(id) {
  if (!id) return;
  const response = await fetch(`/api/material-profile?id=${encodeURIComponent(id)}`);
  const payload = await response.json();
  if (!response.ok) {
    throw new Error(payload.error || "材料参数详情读取失败");
  }
  renderMaterialProfileDetail(payload.profile || payload.material_profile || payload);
}

function renderMaterialProfiles(profiles) {
  if (!profiles.length) {
    els.parameterLibrary.innerHTML = `
      <article class="panel table-panel">
        <div class="panel-head"><strong>材料参数库</strong><span class="meta">待导入</span></div>
        <p>导入有沢资料和奥科泰/科泰顺资料后，这里会显示材料参数卡。</p>
      </article>`;
    return;
  }
  els.parameterLibrary.innerHTML = `
    <article class="panel parameter-board">
      <div class="panel-head">
        <strong>材料参数库</strong>
        <span class="meta">${profiles.length} 项</span>
      </div>
      <div class="parameter-grid">
        ${profiles.map((profile) => {
          const counts = profileParameterCounts(profile);
          const reviewed = reviewLabel(profile) === "已审核";
          return `
            <button class="parameter-card" type="button" data-profile-id="${escapeHtml(profileId(profile))}">
              <span class="meta">${escapeHtml([profile.supplier, profile.material_family].filter(Boolean).join(" / ") || "材料")}</span>
              <strong>${escapeHtml(profile.material_name || profile.name || "-")}</strong>
              <span>${escapeHtml(counts.known)} / ${escapeHtml(counts.total)} 参数</span>
              <i class="state-chip ${reviewed ? "learn-mastered" : "doc-needs_extraction"}">${reviewed ? "已审核" : "需确认"}</i>
            </button>`;
        }).join("")}
      </div>
    </article>`;
}

function renderMaterialProfileDetail(profile) {
  const parameters = normalizeParameters(profile);
  const sources = profile.source_documents || profile.sources || [];
  const counts = profileParameterCounts({ ...profile, parameters });
  els.parameterLibrary.innerHTML = `
    <article class="panel parameter-detail">
      <div class="panel-head">
        <div>
          <span class="meta">${escapeHtml([profile.supplier, profile.material_family].filter(Boolean).join(" / ") || "MATERIAL")}</span>
          <h2>${escapeHtml(profile.material_name || profile.name || "-")}</h2>
          <p>${escapeHtml(counts.known)} / ${escapeHtml(counts.total)} 个参数 · ${escapeHtml(reviewLabel(profile))}</p>
        </div>
        <button class="doc-action" type="button" data-load-parameters>返回列表</button>
      </div>
      <div class="parameter-table-wrap">
        <table class="parameter-table">
          <thead>
            <tr><th>参数</th><th>值</th><th>状态</th><th>来源</th></tr>
          </thead>
          <tbody>
            ${parameters.length ? parameters.map((item) => {
              const name = item.label_zh || item.parameter_key || item.name || item.parameter || item.parameter_name || item.key || "-";
              const unit = item.unit ? ` ${item.unit}` : "";
              const value = item.value ?? item.parameter_value ?? item.raw_value ?? "-";
              const status = item.review_status || item.status || "";
              const statusLabel = parameterStatusLabel(status, item.confidence);
              const source = item.source_file || item.source_path || item.source || item.source_document || item.file_name || item.document_name || "-";
              return `
                <tr>
                  <td>${escapeHtml(name)}</td>
                  <td>${escapeHtml(`${value}${unit}`)}</td>
                  <td><span class="state-chip ${statusLabel === "待补充" ? "doc-missing" : statusLabel === "已审核" ? "doc-ready" : "doc-needs_extraction"}">${escapeHtml(statusLabel)}</span></td>
                  <td>${escapeHtml(source)}</td>
                </tr>`;
            }).join("") : `<tr><td colspan="4">暂无参数明细，等待资料抽取。</td></tr>`}
          </tbody>
        </table>
      </div>
      ${sources.length ? `
        <div class="parameter-sources">
          <strong>来源文件</strong>
          <ul>${sources.slice(0, 6).map((source) =>
            `<li>${escapeHtml([
              source.file_name || source.document_name || source.name || source,
              source.document_type,
              source.status,
            ].filter(Boolean).join(" / "))}</li>`
          ).join("")}</ul>
        </div>` : ""}
    </article>`;
}

async function loadProductLibraryRow(code) {
  const response = await fetch(`/api/products?q=${encodeURIComponent(code)}&limit=10`);
  const payload = await response.json();
  return (payload.products || []).find((item) => item.internal_code === code) || null;
}

async function loadProductByCode(code) {
  const [detailResponse, libraryRow] = await Promise.all([
    fetch(`/api/product?code=${encodeURIComponent(code)}`),
    loadProductLibraryRow(code),
  ]);
  const payload = await detailResponse.json();
  if (payload.product) {
    const product = { ...libraryRow, ...payload.product };
    product.learning_status = libraryRow?.learning_status || payload.product.learning_status || { status: "new" };
    product.document_state = libraryRow?.document_state || payload.product.document_state || "missing";
    renderProduct(product);
    setStatus("ready", "已载入产品", `${product.internal_code} · ${product.category}`);
  }
}

async function setLearningStatus(code, status) {
  const response = await fetch(`/api/set-learning-status?code=${encodeURIComponent(code)}&status=${encodeURIComponent(status)}`);
  const payload = await response.json();
  if (!payload.ok) {
    setStatus("error", "学习状态失败", payload.error || "状态无效");
    return;
  }
  await loadProductByCode(code);
  await loadProductLibrary(els.input.value.trim());
  await loadLearningSummary();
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
      ${learningControls(product)}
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
        ${learningControls(product)}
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
      </article>
      ${els.advisorResult.innerHTML ? `<article class="panel insight-card mobile-advisor-result">${els.advisorResult.innerHTML}</article>` : ""}`,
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
    await loadProductLibrary();
    await loadMaterialProfiles().catch(() => {});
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
    const libraryRow = await loadProductLibraryRow(payload.results[0].internal_code);
    const product = { ...libraryRow, ...payload.results[0] };
    product.learning_status = libraryRow?.learning_status || payload.results[0].learning_status || { status: "new" };
    product.document_state = libraryRow?.document_state || payload.results[0].document_state || "missing";
    renderProduct(product);
    setStatus("ready", "已找到产品", `${product.internal_code} · ${product.category}`);
  } catch (error) {
    renderEmpty(error.message);
    setStatus("error", "查询失败", error.message);
  } finally {
    await loadProductLibrary(query);
    await loadMaterialProfiles(query).catch(() => {});
    els.button.disabled = false;
  }
}

els.button.addEventListener("click", search);
els.input.addEventListener("keydown", (event) => {
  if (event.key === "Enter") search();
});
els.advisorButton.addEventListener("click", () => runAdvisor());
els.advisorInput.addEventListener("keydown", (event) => {
  if (event.key === "Enter" && (event.ctrlKey || event.metaKey)) runAdvisor();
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

document.addEventListener("click", async (event) => {
  const adviceChip = event.target.closest("[data-advice-chip]");
  const adviceSearch = event.target.closest("[data-advice-search]");
  const learningButton = event.target.closest("[data-learning-status]");
  const productButton = event.target.closest("[data-product-code]");
  const profileButton = event.target.closest("[data-profile-id]");
  const loadParametersButton = event.target.closest("[data-load-parameters]");
  try {
    if (profileButton) {
      await loadMaterialProfileDetail(profileButton.dataset.profileId);
      return;
    }
    if (loadParametersButton) {
      await loadMaterialProfiles(els.input.value.trim());
      return;
    }
    if (adviceChip) {
      els.advisorInput.value = `${els.advisorInput.value} ${adviceChip.dataset.adviceChip}`.trim();
      await runAdvisor();
      return;
    }
    if (adviceSearch) {
      els.input.value = adviceSearch.dataset.adviceSearch;
      await search();
      await loadProductLibrary(adviceSearch.dataset.adviceSearch);
      await loadMaterialProfiles(adviceSearch.dataset.adviceSearch).catch(() => {});
      return;
    }
    if (learningButton) {
      const container = learningButton.closest("[data-learning-code]");
      if (container) {
        await setLearningStatus(container.dataset.learningCode, learningButton.dataset.learningStatus);
      }
      return;
    }
    if (productButton) {
      await loadProductByCode(productButton.dataset.productCode);
    }
  } catch (error) {
    setStatus("error", "产品操作失败", error.message);
  }
});

loadLearningSummary();
loadProductLibrary();
loadMaterialProfiles().catch(() => {});
loadAdvisorPresets();
