import {
  archiveStandardFields,
  guideItems,
  homeLoop,
  needs,
  projects,
  reviews,
  toolCategories,
  tools,
  topics
} from "./data.js?v=20260525-2";
import { importedProjects } from "./imported-projects.js?v=20260525-2";
import { importedSqtpProjects, importedSqtpTopics } from "./imported-sqtp-projects.js?v=20260526-1";

const currentPage = document.body.dataset.page ?? "home";

const archiveState = {
  search: "",
  period: "全部",
  type: "全部",
  format: "全部",
  college: "全部"
};

const reviewCarouselState = {
  page: 0,
  itemsPerPage: 6
};

const needCarouselState = {
  page: 0,
  itemsPerPage: 8
};

const reviewStorageKey = "nsep-feedback-extra-reviews";

const isNavigableUrl = (url) => typeof url === "string" && url.trim() !== "" && url.trim() !== "#";
const getValidSourceLinks = (project) => (project.sourceLinks ?? []).filter((item) => item?.url && item.url !== "#");
const hasUsableSourceLink = (project) => getValidSourceLinks(project).length > 0;

const archiveProjects = [...importedSqtpProjects, ...importedProjects, ...projects].filter(hasUsableSourceLink);
const archiveTopics = [...importedSqtpTopics, ...topics].filter((topic) => {
  const explicitIds = new Set(topic.relatedProjects ?? []);
  return archiveProjects.some((project) => explicitIds.has(project.id) || project.topicIds?.includes(topic.id));
});

const renderSourceAction = (project) => {
  const sourceLink = getValidSourceLinks(project)[0];
  if (!sourceLink) {
    return `<span class="button button-secondary" aria-disabled="true">链接待补充</span>`;
  }
  return `<a class="button button-secondary" href="${sourceLink.url}" target="_blank" rel="noreferrer">打开原文</a>`;
};

const qs = (selector) => document.querySelector(selector);

const getStoredReviews = () => {
  try {
    const raw = window.localStorage.getItem(reviewStorageKey);
    const parsed = raw ? JSON.parse(raw) : [];
    if (!Array.isArray(parsed)) return [];
    return parsed.filter(
      (item) =>
        item &&
        typeof item.quote === "string" &&
        typeof item.source === "string" &&
        typeof item.type === "string"
    );
  } catch {
    return [];
  }
};

const saveStoredReviews = (items) => {
  window.localStorage.setItem(reviewStorageKey, JSON.stringify(items));
};

const getAllReviews = () => [...reviews, ...getStoredReviews()];

const setActiveNav = () => {
  document.querySelectorAll("[data-nav]").forEach((link) => {
    link.classList.toggle("is-active", link.dataset.nav === currentPage);
  });
};

const createOptions = (items) => {
  const uniqueItems = [...new Set(items)];
  const prioritized = uniqueItems.filter((item) => !String(item).includes("待补充"));
  const pending = uniqueItems.filter((item) => String(item).includes("待补充"));
  return ["全部", ...prioritized, ...pending].map((item) => `<option value="${item}">${item}</option>`).join("");
};

const renderHome = () => {
  const loopGrid = qs("#homeLoopGrid");
  if (!loopGrid) return;

  loopGrid.innerHTML = homeLoop
    .map(
      (item, index) => `
        <article class="surface-card loop-card">
          <span class="loop-index">0${index + 1}</span>
          <h3>${item.title}</h3>
          <p>${item.description}</p>
        </article>
      `
    )
    .join("");
};

const matchesProject = (project) => {
  const keyword = [
    project.title,
    project.period,
    project.college,
    project.projectType,
    project.summary,
    project.tags.join(" "),
    project.reusableContent.join(" ")
  ]
    .join(" ")
    .toLowerCase();

  return (
    keyword.includes(archiveState.search.toLowerCase()) &&
    (archiveState.period === "全部" || project.period === archiveState.period) &&
    (archiveState.type === "全部" || project.projectType === archiveState.type) &&
    (archiveState.format === "全部" || project.resultFormat.includes(archiveState.format)) &&
    (archiveState.college === "全部" || project.college === archiveState.college)
  );
};

