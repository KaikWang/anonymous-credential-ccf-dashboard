const state = {
  data: null,
  globalSearch: "",
  type: "all",
  level: "all",
  page: 1,
  pageSize: 6,
  titleLang: "en",
  openVenues: new Set(),
  venueQueries: {},
  venueSorts: {},
};

const $ = (selector) => document.querySelector(selector);

function escapeHtml(value) {
  return String(value ?? "")
    .replaceAll("&", "&amp;")
    .replaceAll("<", "&lt;")
    .replaceAll(">", "&gt;")
    .replaceAll('"', "&quot;")
    .replaceAll("'", "&#039;");
}

function textMatch(paper, query) {
  if (!query) return true;
  const haystack = [
    paper.title,
    paper.titleZh || "",
    paper.abstract,
    paper.venue,
    paper.venueShort,
    paper.authors.join(" "),
    paper.keywords.join(" "),
    paper.year,
  ]
    .join(" ")
    .toLowerCase();
  return haystack.includes(query.toLowerCase());
}

function venuePapers(venue) {
  return state.data.papers.filter((paper) => paper.venueId === venue.id && textMatch(paper, state.globalSearch));
}

function filteredVenues() {
  return state.data.venues
    .filter((venue) => state.type === "all" || venue.type === state.type)
    .filter((venue) => state.level === "all" || venue.ccfLevel === state.level)
    .map((venue) => ({ ...venue, visiblePapers: venuePapers(venue) }))
    .filter((venue) => venue.visiblePapers.length > 0)
    .sort((a, b) => b.visiblePapers.length - a.visiblePapers.length || a.short.localeCompare(b.short));
}

function renderStats(venues) {
  const papers = venues.flatMap((venue) => venue.visiblePapers);
  const years = [...new Set(papers.map((paper) => paper.year).filter(Boolean))].sort();
  $("#heroStats").innerHTML = [
    ["论文", papers.length],
    ["期刊/会议", venues.length],
    ["年份", years.length ? `${years[0]}-${years[years.length - 1]}` : "0"],
    ["数据源", state.data.paperSource],
  ]
    .map(([label, value]) => `<div class="stat"><strong>${value}</strong><span>${label}</span></div>`)
    .join("");
}

function renderRank(venues) {
  const max = Math.max(1, ...venues.map((venue) => venue.visiblePapers.length));
  $("#leaderLabel").textContent = venues[0] ? `${venues[0].short} 最多：${venues[0].visiblePapers.length} 篇` : "";
  $("#rankChart").innerHTML = venues
    .map(
      (venue) => `
        <div class="barRow">
          <strong>${venue.short}</strong>
          <div class="barTrack"><div class="barFill" style="width:${(venue.visiblePapers.length / max) * 100}%"></div></div>
          <span>${venue.visiblePapers.length}</span>
        </div>
      `,
    )
    .join("");
}

function renderTrend(venues) {
  const years = ["2024", "2025", "2026"];
  const totals = Object.fromEntries(years.map((year) => [year, 0]));
  venues.forEach((venue) => {
    venue.visiblePapers.forEach((paper) => {
      if (totals[String(paper.year)] !== undefined) totals[String(paper.year)] += 1;
    });
  });
  const max = Math.max(1, ...Object.values(totals));
  $("#trendChart").innerHTML = `
    <div class="trendGrid">
      ${years
        .map(
          (year) => `
            <div class="trendCard">
              <strong>${year}</strong>
              <div class="spark"><i style="height:${Math.max(8, (totals[year] / max) * 54)}px"></i></div>
              <span>${totals[year]} 篇</span>
            </div>
          `,
        )
        .join("")}
    </div>
  `;
}

function sortPapers(papers, sortKey) {
  const sorted = [...papers];
  if (sortKey === "oldest") sorted.sort((a, b) => a.date.localeCompare(b.date));
  if (sortKey === "newest") sorted.sort((a, b) => b.date.localeCompare(a.date));
  if (sortKey === "title") sorted.sort((a, b) => shownTitle(a).localeCompare(shownTitle(b)));
  if (sortKey === "cited") sorted.sort((a, b) => b.citedBy - a.citedBy);
  return sorted;
}

function shownTitle(paper) {
  return state.titleLang === "zh" ? paper.titleZh || paper.title : paper.title;
}