const renderArchiveProjects = () => {
  const grid = qs("#archiveProjectGrid");
  const summary = qs("#archiveSummary");
  const empty = qs("#archiveEmpty");
  if (!grid || !summary || !empty) return;

  const filtered = archiveProjects.filter(matchesProject);

  summary.textContent = `共 ${filtered.length} 个项目`;
  grid.innerHTML = filtered
    .map(
      (project) => `
        <article class="archive-card" data-project-id="${project.id}">
          <div class="archive-main">
            <h3>${project.title}</h3>
            <div class="archive-meta">
              <span>${project.period}</span>
              <span>${project.college}</span>
              <span>${project.projectType}</span>
              <span>${project.resultFormat.join(" / ")}</span>
            </div>
            <p>${project.summary}</p>
            <div class="tag-list">
              ${project.tags.map((tag) => `<span class="pill">${tag}</span>`).join("")}
            </div>
            <div class="archive-reuse">
              <strong>可复用内容</strong>
              <span>${project.reusableContent.join("、")}</span>
            </div>
          </div>
          <div class="archive-actions">
            <div class="button-group archive-action-group">
              <button class="button button-primary" type="button" data-open-project="${project.id}">查看详情</button>
              ${renderSourceAction(project)}
            </div>
          </div>
        </article>
      `
    )
    .join("");

  empty.classList.toggle("hidden", filtered.length > 0);
};

const getTopicProjects = (topic) => {
  const explicitIds = new Set(topic.relatedProjects ?? []);
  return archiveProjects.filter((project) => explicitIds.has(project.id) || project.topicIds?.includes(topic.id));
};

const findProjectTitles = (topic) => getTopicProjects(topic).map((project) => project.title);

const renderArchiveTopics = () => {
  const grid = qs("#archiveTopicGrid");
  if (!grid) return;

  grid.innerHTML = archiveTopics
    .map(
      (topic) => `
        <article class="topic-card">
          <span class="card-tag">专题归档</span>
          <h3>${topic.title}</h3>
          <p>${topic.description}</p>
          <div class="topic-meta">
            <span>关联项目 ${getTopicProjects(topic).length} 个</span>
          </div>
          <div class="button-group topic-footer">
            <button class="button button-primary" type="button" data-open-topic="${topic.id}">查看专题详情</button>
          </div>
        </article>
      `
    )
    .join("");
};

const renderArchiveStandard = () => {
  const grid = qs("#archiveStandardGrid");
  if (!grid) return;

  grid.innerHTML = archiveStandardFields
    .map(
      (item) => `
        <li class="standard-item">
          <strong>${item.field}</strong>
          <span>${item.note}</span>
        </li>
      `
    )
    .join("");
};

const openModal = (markup) => {
  const modal = qs("#detailModal");
  const content = qs("#modalContent");
  if (!modal || !content) return;

  content.innerHTML = markup;
  modal.classList.remove("hidden");
  modal.setAttribute("aria-hidden", "false");
  document.body.style.overflow = "hidden";
};

const closeModal = () => {
  const modal = qs("#detailModal");
  const content = qs("#modalContent");
  if (!modal || !content) return;

  modal.classList.add("hidden");
  modal.setAttribute("aria-hidden", "true");
  content.innerHTML = "";
  document.body.style.overflow = "";
};

const projectDetailTemplate = (project) => `
  <section class="modal-section">
    <span class="card-tag">成果详情</span>
    <h2 id="detailTitle">${project.title}</h2>
    <p>${project.summary}</p>
    <div class="tag-list">
      <span class="pill">${project.period}</span>
      <span class="pill">${project.college}</span>
      <span class="pill">${project.projectType}</span>
      ${project.resultFormat.map((item) => `<span class="pill">${item}</span>`).join("")}
    </div>
  </section>
  <section class="modal-section">
    <div class="detail-grid">
      <article class="detail-panel">
        <h4>项目摘要</h4>
        <p>${project.abstract}</p>
      </article>
      <article class="detail-panel">
        <h4>解决了什么问题</h4>
        <p>${project.problemSolved}</p>
      </article>
      <article class="detail-panel">
        <h4>采用了什么方法</h4>
        <p>${project.methods}</p>
      </article>
      <article class="detail-panel">
        <h4>形成了什么成果</h4>
        <p>${project.outcomes}</p>
      </article>
      <article class="detail-panel">
        <h4>有哪些可复用内容</h4>
        <ul class="detail-list">
          ${project.reusableContent.map((item) => `<li>${item}</li>`).join("")}
        </ul>
      </article>
      <article class="detail-panel">
        <h4>还存在什么不足</h4>
        <p>${project.limitations}</p>
      </article>
      <article class="detail-panel">
        <h4>后续团队可以怎么做</h4>
        <p>${project.nextAction}</p>
      </article>
      <article class="detail-panel">
        <h4>适合谁复用</h4>
        <ul class="detail-list">
          ${project.suitableFor.map((item) => `<li>${item}</li>`).join("")}
        </ul>
      </article>
      <article class="detail-panel">
        <h4>复用注意事项</h4>
        <ul class="detail-list">
          ${project.reuseNotes.map((item) => `<li>${item}</li>`).join("")}
        </ul>
      </article>
      <article class="detail-panel">
        <h4>原始资料链接</h4>
        <ul class="detail-list">
          ${
            getValidSourceLinks(project).length > 0
              ? getValidSourceLinks(project)
                  .map((item) => `<li><a href="${item.url}" target="_blank" rel="noreferrer">${item.label}</a></li>`)
                  .join("")
              : "<li>原文链接待补充</li>"
          }
        </ul>
      </article>
    </div>
  </section>
`;