function renderVenue(venue) {
  const open = state.openVenues.has(venue.id);
  const query = state.venueQueries[venue.id] || "";
  const sort = state.venueSorts[venue.id] || "newest";
  const papers = sortPapers(
    venue.visiblePapers.filter((paper) => textMatch(paper, query)),
    sort,
  );
  const yearlyMax = Math.max(1, ...Object.values(venue.yearly));
  return `
    <article class="venue ${open ? "open" : ""}">
      <button class="venueTop" type="button" data-toggle="${venue.id}">
        <div class="venueTitle">
          <h3>${escapeHtml(venue.short)} · ${escapeHtml(venue.name)}</h3>
          <div class="badges">
            <span class="badge">${venue.type === "journal" ? "期刊" : "会议"}</span>
            <span class="badge">${venue.ccfLevel}</span>
            <span class="badge">${venue.visiblePapers.length} 篇</span>
          </div>
        </div>
        <div class="spark" aria-label="年份趋势">
          ${["2024", "2025", "2026"].map((year) => `<i title="${year}: ${venue.yearly[year] || 0}" style="height:${Math.max(6, ((venue.yearly[year] || 0) / yearlyMax) * 44)}px"></i>`).join("")}
        </div>
      </button>
      <div class="venueBody">
        <div class="venueControls">
          <label>当前栏检索<input data-query="${escapeHtml(venue.id)}" value="${escapeHtml(query)}" type="search" placeholder="搜索 ${escapeHtml(venue.short)} 下的文章" /></label>
          <label>排序
            <select data-sort="${venue.id}">
              <option value="newest" ${sort === "newest" ? "selected" : ""}>时间从新到旧</option>
              <option value="oldest" ${sort === "oldest" ? "selected" : ""}>时间从旧到新</option>
              <option value="title" ${sort === "title" ? "selected" : ""}>标题 A-Z</option>
              <option value="cited" ${sort === "cited" ? "selected" : ""}>引用数优先</option>
            </select>
          </label>
          <label>年份趋势<input disabled value="${escapeHtml(Object.entries(venue.yearly).map(([year, count]) => `${year}:${count}`).join("  "))}" /></label>
        </div>
        <div class="articles">
          ${papers.length ? papers.map(renderArticle).join("") : '<div class="empty">当前检索没有匹配文章</div>'}
        </div>
      </div>
    </article>
  `;
}

function renderArticle(paper) {
  const authors = paper.authors.length ? paper.authors.join(", ") : "作者信息暂缺";
  const title = shownTitle(paper);
  const subtitle = state.titleLang === "zh" && paper.titleZh && paper.titleZh !== paper.title ? `<div class="originalTitle">${escapeHtml(paper.title)}</div>` : "";
  return `
    <article class="article">
      <div class="articleTop">
        <h4>${escapeHtml(title)}</h4>
        <a href="${escapeHtml(paper.url)}" target="_blank" rel="noreferrer">DOI/来源</a>
      </div>
      ${subtitle}
      <div class="articleMeta">
        <span>${escapeHtml(paper.date)}</span>
        <span>${escapeHtml(authors)}</span>
        <span>${escapeHtml(paper.source)}</span>
        <span>引用 ${escapeHtml(paper.citedBy)}</span>
      </div>
      <p>${escapeHtml(paper.abstract)}</p>
      <div class="keywords">
        ${paper.keywords.length ? paper.keywords.map((keyword) => `<span class="badge">${escapeHtml(keyword)}</span>`).join("") : '<span class="badge">credential</span>'}
      </div>
    </article>
  `;
}

function renderList(venues) {
  const totalPages = Math.max(1, Math.ceil(venues.length / state.pageSize));
  state.page = Math.min(state.page, totalPages);
  const start = (state.page - 1) * state.pageSize;
  const pageVenues = venues.slice(start, start + state.pageSize);
  $("#pageInfo").textContent = `${state.page} / ${totalPages}`;
  $("#prevPage").disabled = state.page === 1;
  $("#nextPage").disabled = state.page === totalPages;
  $("#venueList").innerHTML = pageVenues.length ? pageVenues.map(renderVenue).join("") : '<div class="empty">没有匹配的期刊或会议</div>';
}

function render() {
  const venues = filteredVenues();
  renderStats(venues);
  renderRank(venues);
  renderTrend(venues);
  renderList(venues);
}

function bindEvents() {
  $("#globalSearch").addEventListener("input", (event) => {
    state.globalSearch = event.target.value.trim();
    state.page = 1;
    render();
  });
  $("#typeFilter").addEventListener("change", (event) => {
    state.type = event.target.value;
    state.page = 1;
    render();
  });
  $("#levelFilter").addEventListener("change", (event) => {
    state.level = event.target.value;
    state.page = 1;
    render();
  });
  $("#pageSize").addEventListener("change", (event) => {
    state.pageSize = Number(event.target.value);
    state.page = 1;
    render();
  });
  $("#titleLangToggle").addEventListener("click", () => {
    state.titleLang = state.titleLang === "en" ? "zh" : "en";
    $("#titleLangToggle").textContent = state.titleLang === "zh" ? "标题：中文" : "标题：英文";
    render();
  });
  $("#prevPage").addEventListener("click", () => {
    state.page -= 1;
    render();
  });
  $("#nextPage").addEventListener("click", () => {
    state.page += 1;
    render();
  });
  $("#venueList").addEventListener("click", (event) => {
    const toggle = event.target.closest("[data-toggle]");
    if (!toggle) return;
    const id = toggle.dataset.toggle;
    state.openVenues.has(id) ? state.openVenues.delete(id) : state.openVenues.add(id);
    render();
  });
  $("#venueList").addEventListener("input", (event) => {
    if (!event.target.dataset.query) return;
    state.venueQueries[event.target.dataset.query] = event.target.value.trim();
    render();
  });
  $("#venueList").addEventListener("change", (event) => {
    if (!event.target.dataset.sort) return;
    state.venueSorts[event.target.dataset.sort] = event.target.value;
    render();
  });
}

async function init() {
  const response = await fetch("data/papers.json");
  state.data = await response.json();
  state.data.venues.slice(0, 2).forEach((venue) => state.openVenues.add(venue.id));
  const levels = [...new Set(state.data.venues.map((venue) => venue.ccfLevel))].sort();
  $("#levelFilter").innerHTML += levels.map((level) => `<option value="${level}">${level}</option>`).join("");
  bindEvents();
  render();
}

init().catch((error) => {
  document.body.innerHTML = `<main class="shell"><div class="empty">数据加载失败：${error.message}</div></main>`;
});