const topicDetailTemplate = (topic) => `
  <section class="modal-section">
    <span class="card-tag">专题详情</span>
    <h2 id="detailTitle">${topic.title}</h2>
    <p>${topic.description}</p>
  </section>
  <section class="modal-section">
    <div class="detail-grid">
      <article class="detail-panel">
        <h4>关联项目</h4>
        <ul class="detail-list">
          ${findProjectTitles(topic).map((item) => `<li>${item}</li>`).join("")}
        </ul>
      </article>
      <article class="detail-panel">
        <h4>共同结论</h4>
        <ul class="detail-list">
          ${topic.conclusions.map((item) => `<li>${item}</li>`).join("")}
        </ul>
      </article>
      <article class="detail-panel">
        <h4>遗留问题</h4>
        <ul class="detail-list">
          ${topic.openQuestions.map((item) => `<li>${item}</li>`).join("")}
        </ul>
      </article>
      <article class="detail-panel">
        <h4>后续可做方向</h4>
        <ul class="detail-list">
          ${topic.nextDirections.map((item) => `<li>${item}</li>`).join("")}
        </ul>
      </article>
    </div>
  </section>
`;

const initArchive = () => {
  const search = qs("#archiveSearch");
  const period = qs("#archivePeriod");
  const type = qs("#archiveType");
  const format = qs("#archiveFormat");
  const college = qs("#archiveCollege");
  const reset = qs("#archiveReset");
  if (!search || !period || !type || !format || !college || !reset) return;

  period.innerHTML = createOptions(archiveProjects.map((item) => item.period));
  type.innerHTML = createOptions(archiveProjects.map((item) => item.projectType));
  format.innerHTML = createOptions(archiveProjects.flatMap((item) => item.resultFormat));
  college.innerHTML = createOptions(archiveProjects.map((item) => item.college));

  renderArchiveProjects();
  renderArchiveTopics();
  renderArchiveStandard();

  search.addEventListener("input", (event) => {
    archiveState.search = event.target.value.trim();
    renderArchiveProjects();
  });

  period.addEventListener("change", (event) => {
    archiveState.period = event.target.value;
    renderArchiveProjects();
  });

  type.addEventListener("change", (event) => {
    archiveState.type = event.target.value;
    renderArchiveProjects();
  });

  format.addEventListener("change", (event) => {
    archiveState.format = event.target.value;
    renderArchiveProjects();
  });

  college.addEventListener("change", (event) => {
    archiveState.college = event.target.value;
    renderArchiveProjects();
  });

  reset.addEventListener("click", () => {
    archiveState.search = "";
    archiveState.period = "全部";
    archiveState.type = "全部";
    archiveState.format = "全部";
    archiveState.college = "全部";
    search.value = "";
    period.value = "全部";
    type.value = "全部";
    format.value = "全部";
    college.value = "全部";
    renderArchiveProjects();
  });

  document.querySelectorAll("[data-tab-target]").forEach((button) => {
    button.addEventListener("click", () => {
      document.querySelectorAll("[data-tab-target]").forEach((item) => item.classList.remove("is-active"));
      document.querySelectorAll(".tab-panel").forEach((panel) => panel.classList.remove("is-active"));
      button.classList.add("is-active");
      qs(`#tab-${button.dataset.tabTarget}`)?.classList.add("is-active");
    });
  });

  qs("#archiveProjectGrid")?.addEventListener("click", (event) => {
    const trigger = event.target.closest("[data-open-project]");
    if (!trigger) return;
    const project = archiveProjects.find((item) => item.id === trigger.dataset.openProject);
    if (!project) return;
    openModal(projectDetailTemplate(project));
  });

  qs("#archiveTopicGrid")?.addEventListener("click", (event) => {
    const trigger = event.target.closest("[data-open-topic]");
    if (!trigger) return;
    const topic = archiveTopics.find((item) => item.id === trigger.dataset.openTopic);
    if (!topic) return;
    openModal(topicDetailTemplate(topic));
  });

  qs("#detailModal")?.addEventListener("click", (event) => {
    if (event.target.closest("[data-close-modal]")) {
      closeModal();
    }
  });

  document.addEventListener("keydown", (event) => {
    if (event.key === "Escape") {
      closeModal();
    }
  });
};

const setupToolCardLinks = () => {
  const container = qs("#toolCategoryList");
  if (!container || container.dataset.toolLinksBound === "true") return;

  const openToolLink = (card) => {
    const url = card?.dataset.toolUrl;
    if (!isNavigableUrl(url)) return;
    window.open(url, "_blank", "noopener,noreferrer");
  };

  container.addEventListener("click", (event) => {
    const card = event.target.closest(".tool-card.is-clickable");
    if (!card) return;
    if (event.target.closest("a, button")) return;
    openToolLink(card);
  });

  container.addEventListener("keydown", (event) => {
    if (event.key !== "Enter" && event.key !== " ") return;
    const card = event.target.closest(".tool-card.is-clickable");
    if (!card) return;
    event.preventDefault();
    openToolLink(card);
  });

  container.dataset.toolLinksBound = "true";
};

const renderTools = () => {
  const container = qs("#toolCategoryList");
  if (!container) return;

  container.innerHTML = toolCategories
    .map((category) => {
      const items = tools.filter((tool) => tool.categoryId === category.id);
      return `
        <section class="surface-card tool-category">
          <div class="tool-header">
            <div>
              <p class="eyebrow">${category.title}</p>
              <h2>${category.title}</h2>
              <p class="tool-category-note">${category.standard}</p>
            </div>
            <span class="tool-label">${items.length} 个工具入口</span>
          </div>
          <div class="tool-grid">
            ${items
              .map(
                (tool) => `
                  <article class="tool-card ${isNavigableUrl(tool.url) ? "is-clickable" : ""}" ${
                    isNavigableUrl(tool.url)
                      ? `data-tool-url="${tool.url}" tabindex="0" role="link" aria-label="打开工具 ${tool.name}"`
                      : ""
                  }>
                    <h3>${tool.name}</h3>
                    <div class="tool-meta">
                      <span><strong>所属分类：</strong>${category.title}</span>
                      <span><strong>适用场景：</strong>${tool.scenario}</span>
                    </div>
                    <p>${tool.description}</p>
                    <div class="tool-footer">
                      ${
                        isNavigableUrl(tool.url)
                          ? `<a class="button button-primary" href="${tool.url}" target="_blank" rel="noreferrer">访问工具</a>`
                          : `<span class="button button-secondary" aria-disabled="true">链接待补充</span>`
                      }
                    </div>
                  </article>
                `
              )
              .join("")}
          </div>
        </section>
      `;
    })
    .join("");

  setupToolCardLinks();
};

const renderGuide = () => {
  const grid = qs("#guideGrid");
  const detailPanel = qs("#guideDetailPanel");
  if (!grid || !detailPanel) return;

  grid.innerHTML = guideItems
    .map(
      (item, index) => `
        <article class="guide-card" data-guide-index="${index}">
          <div class="guide-topline">
            <span class="card-tag">${item.stage}</span>
            <span class="guide-stage">模块 ${String(index + 1).padStart(2, "0")}</span>
          </div>
          <div>
            <h3>${item.title}</h3>
            <p>${item.summary}</p>
          </div>
          <div class="guide-footer">
            <button class="button button-secondary" type="button" data-toggle-guide="${index}">查看详情</button>
          </div>
        </article>
      `
    )
    .join("");

  let activeGuideIndex = null;

  const renderGuideDetailPanel = (item, index) => {
    detailPanel.innerHTML = `
      <article class="surface-card guide-module-card">
        <div class="guide-module-header">
          <div>
            <p class="eyebrow">${item.stage}</p>
            <h2>${item.title}</h2>
            <p class="guide-module-summary">${item.summary}</p>
          </div>
          <span class="guide-stage guide-module-stage">模块 ${String(index + 1).padStart(2, "0")}</span>
        </div>
        <div class="guide-insight-block">
          <strong>概括建议</strong>
          <div class="guide-insight-list">
            ${(item.keyPoints ?? []).map((point) => `<span class="guide-insight-pill">${point}</span>`).join("")}
          </div>
        </div>
        <div class="guide-detail-content">
          ${item.details.map((detail) => `<p>${detail}</p>`).join("")}
        </div>
      </article>
    `;
    detailPanel.classList.remove("hidden");
  };

  grid.addEventListener("click", (event) => {
    const trigger = event.target.closest("[data-toggle-guide]");
    if (!trigger) return;
    const card = event.target.closest(".guide-card");
    if (!card) return;
    const index = Number(trigger.dataset.toggleGuide);

    if (activeGuideIndex === index) {
      activeGuideIndex = null;
      detailPanel.classList.add("hidden");
      detailPanel.innerHTML = "";
      grid.querySelectorAll(".guide-card").forEach((item) => item.classList.remove("is-open"));
      grid.querySelectorAll("[data-toggle-guide]").forEach((button) => {
        button.textContent = "查看详情";
      });
      return;
    }

    activeGuideIndex = index;
    grid.querySelectorAll(".guide-card").forEach((item) => item.classList.remove("is-open"));
    grid.querySelectorAll("[data-toggle-guide]").forEach((button) => {
      button.textContent = "查看详情";
    });

    card.classList.add("is-open");
    trigger.textContent = "收起详情";
    renderGuideDetailPanel(guideItems[index], index);
    detailPanel.scrollIntoView({ behavior: "smooth", block: "start" });
  });
};

const renderFeedback = () => {
  const reviewGrid = qs("#reviewGrid");
  const needGrid = qs("#needGrid");
  const reviewPrev = qs("#reviewPrev");
  const reviewNext = qs("#reviewNext");
  const reviewCounter = qs("#reviewCounter");
  const reviewProgress = qs("#reviewProgress");
  const needPrev = qs("#needPrev");
  const needNext = qs("#needNext");
  const needCounter = qs("#needCounter");
  const needProgress = qs("#needProgress");
  const openComposer = qs("#openReviewComposer");
  const composerModal = qs("#reviewComposerModal");
  const composerForm = qs("#reviewComposerForm");
  const composerType = qs("#reviewType");
  const composerContent = qs("#reviewContent");
  const composerHint = qs("#reviewComposerHint");
  if (!reviewGrid || !needGrid) return;

  const openReviewModal = () => {
    if (!composerModal) return;
    composerModal.classList.remove("hidden");
    composerModal.setAttribute("aria-hidden", "false");
    document.body.style.overflow = "hidden";
    composerContent?.focus();
  };

  const closeReviewModal = () => {
    if (!composerModal) return;
    composerModal.classList.add("hidden");
    composerModal.setAttribute("aria-hidden", "true");
    document.body.style.overflow = "";
    if (composerForm) composerForm.reset();
    if (composerHint) {
      composerHint.textContent = "提交后会自动编号为新的同学评价。";
    }
  };

  const renderReviewPage = () => {
    const allReviews = getAllReviews();
    const totalPages = Math.max(1, Math.ceil(allReviews.length / reviewCarouselState.itemsPerPage));
    if (reviewCarouselState.page > totalPages - 1) {
      reviewCarouselState.page = totalPages - 1;
    }
    const start = reviewCarouselState.page * reviewCarouselState.itemsPerPage;
    const visibleReviews = allReviews.slice(start, start + reviewCarouselState.itemsPerPage);

    reviewGrid.innerHTML = visibleReviews
      .map(
        (review) => `
          <article class="review-card ${review.type === "improve" ? "is-improve" : ""}">
            <div class="review-card-top">
              <span class="status-pill ${review.type === "improve" ? "is-improve" : "is-active"}">
                ${review.type === "improve" ? "改进建议" : "使用反馈"}
              </span>
              <span class="review-source">${review.source}</span>
            </div>
            <blockquote>“${review.quote}”</blockquote>
          </article>
        `
      )
      .join("");

    if (reviewCounter) {
      reviewCounter.textContent = `第 ${reviewCarouselState.page + 1} 组 / 共 ${totalPages} 组`;
    }

    if (reviewProgress) {
      reviewProgress.style.width = `${((reviewCarouselState.page + 1) / totalPages) * 100}%`;
    }
  };

  renderReviewPage();

  if (reviewPrev && reviewPrev.dataset.bound !== "true") {
    reviewPrev.addEventListener("click", () => {
      const totalPages = Math.max(1, Math.ceil(getAllReviews().length / reviewCarouselState.itemsPerPage));
      reviewCarouselState.page =
        reviewCarouselState.page === 0 ? totalPages - 1 : reviewCarouselState.page - 1;
      renderReviewPage();
    });
    reviewPrev.dataset.bound = "true";
  }

  if (reviewNext && reviewNext.dataset.bound !== "true") {
    reviewNext.addEventListener("click", () => {
      const totalPages = Math.max(1, Math.ceil(getAllReviews().length / reviewCarouselState.itemsPerPage));
      reviewCarouselState.page =
        reviewCarouselState.page === totalPages - 1 ? 0 : reviewCarouselState.page + 1;
      renderReviewPage();
    });
    reviewNext.dataset.bound = "true";
  }

  if (openComposer && openComposer.dataset.bound !== "true") {
    openComposer.addEventListener("click", openReviewModal);
    openComposer.dataset.bound = "true";
  }

  if (composerModal && composerModal.dataset.bound !== "true") {
    composerModal.addEventListener("click", (event) => {
      if (event.target.closest("[data-close-review-modal]")) {
        closeReviewModal();
      }
    });
    composerModal.dataset.bound = "true";
  }

  if (composerForm && composerForm.dataset.bound !== "true") {
    composerForm.addEventListener("submit", (event) => {
      event.preventDefault();
      const quote = composerContent?.value.trim() ?? "";
      const type = composerType?.value === "improve" ? "improve" : "positive";
      if (!quote) {
        if (composerHint) {
          composerHint.textContent = "请先写一点评价内容。";
        }
        return;
      }

      const storedReviews = getStoredReviews();
      const nextIndex = reviews.length + storedReviews.length + 1;
      storedReviews.push({
        quote,
        source: `同学${nextIndex}`,
        type
      });
      saveStoredReviews(storedReviews);

      const totalPages = Math.max(1, Math.ceil(getAllReviews().length / reviewCarouselState.itemsPerPage));
      reviewCarouselState.page = totalPages - 1;
      renderReviewPage();
      closeReviewModal();
    });
    composerForm.dataset.bound = "true";
  }

  if (document.body.dataset.reviewEscBound !== "true") {
    document.addEventListener("keydown", (event) => {
      if (event.key === "Escape" && composerModal && !composerModal.classList.contains("hidden")) {
        closeReviewModal();
      }
    });
    document.body.dataset.reviewEscBound = "true";
  }

  const renderNeedPage = () => {
    const totalPages = Math.max(1, Math.ceil(needs.length / needCarouselState.itemsPerPage));
    if (needCarouselState.page > totalPages - 1) {
      needCarouselState.page = totalPages - 1;
    }

    const start = needCarouselState.page * needCarouselState.itemsPerPage;
    const visibleNeeds = needs.slice(start, start + needCarouselState.itemsPerPage);

    needGrid.innerHTML = visibleNeeds
      .map(
        (need) => `
          <article class="need-card">
            <span class="status-pill">${need.status}</span>
            <h3>${need.title}</h3>
            <div class="need-meta">
              <span><strong>场景分类：</strong>${need.category}</span>
              <span><strong>关联成果：</strong>${need.relatedResult}</span>
            </div>
            <p><strong>后续可做方向：</strong>${need.nextDirection}</p>
          </article>
        `
      )
      .join("");

    if (needCounter) {
      needCounter.textContent = `第 ${needCarouselState.page + 1} 组 / 共 ${totalPages} 组`;
    }

    if (needProgress) {
      needProgress.style.width = `${((needCarouselState.page + 1) / totalPages) * 100}%`;
    }
  };

  renderNeedPage();

  if (needPrev && needPrev.dataset.bound !== "true") {
    needPrev.addEventListener("click", () => {
      const totalPages = Math.max(1, Math.ceil(needs.length / needCarouselState.itemsPerPage));
      needCarouselState.page = needCarouselState.page === 0 ? totalPages - 1 : needCarouselState.page - 1;
      renderNeedPage();
    });
    needPrev.dataset.bound = "true";
  }

  if (needNext && needNext.dataset.bound !== "true") {
    needNext.addEventListener("click", () => {
      const totalPages = Math.max(1, Math.ceil(needs.length / needCarouselState.itemsPerPage));
      needCarouselState.page = needCarouselState.page === totalPages - 1 ? 0 : needCarouselState.page + 1;
      renderNeedPage();
    });
    needNext.dataset.bound = "true";
  }
};

const init = () => {
  setActiveNav();
  renderHome();
  initArchive();
  renderTools();
  renderGuide();
  renderFeedback();
};

init();
