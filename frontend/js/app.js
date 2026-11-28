// ==========================================================
// MediaStudio Pro - Master Frontend Application (Image 4 & 5 High-Fidelity)
// Glowing Area Charts, Donut Charts, 3-Mode Thumbnails & Real Data
// ==========================================================

const State = {
  currentPage: "page-dashboard",
  editingPostId: null,
  posts: [],
  media: [],
  downloads: [],
  notifications: [],
  platforms: null,
  analytics: null,
  composerTags: [],
  selectedMedia: {
    path: "",
    filename: "",
    url: ""
  },
  selectedThumbnail: {
    path: "",
    url: ""
  },
  calMonthOffset: 0
};

// ==========================================================
// BRANDED PLATFORM LOGOS & HELPERS
// ==========================================================
const ICONS = {
  youtube: `<svg viewBox="0 0 24 24" width="16" height="16" fill="#FF0000" style="vertical-align:middle;flex-shrink:0;"><path d="M23.498 6.186a3.016 3.016 0 0 0-2.122-2.136C19.505 3.545 12 3.545 12 3.545s-7.505 0-9.377.505A3.017 3.017 0 0 0 .502 6.186C0 8.07 0 12 0 12s0 3.93.502 5.814a3.016 3.016 0 0 0 2.122 2.136c1.871.505 9.376.505 9.376.505s7.505 0 9.377-.505a3.015 3.015 0 0 0 2.122-2.136C24 15.93 24 12 24 12s0-3.93-.502-5.814zM9.545 15.568V8.432L15.818 12l-6.273 3.568z"/></svg>`,
  facebook: `<svg viewBox="0 0 24 24" width="16" height="16" fill="#1877F2" style="vertical-align:middle;flex-shrink:0;"><path d="M24 12.073c0-6.627-5.373-12-12-12s-12 5.373-12 12c0 5.99 4.388 10.954 10.125 11.854v-8.385H7.078v-3.47h3.047V9.43c0-3.007 1.792-4.669 4.533-4.669 1.312 0 2.686.235 2.686.235v2.953H15.83c-1.491 0-1.956.925-1.956 1.874v2.25h3.328l-.532 3.47h-2.796v8.385C19.612 23.027 24 18.062 24 12.073z"/></svg>`
};

function getPlatformBadges(platforms = [], results = {}) {
  const isYT = platforms.includes("youtube");
  const isFB = platforms.includes("facebook");
  let html = `<div style="display: flex; align-items: center; gap: 8px; flex-wrap: nowrap;">`;
  if (isYT) {
    const ytRes = results.youtube || {};
    const ytStateIcon = ytRes.status === "published" ? " ✅" : (ytRes.status === "failed" ? " ❌" : (ytRes.cloud_scheduled ? " ☁️" : ""));
    const ytTitle = ytRes.status === "failed"
      ? `YouTube Failed: ${ytRes.error || "Unknown error"}`
      : (ytRes.cloud_scheduled && ytRes.status === "scheduled"
        ? `Cloud Scheduled on YouTube (PC can be off): ${ytRes.url}`
        : (ytRes.url ? `Published on YouTube: ${ytRes.url}` : "YouTube Channel: 33J5 Rajan Prasaila Yadav"));
    const ytTag = ytRes.url ? "a" : "span";
    const ytHref = ytRes.url ? `href="${escapeHtml(ytRes.url)}" target="_blank"` : "";
    const ytBorder = ytRes.status === "failed" ? "rgba(239,68,68,0.6)" : (ytRes.cloud_scheduled ? "rgba(139,92,246,0.5)" : "rgba(255,0,0,0.3)");
    html += `<${ytTag} ${ytHref} title="${escapeHtml(ytTitle)}" style="display:inline-flex; align-items:center; gap:5px; padding: 4px 9px; border-radius: 12px; background: rgba(255,0,0,0.1); border: 1px solid ${ytBorder}; font-size:11.5px; font-weight:600; color:#fff; white-space:nowrap; flex-shrink:0; text-decoration:none;">${ICONS.youtube} <span>33J5${ytStateIcon}</span></${ytTag}>`;
  }
  if (isFB) {
    const fbRes = results.facebook || {};
    const fbStateIcon = fbRes.status === "published" ? " ✅" : (fbRes.status === "failed" ? " ❌" : (fbRes.cloud_scheduled ? " ☁️" : ""));
    const fbTitle = fbRes.status === "failed"
      ? `Facebook Failed: ${fbRes.error || "Unknown error"}`
      : (fbRes.cloud_scheduled && fbRes.status === "scheduled"
        ? `Cloud Scheduled on Facebook (PC can be off): ${fbRes.url}`
        : (fbRes.url ? `Published on Facebook: ${fbRes.url}` : "Facebook Page: Movie Real (Page ID: 1454914534367898)"));
    const fbTag = fbRes.url ? "a" : "span";
    const fbHref = fbRes.url ? `href="${escapeHtml(fbRes.url)}" target="_blank"` : "";
    const fbBorder = fbRes.status === "failed" ? "rgba(239,68,68,0.6)" : (fbRes.cloud_scheduled ? "rgba(139,92,246,0.5)" : "rgba(24,119,242,0.3)");
    html += `<${fbTag} ${fbHref} title="${escapeHtml(fbTitle)}" style="display:inline-flex; align-items:center; gap:5px; padding: 4px 9px; border-radius: 12px; background: rgba(24,119,242,0.1); border: 1px solid ${fbBorder}; font-size:11.5px; font-weight:600; color:#fff; white-space:nowrap; flex-shrink:0; text-decoration:none;">${ICONS.facebook} <span>Movie Real${fbStateIcon}</span></${fbTag}>`;
  }
  html += `</div>`;
  return html;
}
function showToast(message, type = "info") {
  const toast = document.getElementById("studio-toast");
  if (!toast) return;
  toast.textContent = message;
  toast.className = `studio-toast show ${type}`;
  clearTimeout(toast._timer);
  toast._timer = setTimeout(() => {
    toast.className = "studio-toast";
  }, 3500);
}

function escapeHtml(str) {
  if (!str) return "";
  return String(str)
    .replace(/&/g, "&amp;")
    .replace(/</g, "&lt;")
    .replace(/>/g, "&gt;")
    .replace(/"/g, "&quot;")
    .replace(/'/g, "&#039;");
}

function formatDate(epochOrIso) {
  if (!epochOrIso) return "--";
  const d = typeof epochOrIso === "number" ? new Date(epochOrIso * 1000) : new Date(epochOrIso);
  if (isNaN(d.getTime())) return String(epochOrIso);
  return d.toLocaleString([], { month: "short", day: "numeric", hour: "2-digit", minute: "2-digit" });
}

// ==========================================================
// SPA ROUTER
// ==========================================================
window.navTo = function(pageId) {
  State.currentPage = pageId;

  document.querySelectorAll(".nav-item").forEach(item => {
    item.classList.toggle("active", item.getAttribute("data-page") === pageId);
  });

  document.querySelectorAll(".view-page").forEach(page => {
    page.classList.toggle("active", page.id === pageId);
  });

  if (pageId === "page-dashboard") loadDashboard();
  else if (pageId === "page-create-post") initComposerDefaults();
  else if (pageId === "page-media-library") loadMediaLibrary();
  else if (pageId === "page-my-posts") loadMyPosts();
  else if (pageId === "page-calendar") renderCalendar();
  else if (pageId === "page-queue") loadQueue();
  else if (pageId === "page-downloads") loadDownloads();
  else if (pageId === "page-settings") loadSettings();
  else if (pageId === "page-analytics") loadAnalytics();
};

// ==========================================================
// INITIALIZATION
// ==========================================================
document.addEventListener("DOMContentLoaded", () => {
  initNavigation();
  initComposer();
  initCalendarControls();
  initAnalyticsControls();
  initShortcuts();

  refreshPlatformStatus();
  refreshAllData();

  setInterval(() => {
    refreshAllData(false);
  }, 12000);
});

function initNavigation() {
  document.querySelectorAll(".nav-item").forEach(item => {
    item.addEventListener("click", () => {
      const targetPage = item.getAttribute("data-page");
      if (targetPage) window.navTo(targetPage);
    });
  });

  const btnTopCreate = document.getElementById("btn-top-create-post");
  if (btnTopCreate) {
    btnTopCreate.addEventListener("click", () => {
      resetComposer();
      window.navTo("page-create-post");
    });
  }
}

function initShortcuts() {
  window.addEventListener("keydown", (e) => {
    if ((e.ctrlKey || e.metaKey) && e.key.toLowerCase() === "k") {
      e.preventDefault();
      const search = document.getElementById("global-search-input");
      if (search) search.focus();
    }
  });
}

async function refreshAllData(showLoading = true) {
  try {
    const [postsRes, mediaRes, dlRes] = await Promise.all([
      API.getPosts("all"),
      API.getMediaLibrary("all"),
      API.getDownloadedMedia()
    ]);

    if (postsRes.success) {
      State.posts = postsRes.posts || [];
      document.getElementById("badge-posts-count").textContent = State.posts.length;
      const scheduledCount = State.posts.filter(p => p.status === "scheduled" || p.status === "publishing").length;
      document.getElementById("badge-queue-count").textContent = scheduledCount;
    }

    if (mediaRes.success) {
      State.media = mediaRes.assets || [];
      document.getElementById("badge-media-count").textContent = State.media.length;
    }

    if (dlRes.success) {
      State.downloads = dlRes.videos || [];
      document.getElementById("badge-downloads-count").textContent = State.downloads.length;
    }

    if (State.currentPage === "page-dashboard") loadDashboard();
    else if (State.currentPage === "page-my-posts") renderMyPosts();
    else if (State.currentPage === "page-queue") renderQueue();
    else if (State.currentPage === "page-calendar") renderCalendar();
  } catch (e) {
    console.error("Data refresh error:", e);
  }
}

async function refreshPlatformStatus() {
  try {
    const res = await API.getPlatformStatus();
    if (res.success && res.status) {
      State.platforms = res.status;
      const { youtube, facebook } = res.status;

      // 1. YouTube Pill: Logo only + Channel Name
      const ytPill = document.getElementById("topbar-yt-pill");
      const ytText = document.getElementById("topbar-yt-text");
      const ytDot = document.getElementById("topbar-yt-dot");
      if (youtube && youtube.connected) {
        if (ytPill) {
          ytPill.className = "platform-pill connected";
          ytPill.title = `YouTube Channel: ${youtube.channel_title || "Connected"}`;
        }
        if (ytText) ytText.textContent = youtube.channel_title || "Connected";
        if (ytDot) ytDot.className = "status-indicator-dot online";
      } else {
        if (ytPill) {
          ytPill.className = "platform-pill expired";
          ytPill.title = "YouTube: Disconnected";
        }
        if (ytText) ytText.textContent = "Disconnected";
        if (ytDot) ytDot.className = "status-indicator-dot expired";
      }

      // 2. Facebook Pill: Logo only + Page Name / Status
      const fbPill = document.getElementById("topbar-fb-pill");
      const fbText = document.getElementById("topbar-fb-text");
      const fbDot = document.getElementById("topbar-fb-dot");
      if (facebook && facebook.connected) {
        if (fbPill) {
          fbPill.className = "platform-pill connected";
          fbPill.title = `Facebook Page: ${facebook.page_name || "Connected"}`;
        }
        if (fbText) fbText.textContent = facebook.page_name || "Connected";
        if (fbDot) fbDot.className = "status-indicator-dot online";
      } else {
        if (fbPill) {
          fbPill.className = "platform-pill expired";
          fbPill.title = `Facebook: ${facebook && facebook.page_name ? facebook.page_name : "Movie Real"} (Token Expired)`;
        }
        const fbTitle = (facebook && facebook.page_name) ? `${facebook.page_name} (Expired)` : "Movie Real (Expired)";
        if (fbText) fbText.textContent = fbTitle;
        if (fbDot) fbDot.className = "status-indicator-dot expired";
      }

      // 3. User Avatar: Real YouTube Channel Avatar
      const avatarEl = document.getElementById("topbar-user-avatar");
      if (avatarEl) {
        if (youtube && youtube.avatar) {
          avatarEl.innerHTML = `<img src="${youtube.avatar}" alt="Avatar" style="width: 100%; height: 100%; border-radius: 50%; object-fit: cover;">`;
          avatarEl.title = youtube.channel_title || "33J5 Rajan Prasaila Yadav";
        } else {
          avatarEl.textContent = "RY";
          avatarEl.title = "33J5 Rajan Prasaila Yadav";
        }
      }

      // 4. Update Create Post channel & page indicators
      const composerYt = document.getElementById("composer-yt-channel-name");
      if (composerYt && youtube) {
        composerYt.textContent = youtube.channel_title || "33J5 Rajan Prasaila Yadav";
      }
      const composerFb = document.getElementById("composer-fb-page-name");
      if (composerFb && facebook) {
        composerFb.textContent = `${facebook.page_name || "Movie Real"} (Page: ${facebook.page_id || "1454914534367898"})`;
      }

      // 5. Update Settings platform badges
      const setYtName = document.getElementById("set-yt-name");
      const setYtId = document.getElementById("set-yt-id");
      const setYtBadge = document.getElementById("set-yt-badge");
      if (setYtName && youtube) {
        setYtName.textContent = youtube.channel_title || "33J5 Rajan Prasaila Yadav";
        if (setYtId) setYtId.textContent = `Channel ID: ${youtube.channel_id || "UC7MGytYslyvonNtKulTgvOA"}`;
        if (setYtBadge) {
          setYtBadge.textContent = youtube.connected ? "Connected" : "Disconnected";
          setYtBadge.className = youtube.connected ? "status-badge status-published" : "status-badge status-failed";
        }
      }

      const setFbName = document.getElementById("set-fb-name");
      const setFbId = document.getElementById("set-fb-id");
      const setFbBadge = document.getElementById("set-fb-badge");
      if (setFbName && facebook) {
        setFbName.textContent = facebook.page_name || "Movie Real";
        if (setFbId) setFbId.textContent = `Page ID: ${facebook.page_id || "1454914534367898"}`;
        if (setFbBadge) {
          setFbBadge.textContent = facebook.connected ? "Connected" : "Token Expired";
          setFbBadge.className = facebook.connected ? "status-badge status-published" : "status-badge status-failed";
        }
      }
    }
  } catch (e) {
    console.error("Platform status error:", e);
    const srv = document.getElementById("sidebar-server-text");
    if (srv) srv.textContent = "Server Offline";
  }
}

// ==========================================================
// 1. DASHBOARD
// ==========================================================
async function loadDashboard() {
  const posts = State.posts;
  const published = posts.filter(p => p.status === "published").length;
  const scheduled = posts.filter(p => p.status === "scheduled").length;

  document.getElementById("dash-total-posts").textContent = posts.length;
  document.getElementById("dash-published-posts").textContent = published;
  document.getElementById("dash-scheduled-posts").textContent = scheduled;

  // Render Upcoming Spotlight
  renderUpcomingSpotlight();

  // Fetch real analytics to render chart
  try {
    const res = await API.getAnalytics("30D");
    if (res.success && res.data) {
      document.getElementById("dash-total-reach").textContent = res.data.stats.total_reach;
      renderPlatformCurve("dash-chart-container", res.data.chart);
    }
  } catch (e) {
    console.error("Dashboard chart error:", e);
  }
}

function renderUpcomingSpotlight() {
  const container = document.getElementById("dash-upcoming-spotlight-container");
  const scheduled = State.posts.filter(p => p.status === "scheduled");

  if (scheduled.length === 0) {
    container.innerHTML = `
      <div style="text-align: center; padding: 30px; color: var(--text-dim); font-size: 13px;">
        No upcoming scheduled posts. Click Create Post to queue content!
      </div>
    `;
    return;
  }

  const p = scheduled[0];
  const thumbUrl = p.thumbnail_path ? `/api/media/file/${encodeURIComponent(p.thumbnail_path.split(/[\/\\]/).pop())}` : "";

  container.innerHTML = `
    <div class="spotlight-post-box">
      ${thumbUrl ? `<img src="${thumbUrl}" class="spotlight-thumb" alt="Thumb">` : `<div class="spotlight-thumb" style="display:flex;align-items:center;justify-content:center;color:#fff;">🎬</div>`}
      <div style="flex: 1; overflow: hidden;">
        <div style="font-weight: 700; color: #fff; font-size: 13.5px; white-space: nowrap; overflow: hidden; text-overflow: ellipsis;">
          ${escapeHtml(p.title)}
        </div>
        <div style="display: flex; align-items: center; gap: 8px; margin-top: 6px;">
          <span style="font-size: 11px; color: var(--text-dim);">⏰ ${formatDate(p.scheduled_time || p.scheduled_at)}</span>
          <span class="status-badge status-scheduled">SCHEDULED</span>
        </div>
      </div>
      <button class="btn-preset-sm" onclick="triggerEdit('${p.id}')">Edit</button>
    </div>
  `;
}

function renderPlatformCurve(containerId, chartData) {
  const container = document.getElementById(containerId);
  if (!container || !chartData) return;

  const labels = chartData.labels || [];
  const yt = chartData.series.youtube || [];
  const fb = chartData.series.facebook || [];

  const maxVal = Math.max(...yt, ...fb, 100);
  const width = 580;
  const height = 150;
  const padX = 24;
  const padY = 16;

  const getPoints = (arr) => {
    return arr.map((val, idx) => {
      const x = padX + (idx / Math.max(arr.length - 1, 1)) * (width - padX * 2);
      const y = height - padY - (val / maxVal) * (height - padY * 2);
      return `${x.toFixed(1)},${y.toFixed(1)}`;
    }).join(" ");
  };

  container.innerHTML = `
    <svg viewBox="0 0 ${width} ${height}" style="width: 100%; height: 100%; overflow: visible;">
      <!-- Grid -->
      <line x1="${padX}" y1="${height - padY}" x2="${width - padX}" y2="${height - padY}" stroke="rgba(255,255,255,0.08)" stroke-width="1"/>
      
      <!-- Lines: YouTube (Red) & Facebook (Blue) -->
      <polyline fill="none" stroke="#ef4444" stroke-width="3" stroke-linecap="round" stroke-linejoin="round" points="${getPoints(yt)}"/>
      <polyline fill="none" stroke="#3b82f6" stroke-width="3" stroke-linecap="round" stroke-linejoin="round" points="${getPoints(fb)}"/>

      <!-- Labels -->
      ${labels.map((lbl, idx) => {
        if (idx % 2 !== 0 && idx !== labels.length - 1) return "";
        const x = padX + (idx / Math.max(labels.length - 1, 1)) * (width - padX * 2);
        return `<text x="${x}" y="${height - 2}" fill="#64748b" font-size="9.5" text-anchor="middle" font-family="inherit">${lbl}</text>`;
      }).join("")}
    </svg>
  `;
}

// ==========================================================
// 2. CREATE POST
// ==========================================================
function initComposer() {
  const dropzone = document.getElementById("composer-dropzone");
  const fileInput = document.getElementById("composer-file-input");
  const thumbInput = document.getElementById("composer-thumb-input");
  const btnAutoFrame = document.getElementById("btn-composer-snap-frame");
  const btnPickFrame = document.getElementById("btn-composer-pick-timestamp");
  const titleInput = document.getElementById("composer-title");
  const descInput = document.getElementById("composer-desc");
  const titleCounter = document.getElementById("composer-title-counter");
  const descCounter = document.getElementById("composer-desc-counter");

  const btnSubmit = document.getElementById("btn-composer-submit");
  const btnDraft = document.getElementById("btn-composer-draft");

  titleInput.addEventListener("input", () => {
    titleCounter.textContent = `${titleInput.value.length} / 100`;
  });
  descInput.addEventListener("input", () => {
    descCounter.textContent = `${descInput.value.length} / 5000`;
  });

  ["dragenter", "dragover"].forEach(evt => {
    dropzone.addEventListener(evt, (e) => {
      e.preventDefault();
      dropzone.classList.add("dragover");
    });
  });
  ["dragleave", "drop"].forEach(evt => {
    dropzone.addEventListener(evt, (e) => {
      e.preventDefault();
      dropzone.classList.remove("dragover");
    });
  });
  dropzone.addEventListener("drop", (e) => {
    if (e.dataTransfer && e.dataTransfer.files && e.dataTransfer.files[0]) {
      uploadComposerMedia(e.dataTransfer.files[0]);
    }
  });

  fileInput.addEventListener("change", (e) => {
    if (e.target.files && e.target.files[0]) {
      uploadComposerMedia(e.target.files[0]);
    }
  });

  thumbInput.addEventListener("change", (e) => {
    if (e.target.files && e.target.files[0]) {
      uploadComposerThumbnail(e.target.files[0]);
    }
  });

  // Auto-Frame Thumbnail (1.0s)
  btnAutoFrame.addEventListener("click", () => {
    if (!State.selectedMedia.path) {
      showToast("Select or upload a video first!", "error");
      return;
    }
    const player = document.getElementById("composer-video-player");
    const t = player ? (player.currentTime || 1.0) : 1.0;
    extractComposerFrame(State.selectedMedia.path, t);
  });

  // Pick Frame (Choose Timestamp)
  btnPickFrame.addEventListener("click", () => {
    if (!State.selectedMedia.path) {
      showToast("Select or upload a video first!", "error");
      return;
    }
    const player = document.getElementById("composer-video-player");
    let currentT = player ? player.currentTime : 1.0;
    const userT = prompt("Enter video frame timestamp in seconds (e.g. 2.5):", currentT.toFixed(1));
    if (userT !== null) {
      const sec = parseFloat(userT) || 1.0;
      extractComposerFrame(State.selectedMedia.path, sec);
    }
  });

  // Quick Hashtag Pills
  document.querySelectorAll(".hashtag-pill").forEach(pill => {
    pill.addEventListener("click", () => {
      const tag = pill.getAttribute("data-tag");
      if (tag && !descInput.value.includes(tag)) {
        descInput.value = (descInput.value.trim() + " " + tag).trim();
        descCounter.textContent = `${descInput.value.length} / 5000`;
        showToast(`Added ${tag}`);
      }
    });
  });

  initTagChips();

  // Presets
  document.querySelectorAll(".btn-preset-sm").forEach(btn => {
    btn.addEventListener("click", () => {
      const preset = btn.getAttribute("data-preset");
      const target = new Date();
      if (preset === "today-6pm") {
        target.setHours(18, 0, 0, 0);
      } else if (preset === "tomorrow-9am") {
        target.setDate(target.getDate() + 1);
        target.setHours(9, 0, 0, 0);
      } else if (preset === "tomorrow-6pm") {
        target.setDate(target.getDate() + 1);
        target.setHours(18, 0, 0, 0);
      }
      document.getElementById("sched-date").value = target.toISOString().split("T")[0];
      document.getElementById("sched-time").value = `${String(target.getHours()).padStart(2, '0')}:${String(target.getMinutes()).padStart(2, '0')}`;
      showToast(`Schedule set to ${target.toLocaleString([], { month: "short", day: "numeric", hour: "2-digit", minute: "2-digit" })}`);
    });
  });

  const schedRadio = document.getElementById("mode-radio-scheduled");
  const instRadio = document.getElementById("mode-radio-instant");
  const schedFields = document.getElementById("composer-schedule-fields");

  const updateModeVisibility = () => {
    if (instRadio.checked) {
      schedFields.style.display = "none";
      btnSubmit.textContent = "⚡ Publish Immediately";
    } else {
      schedFields.style.display = "block";
      btnSubmit.textContent = State.editingPostId ? "💾 Save Changes" : "Schedule & Publish →";
    }
  };
  schedRadio.addEventListener("change", updateModeVisibility);
  instRadio.addEventListener("change", updateModeVisibility);

  btnDraft.addEventListener("click", () => handlePostSubmit("draft"));
  btnSubmit.addEventListener("click", () => {
    const isInstant = instRadio.checked;
    handlePostSubmit(isInstant ? "scheduled" : "scheduled", isInstant);
  });
}

function initComposerDefaults() {
  if (!State.editingPostId) {
    const dateInput = document.getElementById("sched-date");
    const timeInput = document.getElementById("sched-time");
    if (!dateInput.value) {
      const now = new Date(Date.now() + 2 * 60 * 60 * 1000);
      dateInput.value = now.toISOString().split("T")[0];
      timeInput.value = `${String(now.getHours()).padStart(2, '0')}:${String(now.getMinutes()).padStart(2, '0')}`;
    }
  }
}

async function uploadComposerMedia(file) {
  showToast(`Uploading ${file.name}...`);
  try {
    const res = await API.uploadMedia(file);
    if (res.success) {
      setComposerVideo(res.path, res.filename, res.url);
      showToast("✅ Video uploaded successfully!", "success");
      setTimeout(() => extractComposerFrame(res.path, 1.0), 300);
    } else {
      showToast(`Upload failed: ${res.error}`, "error");
    }
  } catch (e) {
    showToast(`Error: ${e.message}`, "error");
  }
}

async function uploadComposerThumbnail(file) {
  showToast(`Uploading thumbnail ${file.name}...`);
  try {
    const res = await API.uploadMedia(file);
    if (res.success) {
      setComposerThumbnail(res.path, res.url);
      showToast("✅ Thumbnail applied!", "success");
    } else {
      showToast(`Upload failed: ${res.error}`, "error");
    }
  } catch (e) {
    showToast(`Error: ${e.message}`, "error");
  }
}

async function extractComposerFrame(videoPath, timeSec) {
  showToast(`Extracting frame at ${timeSec.toFixed(1)}s...`);
  try {
    const res = await API.extractFrame(videoPath, timeSec);
    if (res.success) {
      setComposerThumbnail(res.path, res.url);
      showToast("📸 Snapped frame as thumbnail!", "success");
    } else {
      showToast(`Frame snap failed: ${res.error}`, "error");
    }
  } catch (e) {
    showToast(`Error: ${e.message}`, "error");
  }
}

function setComposerVideo(path, filename, streamUrl) {
  State.selectedMedia = { path, filename, url: streamUrl };
  const player = document.getElementById("composer-video-player");
  const container = document.getElementById("composer-video-container");

  player.src = streamUrl;
  container.style.display = "block";

  const titleInput = document.getElementById("composer-title");
  if (!titleInput.value) {
    const clean = (filename || path.split(/[\/\\]/).pop())
      .replace(/\.[^/.]+$/, "")
      .replace(/[_\-\.]+/g, " ")
      .trim();
    titleInput.value = clean;
    document.getElementById("composer-title-counter").textContent = `${clean.length} / 100`;
  }
}

function setComposerThumbnail(path, url) {
  State.selectedThumbnail = { path, url };
  const img = document.getElementById("composer-thumb-img");
  const empty = document.getElementById("composer-thumb-empty");

  img.src = url;
  img.style.display = "block";
  empty.style.display = "none";
}

function initTagChips() {
  const container = document.getElementById("composer-tags-container");
  const input = document.getElementById("composer-tag-input");

  input.addEventListener("keydown", (e) => {
    if (e.key === "Enter" || e.key === ",") {
      e.preventDefault();
      const val = input.value.trim().replace(/^,+|,+$/g, "");
      if (val && !State.composerTags.includes(val)) {
        State.composerTags.push(val);
        renderTagChips();
        input.value = "";
      }
    } else if (e.key === "Backspace" && !input.value && State.composerTags.length > 0) {
      State.composerTags.pop();
      renderTagChips();
    }
  });

  container.addEventListener("click", (e) => {
    if (e.target.classList.contains("tag-chip-remove")) {
      const idx = parseInt(e.target.dataset.index, 10);
      State.composerTags.splice(idx, 1);
      renderTagChips();
    }
  });
}

function renderTagChips() {
  const container = document.getElementById("composer-tags-container");
  const input = document.getElementById("composer-tag-input");
  container.querySelectorAll(".tag-chip").forEach(el => el.remove());

  State.composerTags.forEach((tag, idx) => {
    const chip = document.createElement("span");
    chip.className = "tag-chip";
    chip.style.cssText = "background: rgba(139, 92, 246, 0.2); color: #c4b5fd; padding: 3px 8px; border-radius: 4px; font-size: 11.5px; display: inline-flex; align-items: center; gap: 5px;";
    chip.innerHTML = `#${escapeHtml(tag)} <span class="tag-chip-remove" data-index="${idx}" style="cursor: pointer; font-weight: 700;">&times;</span>`;
    container.insertBefore(chip, input);
  });
}

async function handlePostSubmit(status = "scheduled", publishImmediately = false) {
  const title = document.getElementById("composer-title").value.trim();
  const description = document.getElementById("composer-desc").value.trim();
  const chkYt = document.getElementById("chk-platform-yt").checked;
  const chkFb = document.getElementById("chk-platform-fb").checked;

  if (!title) {
    showToast("Please enter a title for your post!", "error");
    document.getElementById("composer-title").focus();
    return;
  }

  const platforms = [];
  if (chkYt) platforms.push("youtube");
  if (chkFb) platforms.push("facebook");

  if (platforms.length === 0) {
    showToast("Select at least one target platform!", "error");
    return;
  }

  let scheduledAt = null;
  if (status === "scheduled" && !publishImmediately) {
    const dVal = document.getElementById("sched-date").value;
    const tVal = document.getElementById("sched-time").value || "12:00";
    if (!dVal) {
      showToast("Select a scheduled date and time!", "error");
      return;
    }
    scheduledAt = new Date(`${dVal}T${tVal}:00`).toISOString();
  }

  const payload = {
    title,
    description,
    tags: State.composerTags,
    platforms,
    scheduled_at: scheduledAt,
    video_path: State.selectedMedia.path || null,
    thumbnail_path: State.selectedThumbnail.path || null,
    status: status
  };

  showToast(State.editingPostId ? "Updating post..." : "Saving post...");

  try {
    let res;
    if (State.editingPostId) {
      res = await API.updatePost(State.editingPostId, payload);
    } else {
      res = await API.createPost(payload);
      if (!res.success && res.duplicate) {
        const proceed = window.confirm(
          `⚠️ WARNING: This video is already ${res.existing_post?.status || "uploaded"}!\n\n` +
          `Exact Title, Description & #Tags match an existing post ("${res.existing_post?.title || payload.title}").\n\n` +
          `Click OK to upload anyway, or Cancel to protect from duplicate upload.`
        );
        if (proceed) {
          payload.force = true;
          res = await API.createPost(payload);
        } else {
          showToast("🛡️ Duplicate upload cancelled.", "info");
          return;
        }
      }
    }

    if (res.success) {
      const savedPostId = res.post ? res.post.id : State.editingPostId;
      if (publishImmediately && savedPostId) {
        showToast("🚀 Publishing now to platforms...");
        API.publishPostNow(savedPostId).then(pubRes => {
          if (pubRes.success) showToast("✅ Published successfully!", "success");
          else showToast(`Publish error: ${pubRes.error}`, "error");
          refreshAllData();
        });
      } else {
        showToast(State.editingPostId ? "✅ Post updated!" : "✅ Post scheduled successfully!", "success");
      }

      resetComposer();
      window.navTo("page-my-posts");
      refreshAllData();
    } else {
      showToast(`Error: ${res.error}`, "error");
    }
  } catch (err) {
    showToast(`Error: ${err.message}`, "error");
  }
}

function resetComposer() {
  State.editingPostId = null;
  document.getElementById("composer-page-title").textContent = "Create New Post";
  document.getElementById("btn-composer-submit").textContent = "Schedule & Publish →";

  document.getElementById("composer-title").value = "";
  document.getElementById("composer-title-counter").textContent = "0 / 100";
  document.getElementById("composer-desc").value = "";
  document.getElementById("composer-desc-counter").textContent = "0 / 5000";

  document.getElementById("chk-platform-yt").checked = true;
  document.getElementById("chk-platform-fb").checked = true;

  document.getElementById("mode-radio-scheduled").checked = true;
  document.getElementById("composer-schedule-fields").style.display = "block";

  State.composerTags = [];
  renderTagChips();

  State.selectedMedia = { path: "", filename: "", url: "" };
  State.selectedThumbnail = { path: "", url: "" };

  const player = document.getElementById("composer-video-player");
  player.pause();
  player.removeAttribute("src");
  player.load();
  document.getElementById("composer-video-container").style.display = "none";

  const thumbImg = document.getElementById("composer-thumb-img");
  thumbImg.removeAttribute("src");
  thumbImg.style.display = "none";
  document.getElementById("composer-thumb-empty").style.display = "block";

  initComposerDefaults();
}

function loadPostIntoComposer(post) {
  State.editingPostId = post.id;
  document.getElementById("composer-page-title").textContent = "Edit Post";
  document.getElementById("btn-composer-submit").textContent = "💾 Save Changes";

  document.getElementById("composer-title").value = post.title || "";
  document.getElementById("composer-title-counter").textContent = `${(post.title || "").length} / 100`;
  document.getElementById("composer-desc").value = post.description || "";
  document.getElementById("composer-desc-counter").textContent = `${(post.description || "").length} / 5000`;

  document.getElementById("chk-platform-yt").checked = (post.platforms || []).includes("youtube");
  document.getElementById("chk-platform-fb").checked = (post.platforms || []).includes("facebook");

  State.composerTags = Array.isArray(post.tags) ? [...post.tags] : [];
  renderTagChips();

  if (post.video_path) {
    const fname = post.video_path.split(/[\/\\]/).pop();
    setComposerVideo(post.video_path, fname, `/api/media/file/${encodeURIComponent(fname)}`);
  }

  if (post.thumbnail_path) {
    const tname = post.thumbnail_path.split(/[\/\\]/).pop();
    setComposerThumbnail(post.thumbnail_path, `/api/media/file/${encodeURIComponent(tname)}`);
  }

  const schedVal = post.scheduled_time || post.scheduled_at;
  if (schedVal) {
    const sched = new Date(schedVal);
    if (!isNaN(sched.getTime())) {
      document.getElementById("sched-date").value = sched.toISOString().split("T")[0];
      document.getElementById("sched-time").value = `${String(sched.getHours()).padStart(2, '0')}:${String(sched.getMinutes()).padStart(2, '0')}`;
    }
  }

  window.navTo("page-create-post");
  showToast(`Loaded "${post.title.slice(0, 30)}..." into Composer`);
}

// ==========================================================
// 3. MEDIA LIBRARY
// ==========================================================
async function loadMediaLibrary() {
  const grid = document.getElementById("media-library-grid");
  grid.innerHTML = `<div style="grid-column: 1/-1; text-align: center; padding: 40px; color: var(--text-dim);">Loading media...</div>`;

  try {
    const res = await API.getMediaLibrary("all");
    if (res.success) {
      State.media = res.assets || [];
      renderMediaLibrary("all");
    }
  } catch (e) {
    grid.innerHTML = `<div style="grid-column: 1/-1; color: var(--danger);">Failed to load media</div>`;
  }

  document.querySelectorAll("#page-media-library .filter-tab").forEach(tab => {
    tab.addEventListener("click", () => {
      document.querySelectorAll("#page-media-library .filter-tab").forEach(t => t.classList.remove("active"));
      tab.classList.add("active");
      renderMediaLibrary(tab.getAttribute("data-filter"));
    });
  });

  const uploadInput = document.getElementById("media-library-upload-input");
  uploadInput.onchange = (e) => {
    if (e.target.files && e.target.files[0]) {
      API.uploadMedia(e.target.files[0]).then(r => {
        if (r.success) {
          showToast("Media uploaded to library!", "success");
          loadMediaLibrary();
        }
      });
    }
  };
}

function renderMediaLibrary(filter = "all") {
  const grid = document.getElementById("media-library-grid");
  let items = State.media;
  if (filter === "videos") items = items.filter(m => m.file_type === "video");
  if (filter === "images") items = items.filter(m => m.file_type === "image");

  document.getElementById("lib-count-all").textContent = State.media.length;
  document.getElementById("lib-count-videos").textContent = State.media.filter(m => m.file_type === "video").length;
  document.getElementById("lib-count-images").textContent = State.media.filter(m => m.file_type === "image").length;

  if (items.length === 0) {
    grid.innerHTML = `<div style="grid-column: 1/-1; text-align: center; padding: 40px; color: var(--text-dim);">No media assets found.</div>`;
    return;
  }

  grid.innerHTML = items.map(m => {
    const fname = m.file_path.split(/[\/\\]/).pop();
    const streamUrl = `/api/media/file/${encodeURIComponent(fname)}`;
    const isVid = m.file_type === "video";

    return `
      <div class="media-card">
        <div class="media-thumb-wrap" ${isVid ? `style="cursor:pointer;" title="Click to Preview Video" onclick="openVideoPreview({ videoPath: '${encodeURIComponent(m.file_path)}', fileName: '${encodeURIComponent(fname)}' })"` : ""}>
          ${isVid 
            ? `<video src="${streamUrl}" preload="metadata" muted></video><span class="media-badge-duration">${m.duration || '00:45'}</span>`
            : `<img src="${streamUrl}" alt="${escapeHtml(m.name)}" loading="lazy">`
          }
        </div>
        <div class="media-info">
          <div class="media-title" title="${escapeHtml(m.name)}">${escapeHtml(m.name)}</div>
          <div class="media-meta-row">
            <span>${m.size_mb || 0} MB • ${m.resolution || '1080p'}</span>
            <button class="btn-preset-sm" onclick="useMediaInComposer('${encodeURIComponent(m.file_path)}')">Use</button>
          </div>
        </div>
      </div>
    `;
  }).join("");

  const tbody = document.getElementById("media-library-tbody");
  if (tbody) {
    tbody.innerHTML = items.map(m => {
      const fname = m.file_path.split(/[\/\\]/).pop();
      const streamUrl = `/api/media/file/${encodeURIComponent(fname)}`;
      const isVid = m.file_type === "video";
      return `
        <tr>
          <td>
            <div style="display:flex; align-items:center; gap:10px;">
              <div ${isVid ? `onclick="openVideoPreview({ videoPath: '${encodeURIComponent(m.file_path)}', fileName: '${encodeURIComponent(fname)}' })" style="cursor:pointer; flex-shrink:0;" title="Click to Preview Video"` : `style="flex-shrink:0;"`}>
                ${isVid
                  ? `<video src="${streamUrl}" preload="metadata" muted style="width:52px; height:36px; border-radius:4px; object-fit:cover; background:#000;"></video>`
                  : `<img src="${streamUrl}" style="width:52px; height:36px; border-radius:4px; object-fit:cover;">`
                }
              </div>
              <span style="font-weight:600; color:#fff;">${escapeHtml(m.name)}</span>
            </div>
          </td>
          <td>${isVid ? "🎬 Video" : "🖼️ Image"}</td>
          <td>${m.size_mb || 0} MB</td>
          <td>${m.resolution || "1080p"}</td>
          <td style="text-align:right;">
            <button class="btn-preset-sm" onclick="useMediaInComposer('${encodeURIComponent(m.file_path)}')">Use</button>
          </td>
        </tr>
      `;
    }).join("");
  }
}

window.useMediaInComposer = function(encodedPath) {
  const path = decodeURIComponent(encodedPath);
  const fname = path.split(/[\/\\]/).pop();
  setComposerVideo(path, fname, `/api/media/file/${encodeURIComponent(fname)}`);
  setTimeout(() => extractComposerFrame(path, 1.0), 300);
  window.navTo("page-create-post");
  showToast(`Loaded ${fname} into Composer!`);
};

// ==========================================================
// 4. MY POSTS
// ==========================================================
function loadMyPosts() {
  document.querySelectorAll("#page-my-posts .filter-tab").forEach(tab => {
    tab.addEventListener("click", () => {
      document.querySelectorAll("#page-my-posts .filter-tab").forEach(t => t.classList.remove("active"));
      tab.classList.add("active");
      renderMyPosts(tab.getAttribute("data-filter"));
    });
  });
  renderMyPosts("all");
}

function renderMyPosts(filter = "all") {
  const tbody = document.getElementById("my-posts-tbody");
  let posts = State.posts;

  document.getElementById("posts-tab-all").textContent = posts.length;
  document.getElementById("posts-tab-pub").textContent = posts.filter(p => p.status === "published").length;
  document.getElementById("posts-tab-sched").textContent = posts.filter(p => p.status === "scheduled").length;
  document.getElementById("posts-tab-draft").textContent = posts.filter(p => p.status === "draft").length;

  if (filter !== "all") {
    posts = posts.filter(p => p.status === filter);
  }

  if (posts.length === 0) {
    tbody.innerHTML = `<tr><td colspan="5" style="text-align: center; padding: 40px; color: var(--text-dim);">No posts found.</td></tr>`;
    return;
  }

  tbody.innerHTML = posts.map(p => {
    const thumbUrl = p.thumbnail_path ? `/api/media/file/${encodeURIComponent(p.thumbnail_path.split(/[\/\\]/).pop())}` : "";

    let liveLinks = "";
    if (p.results && p.results.youtube && p.results.youtube.url) {
      liveLinks += `<a href="${escapeHtml(p.results.youtube.url)}" target="_blank" style="color: #ef4444; font-size: 11px; margin-left: 8px; text-decoration: none; font-weight: 600;">🔴 Watch YT</a>`;
    }
    if (p.results && p.results.facebook && p.results.facebook.url) {
      liveLinks += `<a href="${escapeHtml(p.results.facebook.url)}" target="_blank" style="color: #3b82f6; font-size: 11px; margin-left: 8px; text-decoration: none; font-weight: 600;">🔵 Watch FB</a>`;
    }

    const ytFailed = p.results && p.results.youtube && p.results.youtube.status === "failed";
    const fbFailed = p.results && p.results.facebook && p.results.facebook.status === "failed";
    const hasPlatformFailure = ytFailed || fbFailed || p.status === "failed";
    let failNotes = [];
    if (ytFailed) failNotes.push("YT Failed");
    if (fbFailed) failNotes.push("FB Failed");
    const errTip = p.last_error || (p.results?.facebook?.error || p.results?.youtube?.error || "");
    const isCloudSched = p.status === "scheduled" && (p.results?.youtube?.cloud_scheduled || p.results?.facebook?.cloud_scheduled);
    const cloudBadgeHtml = isCloudSched
      ? `<div style="font-size: 10px; color: #a78bfa; margin-top: 4px;" title="Uploaded to cloud server — PC can be turned off">☁️ Cloud Scheduled</div>`
      : "";
    const failBadgeHtml = failNotes.length > 0
      ? `<div title="${escapeHtml(errTip)}" style="font-size: 10px; color: #f87171; margin-top: 4px; cursor: help;">⚠️ ${failNotes.join(" • ")}</div>`
      : (p.status === "failed" && p.last_error ? `<div title="${escapeHtml(p.last_error)}" style="font-size: 10px; color: #f87171; margin-top: 4px; cursor: help;">⚠️ Error (hover)</div>` : cloudBadgeHtml);

    return `
      <tr>
        <td>
          <div class="post-row-title-cell">
            <div onclick="openVideoPreview({ postId: '${p.id}' })" style="cursor:pointer; position:relative; flex-shrink:0;" title="Click to Preview Video">
              ${thumbUrl ? `<img src="${thumbUrl}" class="post-row-thumb" alt="Thumbnail">` : `<div class="post-row-thumb" style="display:flex;align-items:center;justify-content:center;color:#fff;">🎬</div>`}
              <span style="position:absolute; inset:0; display:flex; align-items:center; justify-content:center; background:rgba(0,0,0,0.28); border-radius:6px; font-size:12px; color:#fff;">▶</span>
            </div>
            <div>
              <div style="font-weight: 600; color: #fff;">${escapeHtml(p.title)} ${liveLinks}</div>
              <div style="font-size: 11px; color: var(--text-dim); margin-top: 2px;">
                ${(p.tags || []).slice(0, 3).map(t => `#${escapeHtml(t)}`).join(" ")}
              </div>
            </div>
          </div>
        </td>
        <td>
          ${getPlatformBadges(p.platforms || [], p.results || {})}
        </td>
        <td>
          <span class="status-badge status-${p.status || 'draft'}">${(p.status || 'draft').toUpperCase()}</span>
          ${failBadgeHtml}
        </td>
        <td>
          <div>${formatDate(p.scheduled_time || p.scheduled_at || p.published_at || p.created_at)}</div>
        </td>
        <td style="text-align: right;">
          <div class="action-btns-group" style="justify-content: flex-end;">
            ${p.status !== 'published' || hasPlatformFailure ? `
              <button class="btn-table-action" onclick="triggerPublish('${p.id}')" title="${hasPlatformFailure ? 'Retry Failed Publish' : 'Publish Now'}">⚡</button>
              <button class="btn-table-action" onclick="triggerEdit('${p.id}')" title="Edit">✏️</button>
            ` : ""}
            <button class="btn-table-action del" onclick="triggerDelete('${p.id}')" title="Delete">🗑️</button>
          </div>
        </td>
      </tr>
    `;
  }).join("");

  const cardGrid = document.getElementById("my-posts-card-grid");
  if (cardGrid) {
    cardGrid.innerHTML = posts.map(p => {
      const thumbUrl = p.thumbnail_path ? `/api/media/file/${encodeURIComponent(p.thumbnail_path.split(/[\/\\]/).pop())}` : "";
      let liveLinks = "";
      if (p.results?.youtube?.url) liveLinks += `<a href="${escapeHtml(p.results.youtube.url)}" target="_blank" style="color:#ef4444; font-size:11px; text-decoration:none; font-weight:600;">🔴 Watch YT</a>`;
      if (p.results?.facebook?.url) liveLinks += `<a href="${escapeHtml(p.results.facebook.url)}" target="_blank" style="color:#3b82f6; font-size:11px; text-decoration:none; font-weight:600;">🔵 Watch FB</a>`;
      const ytFailed = p.results?.youtube?.status === "failed";
      const fbFailed = p.results?.facebook?.status === "failed";
      const hasFail = ytFailed || fbFailed || p.status === "failed";

      return `
        <div class="media-card">
          <div class="media-thumb-wrap" onclick="openVideoPreview({ postId: '${p.id}' })" style="cursor:pointer;" title="Click to Preview Video">
            ${thumbUrl ? `<img src="${thumbUrl}" alt="Thumbnail">` : `<div style="width:100%; height:100%; display:flex; align-items:center; justify-content:center; background:#090b16; font-size:28px;">🎬</div>`}
            <span class="media-badge-duration" style="background:rgba(0,0,0,0.75);">${(p.status || 'draft').toUpperCase()}</span>
          </div>
          <div class="media-info" style="display:flex; flex-direction:column; gap:6px;">
            <div class="media-title" title="${escapeHtml(p.title)}">${escapeHtml(p.title)}</div>
            <div style="display:flex; gap:8px; flex-wrap:wrap; align-items:center;">${liveLinks}</div>
            <div>${getPlatformBadges(p.platforms || [], p.results || {})}</div>
            <div class="media-meta-row" style="margin-top:auto;">
              <span style="font-size:11px;">${formatDate(p.scheduled_time || p.scheduled_at || p.published_at || p.created_at)}</span>
              <div style="display:flex; gap:4px;">
                ${p.status !== 'published' || hasFail ? `<button class="btn-table-action" onclick="triggerPublish('${p.id}')" title="Publish / Retry">⚡</button>` : ""}
                <button class="btn-table-action del" onclick="triggerDelete('${p.id}')" title="Delete">🗑️</button>
              </div>
            </div>
          </div>
        </div>
      `;
    }).join("");
  }
}

window.triggerPublish = async function(id) {
  showToast("⚡ Triggering publishing engine...");
  try {
    const res = await API.publishPostNow(id);
    if (res.success) {
      showToast("✅ Published successfully!", "success");
      refreshAllData();
    } else {
      showToast(`Error: ${res.error}`, "error");
    }
  } catch (e) {
    showToast(`Error: ${e.message}`, "error");
  }
};

window.triggerEdit = function(id) {
  const p = State.posts.find(x => x.id === id);
  if (p) loadPostIntoComposer(p);
};

window.triggerDelete = async function(id) {
  if (!confirm("Are you sure you want to delete this post?")) return;
  try {
    const res = await API.deletePost(id);
    if (res.success) {
      showToast("Post deleted");
      refreshAllData();
    }
  } catch (e) {
    showToast(`Delete failed: ${e.message}`, "error");
  }
};

// ==========================================================
// 5. SCHEDULE & CALENDAR
// ==========================================================
function initCalendarControls() {
  document.getElementById("btn-cal-prev").onclick = () => {
    State.calMonthOffset -= 1;
    renderCalendar();
  };
  document.getElementById("btn-cal-next").onclick = () => {
    State.calMonthOffset += 1;
    renderCalendar();
  };
  document.getElementById("btn-cal-today").onclick = () => {
    State.calMonthOffset = 0;
    renderCalendar();
  };
}

function renderCalendar() {
  const grid = document.getElementById("calendar-days-grid");
  const monthTitle = document.getElementById("cal-month-title");
  const sideHeader = document.getElementById("cal-side-header");
  const sideList = document.getElementById("cal-scheduled-list");

  const today = new Date();
  const currentMonthDate = new Date(today.getFullYear(), today.getMonth() + State.calMonthOffset, 1);
  const year = currentMonthDate.getFullYear();
  const month = currentMonthDate.getMonth();

  monthTitle.textContent = currentMonthDate.toLocaleString([], { month: "long", year: "numeric" });

  const dayNames = ["Sun", "Mon", "Tue", "Wed", "Thu", "Fri", "Sat"];
  let html = dayNames.map(d => `<div class="cal-header-cell">${d}</div>`).join("");

  const firstDayIndex = new Date(year, month, 1).getDay();
  const daysInMonth = new Date(year, month + 1, 0).getDate();
  const prevDaysInMonth = new Date(year, month, 0).getDate();

  for (let i = firstDayIndex - 1; i >= 0; i--) {
    const dNum = prevDaysInMonth - i;
    html += `<div class="cal-day-cell other-month"><div class="cal-day-num">${dNum}</div></div>`;
  }

  for (let d = 1; d <= daysInMonth; d++) {
    const dStr = `${year}-${String(month + 1).padStart(2, '0')}-${String(d).padStart(2, '0')}`;
    const dayPosts = State.posts.filter(p => {
      const s = p.scheduled_time || p.scheduled_at;
      return s && s.startsWith(dStr);
    });

    const isToday = (today.getFullYear() === year && today.getMonth() === month && today.getDate() === d);

    html += `
      <div class="cal-day-cell ${isToday ? 'active-day' : ''}" onclick="selectCalDay('${dStr}')">
        <div class="cal-day-num">${d}</div>
        ${dayPosts.slice(0, 2).map(p => `
          <div class="cal-event-chip" title="${escapeHtml(p.title)}">
            ${(p.platforms || []).includes('youtube') ? '🔴' : '🔵'} ${escapeHtml(p.title.slice(0, 16))}
          </div>
        `).join("")}
        ${dayPosts.length > 2 ? `<div style="font-size: 9px; color: var(--primary);">+${dayPosts.length - 2} more</div>` : ""}
      </div>
    `;
  }

  grid.innerHTML = html;

  const upcoming = State.posts.filter(p => p.status === "scheduled");
  sideHeader.textContent = `Scheduled Posts (${upcoming.length})`;
  if (upcoming.length === 0) {
    sideList.innerHTML = `<div style="color: var(--text-dim); font-size: 12.5px; padding: 20px 0;">No upcoming scheduled posts.</div>`;
  } else {
    sideList.innerHTML = upcoming.map(p => `
      <div style="background: var(--bg-surface); padding: 10px 12px; border-radius: var(--radius-md); border: 1px solid var(--border-subtle);">
        <div style="font-weight: 600; font-size: 13px; color: #fff;">${escapeHtml(p.title)}</div>
        <div style="display: flex; justify-content: space-between; align-items: center; margin-top: 6px; font-size: 11px; color: var(--text-dim);">
          <span>⏰ ${formatDate(p.scheduled_time || p.scheduled_at)}</span>
          <button class="btn-preset-sm" onclick="triggerEdit('${p.id}')">Edit</button>
        </div>
      </div>
    `).join("");
  }
}

window.selectCalDay = function(dateStr) {
  const dayPosts = State.posts.filter(p => (p.scheduled_time || p.scheduled_at || "").startsWith(dateStr));
  showToast(`${dateStr}: ${dayPosts.length} post(s) scheduled`);
};

// ==========================================================
// 6. POSTS QUEUE
// ==========================================================
function loadQueue() {
  document.querySelectorAll("#page-queue .filter-tab").forEach(tab => {
    tab.addEventListener("click", () => {
      document.querySelectorAll("#page-queue .filter-tab").forEach(t => t.classList.remove("active"));
      tab.classList.add("active");
      renderQueue(tab.getAttribute("data-filter"));
    });
  });

  const btnRefresh = document.getElementById("btn-refresh-queue");
  if (btnRefresh) {
    btnRefresh.onclick = () => {
      refreshAllData();
      showToast("Queue refreshed");
    };
  }

  renderQueue("upcoming");
}

function renderQueue(filter = "upcoming") {
  const tbody = document.getElementById("queue-tbody");
  const posts = State.posts;

  const upcomingPosts = posts.filter(p => p.status === "scheduled");
  const processingPosts = posts.filter(p => p.status === "publishing");
  const completedPosts = posts.filter(p => p.status === "published");
  const failedPosts = posts.filter(p => p.status === "failed");

  document.getElementById("queue-tab-upcoming").textContent = upcomingPosts.length;
  document.getElementById("queue-tab-proc").textContent = processingPosts.length;
  document.getElementById("queue-tab-done").textContent = completedPosts.length;
  document.getElementById("queue-tab-fail").textContent = failedPosts.length;

  let activeList = upcomingPosts;
  if (filter === "processing") activeList = processingPosts;
  else if (filter === "completed") activeList = completedPosts;
  else if (filter === "failed") activeList = failedPosts;

  if (activeList.length === 0) {
    tbody.innerHTML = `<tr><td colspan="5" style="text-align: center; padding: 40px; color: var(--text-dim);">No tasks in ${filter} queue.</td></tr>`;
    const qGrid = document.getElementById("queue-card-grid");
    if (qGrid) qGrid.innerHTML = `<div style="grid-column:1/-1; text-align:center; padding:40px; color:var(--text-dim);">No tasks in ${filter} queue.</div>`;
    return;
  }

  const qGrid = document.getElementById("queue-card-grid");
  if (qGrid) {
    qGrid.innerHTML = activeList.map(p => {
      const thumbUrl = p.thumbnail_path ? `/api/media/file/${encodeURIComponent(p.thumbnail_path.split(/[\/\\]/).pop())}` : "";
      return `
        <div class="media-card">
          <div class="media-thumb-wrap" onclick="openVideoPreview({ postId: '${p.id}' })" style="cursor:pointer;" title="Click to Preview Video">
            ${thumbUrl ? `<img src="${thumbUrl}" alt="Thumbnail">` : `<div style="width:100%; height:100%; display:flex; align-items:center; justify-content:center; background:#090b16; font-size:28px;">🎬</div>`}
            <span class="media-badge-duration">${p.status.toUpperCase()}</span>
          </div>
          <div class="media-info" style="display:flex; flex-direction:column; gap:6px;">
            <div class="media-title" title="${escapeHtml(p.title)}">${escapeHtml(p.title)}</div>
            <div>${getPlatformBadges(p.platforms || [], p.results || {})}</div>
            <div class="media-meta-row" style="margin-top:auto;">
              <span style="font-size:11px;">${formatDate(p.scheduled_time || p.scheduled_at || p.created_at)}</span>
              <div style="display:flex; gap:4px;">
                ${p.status !== 'published' ? `<button class="btn-table-action" onclick="triggerPublish('${p.id}')" title="Publish Now">⚡</button>` : ""}
                <button class="btn-table-action del" onclick="triggerDelete('${p.id}')" title="Delete">🗑️</button>
              </div>
            </div>
          </div>
        </div>
      `;
    }).join("");
  }

  tbody.innerHTML = activeList.map(p => `
    <tr>
      <td>${formatDate(p.scheduled_time || p.scheduled_at || p.created_at)}</td>
      <td style="font-weight: 600; color: #fff;">${escapeHtml(p.title)}</td>
      <td>
        ${getPlatformBadges(p.platforms || [])}
      </td>
      <td>
        <span class="status-badge status-${p.status}">${p.status.toUpperCase()}</span>
      </td>
      <td style="text-align: right;">
        <div class="action-btns-group" style="justify-content: flex-end;">
          <button class="btn-table-action" onclick="triggerPublish('${p.id}')" title="Publish Now">⚡</button>
          <button class="btn-table-action" onclick="triggerEdit('${p.id}')" title="Edit">✏️</button>
          <button class="btn-table-action del" onclick="triggerDelete('${p.id}')" title="Delete">🗑️</button>
        </div>
      </td>
    </tr>
  `).join("");
}

// ==========================================================
// 7. DOWNLOADS
// ==========================================================
async function loadDownloads() {
  const label = document.getElementById("downloads-folder-label");
  const tbody = document.getElementById("downloads-tbody");
  tbody.innerHTML = `<tr><td colspan="4" style="text-align: center; padding: 30px; color: var(--text-dim);">Scanning download directory...</td></tr>`;

  try {
    const res = await API.getDownloadedMedia();
    if (res.success) {
      State.downloads = res.videos || [];
      label.textContent = `Folder: ${res.directory || res.download_dir}`;
      renderDownloads();
    }
  } catch (e) {
    tbody.innerHTML = `<tr><td colspan="4" style="color: var(--danger);">Failed to scan downloads</td></tr>`;
  }

  const btnScan = document.getElementById("btn-scan-downloads");
  if (btnScan) {
    btnScan.onclick = () => {
      loadDownloads();
      showToast("Scanned download directory");
    };
  }
}

function renderDownloads() {
  const tbody = document.getElementById("downloads-tbody");
  const selectAllChk = document.getElementById("downloads-select-all");
  if (!State.selectedDownloadIndices) State.selectedDownloadIndices = new Set();

  if (State.downloads.length === 0) {
    tbody.innerHTML = `<tr><td colspan="5" style="text-align: center; padding: 40px; color: var(--text-dim);">No videos found in download directory.</td></tr>`;
    updateBulkDownloadBtn();
    return;
  }

  tbody.innerHTML = State.downloads.map((v, idx) => {
    const streamUrl = `/api/media/file/${encodeURIComponent(v.name)}`;
    const modDate = typeof v.modified === "number" ? new Date(v.modified * 1000).toLocaleString([], { month: "short", day: "numeric", hour: "2-digit", minute: "2-digit" }) : v.modified;
    const isChecked = State.selectedDownloadIndices.has(idx);
    const displayTitle = v.title || v.name;
    const tagCount = Array.isArray(v.tags) ? v.tags.length : 0;
    const hasDesc = Boolean(v.description && v.description.trim().length > 0);
    const metaBadges = v.has_metadata
      ? `<span style="font-size:10.5px; color:#34d399; background:rgba(16,185,129,0.12); padding:2px 6px; border-radius:4px;">✅ Auto-Title${hasDesc ? " + Desc" : ""}${tagCount ? ` + ${tagCount} #Tags` : ""}</span>`
      : `<span style="font-size:10.5px; color:var(--text-dim);">Filename fallback</span>`;
    const dupBadge = v.duplicate_post
      ? `<span title="Exact Title + Description + #Tags already ${escapeHtml(v.duplicate_post.status)}" style="font-size:10.5px; color:#fbbf24; background:rgba(245,158,11,0.16); border:1px solid rgba(245,158,11,0.35); padding:2px 6px; border-radius:4px;">⚠️ Already ${escapeHtml(v.duplicate_post.status.toUpperCase())}</span>`
      : "";

    return `
      <tr>
        <td>
          <input type="checkbox" class="dl-row-chk" data-idx="${idx}" ${isChecked ? "checked" : ""} style="width: 16px; height: 16px; accent-color: var(--accent-purple); cursor: pointer;">
        </td>
        <td>
          <div style="display: flex; align-items: center; gap: 12px;">
            <div onclick="openVideoPreview({ videoPath: '${encodeURIComponent(v.path)}', fileName: '${encodeURIComponent(v.name)}' })" style="cursor:pointer; position:relative; flex-shrink:0;" title="Click to Preview Video">
              <video src="${streamUrl}" preload="metadata" muted style="width: 54px; height: 38px; border-radius: 4px; object-fit: cover; background: #000; display:block;"></video>
              <span style="position:absolute; inset:0; display:flex; align-items:center; justify-content:center; background:rgba(0,0,0,0.28); border-radius:4px; font-size:11px; color:#fff;">▶</span>
            </div>
            <div style="min-width: 0;">
              <div style="font-weight: 600; color: #fff; white-space: nowrap; overflow: hidden; text-overflow: ellipsis; max-width: 380px;" title="${escapeHtml(displayTitle)}">${escapeHtml(displayTitle)}</div>
              <div style="display: flex; gap: 6px; align-items: center; flex-wrap: wrap; margin-top: 3px;">${metaBadges}${dupBadge}</div>
            </div>
          </div>
        </td>
        <td>${v.size_mb} MB</td>
        <td>${modDate}</td>
        <td style="text-align: right;">
          <button class="btn-primary" style="padding: 6px 14px; font-size: 12px;" onclick="importDownloadedClip(${idx})">
            ⚡ Import to Post
          </button>
        </td>
      </tr>
    `;
  }).join("");

  tbody.querySelectorAll(".dl-row-chk").forEach(chk => {
    chk.addEventListener("change", () => {
      const idx = parseInt(chk.dataset.idx, 10);
      if (chk.checked) State.selectedDownloadIndices.add(idx);
      else State.selectedDownloadIndices.delete(idx);
      if (selectAllChk) selectAllChk.checked = State.selectedDownloadIndices.size === State.downloads.length && State.downloads.length > 0;
      updateBulkDownloadBtn();
    });
  });

  const dlGrid = document.getElementById("downloads-card-grid");
  if (dlGrid) {
    dlGrid.innerHTML = State.downloads.map((v, idx) => {
      const streamUrl = `/api/media/file/${encodeURIComponent(v.name)}`;
      const isChecked = State.selectedDownloadIndices.has(idx);
      const displayTitle = v.title || v.name;
      const tagCount = Array.isArray(v.tags) ? v.tags.length : 0;
      const dupBadge = v.duplicate_post
        ? `<span style="font-size:10px; color:#fbbf24; background:rgba(245,158,11,0.18); padding:2px 6px; border-radius:4px;">⚠️ Already ${escapeHtml(v.duplicate_post.status.toUpperCase())}</span>`
        : "";
      return `
        <div class="media-card" style="${isChecked ? "border-color: var(--accent-purple);" : ""}">
          <div class="media-thumb-wrap" onclick="openVideoPreview({ videoPath: '${encodeURIComponent(v.path)}', fileName: '${encodeURIComponent(v.name)}' })" style="cursor:pointer;" title="Click to Preview Video">
            <video src="${streamUrl}" preload="metadata" muted></video>
            <input type="checkbox" class="dl-card-chk" data-idx="${idx}" ${isChecked ? "checked" : ""} onclick="event.stopPropagation();" style="position:absolute; top:8px; left:8px; width:18px; height:18px; accent-color:var(--accent-purple); cursor:pointer; z-index:2;">
            <span class="media-badge-duration">${v.size_mb} MB</span>
          </div>
          <div class="media-info" style="display:flex; flex-direction:column; gap:5px;">
            <div class="media-title" title="${escapeHtml(displayTitle)}">${escapeHtml(displayTitle)}</div>
            <div style="display:flex; gap:4px; flex-wrap:wrap;">
              ${v.has_metadata ? `<span style="font-size:10px; color:#34d399; background:rgba(16,185,129,0.12); padding:2px 6px; border-radius:4px;">✅ Auto-Title${tagCount ? ` + ${tagCount} #Tags` : ""}</span>` : ""}
              ${dupBadge}
            </div>
            <div class="media-meta-row" style="margin-top:auto;">
              <span></span>
              <button class="btn-primary" style="padding:4px 10px; font-size:11px;" onclick="importDownloadedClip(${idx})">⚡ Import</button>
            </div>
          </div>
        </div>
      `;
    }).join("");

    dlGrid.querySelectorAll(".dl-card-chk").forEach(chk => {
      chk.addEventListener("change", () => {
        const idx = parseInt(chk.dataset.idx, 10);
        if (chk.checked) State.selectedDownloadIndices.add(idx);
        else State.selectedDownloadIndices.delete(idx);
        renderDownloads();
      });
    });
  }

  if (selectAllChk) {
    selectAllChk.checked = State.selectedDownloadIndices.size === State.downloads.length && State.downloads.length > 0;
    selectAllChk.onchange = () => {
      if (selectAllChk.checked) {
        State.downloads.forEach((_, i) => State.selectedDownloadIndices.add(i));
      } else {
        State.selectedDownloadIndices.clear();
      }
      renderDownloads();
    };
  }
  updateBulkDownloadBtn();
}

function updateBulkDownloadBtn() {
  const btn = document.getElementById("btn-bulk-upload-selected");
  const countEl = document.getElementById("bulk-selected-count");
  const count = State.selectedDownloadIndices ? State.selectedDownloadIndices.size : 0;
  if (countEl) countEl.textContent = count;
  if (btn) {
    btn.disabled = count === 0;
    btn.style.opacity = count === 0 ? "0.5" : "1";
  }
}

document.addEventListener("DOMContentLoaded", () => {
  const bulkBtn = document.getElementById("btn-bulk-upload-selected");
  const closeBulkBtn = document.getElementById("btn-close-bulk-modal");
  const cancelBulkBtn = document.getElementById("btn-cancel-bulk-modal");
  const submitBulkBtn = document.getElementById("btn-submit-bulk-upload");
  const modeSel = document.getElementById("bulk-publish-mode");

  if (bulkBtn) bulkBtn.addEventListener("click", openBulkUploadModal);
  if (closeBulkBtn) closeBulkBtn.addEventListener("click", () => { document.getElementById("bulk-upload-modal").style.display = "none"; });
  if (cancelBulkBtn) cancelBulkBtn.addEventListener("click", () => { document.getElementById("bulk-upload-modal").style.display = "none"; });
  if (modeSel) {
    modeSel.addEventListener("change", () => {
      const isNow = modeSel.value === "now";
      document.getElementById("bulk-start-time").style.display = isNow ? "none" : "inline-block";
      document.getElementById("bulk-interval-mins").style.display = isNow ? "none" : "inline-block";
    });
  }
  if (submitBulkBtn) submitBulkBtn.addEventListener("click", submitBulkUpload);
});

function openBulkUploadModal() {
  const indices = Array.from(State.selectedDownloadIndices || []).sort((a, b) => a - b);
  if (indices.length === 0) return;

  const modal = document.getElementById("bulk-upload-modal");
  const itemsWrap = document.getElementById("bulk-modal-items");
  document.getElementById("bulk-modal-count").textContent = indices.length;

  // Set default start time to +15 mins from now
  const dt = new Date(Date.now() + 15 * 60000);
  const localIso = new Date(dt.getTime() - dt.getTimezoneOffset() * 60000).toISOString().slice(0, 16);
  document.getElementById("bulk-start-time").value = localIso;

  let dupCount = 0;
  const cardsHtml = indices.map((dlIdx, pos) => {
    const v = State.downloads[dlIdx];
    const titleVal = (v.title || v.name.replace(/\.[^/.]+$/, "")).slice(0, 100);
    const descVal = v.description || "";
    const tagsStr = Array.isArray(v.tags) ? v.tags.map(t => `#${t}`).join(" ") : "";
    const isDup = Boolean(v.duplicate_post);
    if (isDup) dupCount++;
    const dupTag = isDup
      ? `<span style="float:right; font-size:11px; color:#fbbf24; background:rgba(245,158,11,0.18); border:1px solid rgba(245,158,11,0.4); padding:2px 8px; border-radius:6px;">⚠️ Duplicate (${escapeHtml(v.duplicate_post.status)})</span>`
      : "";

    return `
      <div class="bulk-item-card" data-path="${escapeHtml(v.path)}" style="background: rgba(255,255,255,0.03); border: 1px solid ${isDup ? "rgba(245,158,11,0.45)" : "var(--border-subtle)"}; border-radius: 10px; padding: 14px;">
        <div style="font-size: 11.5px; color: #a78bfa; font-weight: 700; margin-bottom: 8px;">Video #${pos + 1} • ${escapeHtml(v.name)} ${dupTag}</div>
        <div style="display: grid; gap: 8px;">
          <input type="text" class="form-input bulk-item-title" value="${escapeHtml(titleVal)}" maxlength="100" placeholder="Video Title" style="font-size: 13px; font-weight: 600;">
          <textarea class="form-textarea bulk-item-desc" rows="2" placeholder="Description" style="font-size: 12px; resize: vertical;">${escapeHtml(descVal)}</textarea>
          <input type="text" class="form-input bulk-item-tags" value="${escapeHtml(tagsStr)}" placeholder="#tags (space or comma separated)" style="font-size: 12px; color: #38bdf8;">
        </div>
      </div>
    `;
  }).join("");

  const dupBanner = dupCount > 0
    ? `<div style="background: rgba(245,158,11,0.14); border: 1px solid rgba(245,158,11,0.4); color: #fde68a; padding: 10px 14px; border-radius: 8px; font-size: 12.5px; display: flex; justify-content: space-between; align-items: center; gap: 10px;">
        <span>⚠️ <strong>Warning:</strong> ${dupCount} video(s) already match an uploaded/scheduled post (Title + Description + #Tags) and will be skipped automatically.</span>
        <label style="display:flex; align-items:center; gap:6px; cursor:pointer; white-space:nowrap; font-weight:600; color:#fff;">
          <input type="checkbox" id="bulk-skip-duplicates" checked style="accent-color:#f59e0b; width:15px; height:15px;">
          <span>Skip Duplicates</span>
        </label>
      </div>`
    : "";

  itemsWrap.innerHTML = dupBanner + cardsHtml;

  modal.style.display = "flex";
}

async function submitBulkUpload() {
  const platforms = [];
  if (document.getElementById("bulk-plat-youtube").checked) platforms.push("youtube");
  if (document.getElementById("bulk-plat-facebook").checked) platforms.push("facebook");
  if (platforms.length === 0) {
    showToast("❌ Select at least YouTube or Facebook!", "error");
    return;
  }

  const cards = Array.from(document.querySelectorAll("#bulk-modal-items .bulk-item-card"));
  const items = cards.map(card => {
    const rawTags = card.querySelector(".bulk-item-tags").value || "";
    const tags = rawTags.split(/[\s,]+/).map(s => s.replace(/^#/, "").trim()).filter(Boolean);
    return {
      video_path: card.dataset.path,
      title: card.querySelector(".bulk-item-title").value.trim(),
      description: card.querySelector(".bulk-item-desc").value.trim(),
      tags: tags
    };
  });

  const publishMode = document.getElementById("bulk-publish-mode").value;
  const startTime = document.getElementById("bulk-start-time").value;
  const intervalMins = parseInt(document.getElementById("bulk-interval-mins").value, 10) || 120;

  const btn = document.getElementById("btn-submit-bulk-upload");
  btn.disabled = true;
  btn.textContent = `⏳ Queuing ${items.length} Videos...`;

  const skipDupChk = document.getElementById("bulk-skip-duplicates");
  const skipDuplicates = skipDupChk ? skipDupChk.checked : true;

  try {
    const res = await API.bulkCreatePosts({
      items,
      platforms,
      publish_mode: publishMode,
      start_time: startTime,
      interval_minutes: intervalMins,
      skip_duplicates: skipDuplicates,
      force: !skipDuplicates
    });
    if (res.success) {
      document.getElementById("bulk-upload-modal").style.display = "none";
      State.selectedDownloadIndices.clear();
      renderDownloads();
      const skipNote = res.skipped_count ? ` (Skipped ${res.skipped_count} duplicate(s))` : "";
      showToast(`🚀 Queued ${res.created_count} videos${skipNote}!`, "success");
      await loadAllData();
      window.navTo("page-my-posts");
    } else {
      showToast(`❌ ${res.error || "Bulk upload failed"}`, "error");
    }
  } catch (e) {
    showToast("❌ Server error during bulk upload", "error");
  } finally {
    btn.disabled = false;
    btn.textContent = "🚀 Publish / Schedule All";
  }
}

window.importDownloadedClip = function(index) {
  const v = State.downloads[index];
  if (!v) return;

  const streamUrl = `/api/media/file/${encodeURIComponent(v.name)}`;
  setComposerVideo(v.path, v.name, streamUrl);

  const cleanTitle = (v.title || v.name.replace(/\.[^/.]+$/, "").replace(/[_\-\.]+/g, " ")).slice(0, 100);
  const descVal = v.description || "";
  document.getElementById("composer-title").value = cleanTitle;
  document.getElementById("composer-title-counter").textContent = `${cleanTitle.length} / 100`;

  const descEl = document.getElementById("composer-desc");
  if (descEl) {
    descEl.value = descVal;
    const descCounter = document.getElementById("composer-desc-counter");
    if (descCounter) descCounter.textContent = `${descVal.length} / 5000`;
  }

  if (Array.isArray(v.tags) && v.tags.length > 0 && typeof renderComposerTags === "function") {
    State.composerTags = [...v.tags];
    renderComposerTags();
  }

  setTimeout(() => extractComposerFrame(v.path, 1.0), 300);
  window.navTo("page-create-post");
  showToast(`✅ Auto-filled Title, Desc & #Tags for "${cleanTitle.slice(0, 30)}..."`, "success");
};

// ==========================================================
// 7B. LIGHTWEIGHT VIDEO PREVIEW PLAYER
// ==========================================================
(function initVideoPreviewPlayer() {
  const modal = document.getElementById("video-preview-modal");
  const vid = document.getElementById("vp-video");
  const closeBtn = document.getElementById("btn-close-video-preview");
  const ratioSel = document.getElementById("vp-ratio-select");
  const qualSel = document.getElementById("vp-quality-select");
  const qualBadge = document.getElementById("vp-quality-badge");
  const ccBtn = document.getElementById("vp-cc-btn");

  if (!modal || !vid) return;

  const closePlayer = () => {
    vid.pause();
    vid.removeAttribute("src");
    vid.load();
    modal.style.display = "none";
  };

  if (closeBtn) closeBtn.addEventListener("click", closePlayer);
  modal.addEventListener("click", (e) => { if (e.target === modal) closePlayer(); });
  document.addEventListener("keydown", (e) => {
    if (e.key === "Escape" && modal.style.display === "flex") closePlayer();
  });

  // Speed pills
  modal.querySelectorAll(".vp-pill[data-speed]").forEach(btn => {
    btn.addEventListener("click", () => {
      const spd = parseFloat(btn.dataset.speed) || 1;
      vid.playbackRate = spd;
      modal.querySelectorAll(".vp-pill[data-speed]").forEach(b => b.classList.remove("active"));
      btn.classList.add("active");
    });
  });

  // Ratio / Zoom
  if (ratioSel) {
    ratioSel.addEventListener("change", () => {
      const val = ratioSel.value;
      if (val === "fit") {
        vid.style.objectFit = "contain";
        vid.style.transform = "scale(1)";
      } else if (val === "fill") {
        vid.style.objectFit = "cover";
        vid.style.transform = "scale(1)";
      } else if (val === "zoom100") {
        vid.style.objectFit = "contain";
        vid.style.transform = "scale(1.0)";
      } else if (val === "zoom125") {
        vid.style.objectFit = "contain";
        vid.style.transform = "scale(1.25)";
      } else if (val === "zoom150") {
        vid.style.objectFit = "contain";
        vid.style.transform = "scale(1.5)";
      }
    });
  }

  // Quality display
  vid.addEventListener("loadedmetadata", () => {
    if (qualBadge && vid.videoWidth && vid.videoHeight) {
      qualBadge.textContent = `${vid.videoWidth}×${vid.videoHeight}`;
    }
  });
  if (qualSel) {
    qualSel.addEventListener("change", () => {
      if (qualBadge) {
        qualBadge.textContent = qualSel.value === "auto" && vid.videoHeight
          ? `${vid.videoWidth}×${vid.videoHeight}`
          : qualSel.value.toUpperCase();
      }
    });
  }

  // Subtitles toggle
  if (ccBtn) {
    ccBtn.addEventListener("click", () => {
      const tracks = vid.textTracks;
      if (!tracks || tracks.length === 0) {
        showToast("ℹ️ No embedded subtitle track found for this video.", "info");
        return;
      }
      const isShowing = tracks[0].mode === "showing";
      tracks[0].mode = isShowing ? "hidden" : "showing";
      ccBtn.classList.toggle("active", !isShowing);
    });
  }

  window.openVideoPreview = function({ postId = null, videoPath = "", fileName = "" } = {}) {
    const decPath = videoPath ? decodeURIComponent(videoPath) : "";
    const decName = fileName ? decodeURIComponent(fileName) : "";

    let post = null;
    if (postId) {
      post = (State.posts || []).find(p => p.id === postId);
    } else {
      const targetName = decName || (decPath ? decPath.split(/[\/\\]/).pop() : "");
      post = (State.posts || []).find(p =>
        (p.video_path && decPath && p.video_path === decPath) ||
        (p.video_path && targetName && p.video_path.split(/[\/\\]/).pop() === targetName)
      );
    }

    const resolvedPath = post?.video_path || decPath;
    const resolvedName = resolvedPath ? resolvedPath.split(/[\/\\]/).pop() : decName;
    if (!resolvedName) {
      showToast("❌ No video file attached to this post.", "error");
      return;
    }

    // Reset player state
    vid.src = `/api/media/file/${encodeURIComponent(resolvedName)}`;
    vid.playbackRate = 1;
    vid.style.objectFit = "contain";
    vid.style.transform = "scale(1)";
    if (ratioSel) ratioSel.value = "fit";
    if (qualSel) qualSel.value = "auto";
    if (qualBadge) qualBadge.textContent = "Loading...";
    modal.querySelectorAll(".vp-pill[data-speed]").forEach(b => b.classList.toggle("active", b.dataset.speed === "1"));

    // Render Publish / Schedule Status & Channel Links below video
    const statusInfo = document.getElementById("vp-status-info");
    const linksWrap = document.getElementById("vp-channel-links");

    if (!post) {
      statusInfo.innerHTML = `<span style="color:#94a3b8; font-weight:600;">⏳ Not Scheduled / Not Published Yet</span>`;
      linksWrap.innerHTML = `<button class="btn-primary" style="padding:5px 12px; font-size:11.5px;" onclick="document.getElementById('btn-close-video-preview').click(); useMediaInComposer('${encodeURIComponent(resolvedPath)}')">⚡ Schedule / Publish</button>`;
    } else {
      const st = (post.status || "draft").toUpperCase();
      const when = post.scheduled_time || post.published_at || "";
      const whenText = when ? ` • ${formatDate(when)}` : "";
      const stColor = post.status === "published" ? "#34d399" : (post.status === "scheduled" ? "#a78bfa" : "#f87171");
      statusInfo.innerHTML = `<span style="color:${stColor}; font-weight:700;">${post.status === "published" ? "✅" : "📅"} ${st}</span><span style="color:var(--text-dim); font-size:11.5px;">${whenText}</span>`;

      const plats = post.platforms || [];
      const res = post.results || {};
      let linksHtml = "";

      if (plats.includes("youtube")) {
        const ytUrl = res.youtube?.url || "https://studio.youtube.com";
        const ytBadge = res.youtube?.status === "published" ? "✅ Watch YT" : (res.youtube?.status === "failed" ? "❌ YT Failed" : "📅 YT (33J5)");
        linksHtml += `<a href="${escapeHtml(ytUrl)}" target="_blank" style="display:inline-flex; align-items:center; gap:5px; padding:4px 10px; border-radius:8px; background:rgba(255,0,0,0.12); border:1px solid rgba(255,0,0,0.35); color:#fff; font-size:11.5px; font-weight:600; text-decoration:none;">${ICONS.youtube} ${ytBadge}</a>`;
      }
      if (plats.includes("facebook")) {
        const fbUrl = res.facebook?.url || "https://www.facebook.com/1454914534367898";
        const fbBadge = res.facebook?.status === "published" ? "✅ Watch FB" : (res.facebook?.status === "failed" ? "❌ FB Failed" : "📅 FB (Movie Real)");
        linksHtml += `<a href="${escapeHtml(fbUrl)}" target="_blank" style="display:inline-flex; align-items:center; gap:5px; padding:4px 10px; border-radius:8px; background:rgba(24,119,242,0.12); border:1px solid rgba(24,119,242,0.35); color:#fff; font-size:11.5px; font-weight:600; text-decoration:none;">${ICONS.facebook} ${fbBadge}</a>`;
      }
      linksWrap.innerHTML = linksHtml;
    }

    modal.style.display = "flex";
    vid.play().catch(() => {});
  };
})();

// ==========================================================
// 8. SETTINGS
// ==========================================================
async function loadSettings() {
  try {
    const res = await API.getSettings();
    if (res.success) {
      if (res.account) {
        document.getElementById("set-acc-name").value = res.account.name || "Rajan Prasaila Yadav";
        document.getElementById("set-acc-email").value = res.account.email || "";
      }
      if (res.platforms) {
        const yt = res.platforms.youtube;
        const fb = res.platforms.facebook;
        if (yt && yt.connected) {
          document.getElementById("set-yt-name").textContent = `YouTube: ${yt.channel_title}`;
          document.getElementById("set-yt-id").textContent = "YouTube Data API v3 • OAuth Connected";
          document.getElementById("set-yt-badge").className = "status-badge status-published";
          document.getElementById("set-yt-badge").textContent = "Connected";
          const platYt = document.getElementById("set-plat-yt-badge");
          if (platYt) { platYt.className = "status-badge status-published"; platYt.textContent = "Connected"; }
        }
        if (fb) {
          document.getElementById("set-fb-name").textContent = `Facebook: ${fb.page_name || 'Facebook Page'}`;
          document.getElementById("set-fb-id").textContent = "Facebook Graph API v21.0 • Reels Enabled";
          document.getElementById("set-fb-badge").className = fb.connected ? "status-badge status-published" : "status-badge status-failed";
          document.getElementById("set-fb-badge").textContent = fb.connected ? "Connected" : "Token Expired";
          const platFb = document.getElementById("set-plat-fb-badge");
          if (platFb) {
            platFb.className = fb.connected ? "status-badge status-published" : "status-badge status-failed";
            platFb.textContent = fb.connected ? "Connected" : "Token Expired";
          }
        }
      }
    }
  } catch (e) {
    console.error("Settings load error:", e);
  }

  // Settings Subtabs (Account Details <-> Connected Platforms)
  const tabAcc = document.getElementById("set-tab-account");
  const tabPlat = document.getElementById("set-tab-platforms");
  const panelAcc = document.getElementById("set-panel-account");
  const panelPlat = document.getElementById("set-panel-platforms");
  if (tabAcc && tabPlat && panelAcc && panelPlat) {
    tabAcc.onclick = () => {
      panelAcc.style.display = "block";
      panelPlat.style.display = "none";
      tabAcc.style.background = "rgba(139,92,246,0.15)";
      tabAcc.style.borderColor = "var(--primary)";
      tabPlat.style.background = "transparent";
      tabPlat.style.borderColor = "transparent";
    };
    tabPlat.onclick = () => {
      panelAcc.style.display = "none";
      panelPlat.style.display = "block";
      tabPlat.style.background = "rgba(139,92,246,0.15)";
      tabPlat.style.borderColor = "var(--primary)";
      tabAcc.style.background = "transparent";
      tabAcc.style.borderColor = "transparent";
    };
  }
  const btnRefreshPlat = document.getElementById("btn-refresh-platforms");
  if (btnRefreshPlat) {
    btnRefreshPlat.onclick = () => {
      loadSettings();
      showToast("🔄 Platform status refreshed!", "info");
    };
  }

  const btnSave = document.getElementById("btn-save-settings");
  if (btnSave) {
    btnSave.onclick = async () => {
      const name = document.getElementById("set-acc-name").value;
      const email = document.getElementById("set-acc-email").value;
      await API.saveSettings({ account_name: name, account_email: email });
      showToast("Settings saved successfully!", "success");
    };
  }
}

// ==========================================================
// 9. ANALYTICS (IMAGE 5 GLOWING AREA CURVE & DONUT CHART)
// ==========================================================
function initAnalyticsControls() {
  document.querySelectorAll("#page-analytics .filter-tab").forEach(tab => {
    tab.addEventListener("click", () => {
      document.querySelectorAll("#page-analytics .filter-tab").forEach(t => t.classList.remove("active"));
      tab.classList.add("active");
      loadAnalytics(tab.getAttribute("data-period"));
    });
  });
}

async function loadAnalytics(period = "30D") {
  try {
    const res = await API.getAnalytics(period);
    if (res.success && res.data) {
      const stats = res.data.stats;
      document.getElementById("analytics-total-reach").textContent = stats.total_reach;
      document.getElementById("analytics-published-num").textContent = stats.published;
      document.getElementById("analytics-watch-time").textContent = stats.watch_time;
      document.getElementById("analytics-engagement").textContent = stats.engagement_rate;

      // Update Channel & Page Labels in Analytics
      const ytChanEl = document.getElementById("analytics-legend-yt");
      if (ytChanEl) ytChanEl.textContent = stats.youtube_channel || "33J5 Rajan Prasaila Yadav";
      const fbPageEl = document.getElementById("analytics-legend-fb");
      if (fbPageEl) fbPageEl.textContent = stats.facebook_page || "Movie Real";
      const subEl = document.getElementById("analytics-accounts-sub");
      if (subEl) subEl.textContent = `${stats.youtube_channel || "33J5 Rajan Prasaila Yadav"} • ${stats.facebook_page || "Movie Real"}`;

      // Render glowing area curve chart
      renderGlowingAreaChart("analytics-area-chart", res.data.chart);

      // Render Donut Chart with real stats
      renderDonutChart("analytics-donut-container", stats);

      // Top content
      const topList = document.getElementById("analytics-top-content-list");
      const items = res.data.top_content || [];
      if (items.length === 0) {
        topList.innerHTML = `<div style="grid-column: 1/-1; color: var(--text-dim); text-align: center; padding: 20px;">No published content to rank yet.</div>`;
      } else {
        topList.innerHTML = items.map(c => `
          <div style="background: var(--bg-surface); border: 1px solid var(--border-subtle); border-radius: var(--radius-md); padding: 12px;">
            <div style="font-weight: 700; color: #fff; font-size: 13px;" title="${escapeHtml(c.title)}">${escapeHtml(c.title.slice(0, 34))}</div>
            <div style="display: flex; justify-content: space-between; align-items: center; margin-top: 8px;">
              <span style="font-size: 13px; font-weight: 800; color: #a78bfa;">${c.views} views</span>
              <span class="status-badge status-published">Top Ranked</span>
            </div>
          </div>
        `).join("");
      }
    }
  } catch (e) {
    console.error("Analytics load error:", e);
  }
}

function renderGlowingAreaChart(containerId, chartData) {
  const container = document.getElementById(containerId);
  if (!container || !chartData) return;

  const labels = chartData.labels || [];
  const yt = chartData.series.youtube || [];

  const maxVal = Math.max(...yt, 100);
  const width = 540;
  const height = 180;
  const padX = 30;
  const padY = 20;

  const points = yt.map((val, idx) => {
    const x = padX + (idx / (yt.length - 1)) * (width - padX * 2);
    const y = height - padY - (val / maxVal) * (height - padY * 2);
    return { x, y };
  });

  const polylinePts = points.map(p => `${p.x.toFixed(1)},${p.y.toFixed(1)}`).join(" ");
  const areaPts = `${points[0].x},${height - padY} ${polylinePts} ${points[points.length - 1].x},${height - padY}`;

  container.innerHTML = `
    <svg viewBox="0 0 ${width} ${height}" style="width: 100%; height: 100%; overflow: visible;">
      <defs>
        <linearGradient id="purpleGlow" x1="0" y1="0" x2="0" y2="1">
          <stop offset="0%" stop-color="#8b5cf6" stop-opacity="0.45"/>
          <stop offset="100%" stop-color="#8b5cf6" stop-opacity="0.0"/>
        </linearGradient>
      </defs>

      <!-- Shaded Area Under Curve -->
      <polygon fill="url(#purpleGlow)" points="${areaPts}"/>

      <!-- Main Glowing Line -->
      <polyline fill="none" stroke="#a855f7" stroke-width="3" stroke-linecap="round" stroke-linejoin="round" points="${polylinePts}"/>

      <!-- Peak Point Marker -->
      ${points.length > 2 ? `
        <circle cx="${points[points.length - 2].x}" cy="${points[points.length - 2].y}" r="5" fill="#fff" stroke="#a855f7" stroke-width="3"/>
      ` : ""}

      <!-- Labels -->
      ${labels.map((lbl, idx) => {
        if (idx % 2 !== 0 && idx !== labels.length - 1) return "";
        const x = padX + (idx / (labels.length - 1)) * (width - padX * 2);
        return `<text x="${x}" y="${height - 2}" fill="#64748b" font-size="10" text-anchor="middle" font-family="inherit">${lbl}</text>`;
      }).join("")}
    </svg>
  `;
}

function renderDonutChart(containerId, stats) {
  const container = document.getElementById(containerId);
  if (!container) return;

  const size = 160;
  const strokeWidth = 18;
  const radius = (size - strokeWidth) / 2;
  const circumference = 2 * Math.PI * radius;

  const ytPct = (stats && typeof stats.youtube_percent === 'number') ? stats.youtube_percent : 70;
  const fbPct = (stats && typeof stats.facebook_percent === 'number') ? stats.facebook_percent : (100 - ytPct);

  const ytDash = (circumference * ytPct) / 100;
  const fbDash = (circumference * fbPct) / 100;

  const ytLeg = document.getElementById("donut-yt-legend");
  const fbLeg = document.getElementById("donut-fb-legend");
  if (ytLeg) ytLeg.textContent = `${ytPct}%`;
  if (fbLeg) fbLeg.textContent = `${fbPct}%`;

  const totalStr = (stats && stats.total_reach) ? stats.total_reach : "0";

  container.innerHTML = `
    <svg width="${size}" height="${size}" viewBox="0 0 ${size} ${size}">
      <!-- Background Ring -->
      <circle cx="${size/2}" cy="${size/2}" r="${radius}" fill="none" stroke="rgba(255,255,255,0.05)" stroke-width="${strokeWidth}"/>

      <!-- YouTube Arc (Red) -->
      <circle cx="${size/2}" cy="${size/2}" r="${radius}" fill="none" stroke="#ef4444" stroke-width="${strokeWidth}"
        stroke-dasharray="${ytDash} ${circumference}" stroke-dashoffset="0" stroke-linecap="round" transform="rotate(-90 ${size/2} ${size/2})"/>

      <!-- Facebook Arc (Blue) -->
      <circle cx="${size/2}" cy="${size/2}" r="${radius}" fill="none" stroke="#3b82f6" stroke-width="${strokeWidth}"
        stroke-dasharray="${fbDash} ${circumference}" stroke-dashoffset="-${ytDash}" stroke-linecap="round" transform="rotate(-90 ${size/2} ${size/2})"/>

      <!-- Center Text -->
      <text x="${size/2}" y="${size/2 - 2}" text-anchor="middle" fill="#fff" font-size="15" font-weight="800" font-family="inherit">${totalStr}</text>
      <text x="${size/2}" y="${size/2 + 14}" text-anchor="middle" fill="#64748b" font-size="9.5" font-family="inherit">Total Reach</text>
    </svg>
  `;
}

// ==========================================================
// 10. VIEW MODE TOGGLE (CARD / LIST) & MOBILE NAVIGATION
// ==========================================================
(function initViewTogglesAndMobileNav() {
  const viewContainers = {
    media: { card: "media-library-grid", list: "media-library-table-wrap" },
    posts: { card: "my-posts-card-grid", list: "my-posts-table-wrap" },
    queue: { card: "queue-card-grid", list: "queue-table-wrap" },
    downloads: { card: "downloads-card-grid", list: "downloads-table-wrap" }
  };

  document.querySelectorAll(".view-toggle-group").forEach(group => {
    const target = group.dataset.target;
    const map = viewContainers[target];
    if (!map) return;

    group.querySelectorAll(".view-toggle-btn").forEach(btn => {
      btn.addEventListener("click", () => {
        const mode = btn.dataset.view;
        group.querySelectorAll(".view-toggle-btn").forEach(b => b.classList.toggle("active", b === btn));
        const cardEl = document.getElementById(map.card);
        const listEl = document.getElementById(map.list);
        if (cardEl) cardEl.style.display = mode === "card" ? "grid" : "none";
        if (listEl) listEl.style.display = mode === "list" ? "block" : "none";
      });
    });
  });

  // Mobile Sidebar Drawer & Bottom Navigation
  const sidebar = document.querySelector(".app-sidebar");
  const backdrop = document.getElementById("mobile-sidebar-backdrop");
  const menuBtn = document.getElementById("btn-mobile-menu");
  const moreBtn = document.getElementById("btn-mobile-more");

  const openMobileMenu = () => {
    if (sidebar) sidebar.classList.add("mobile-open");
    if (backdrop) backdrop.classList.add("show");
  };
  const closeMobileMenu = () => {
    if (sidebar) sidebar.classList.remove("mobile-open");
    if (backdrop) backdrop.classList.remove("show");
  };

  if (menuBtn) menuBtn.addEventListener("click", () => {
    if (sidebar?.classList.contains("mobile-open")) closeMobileMenu();
    else openMobileMenu();
  });
  if (moreBtn) moreBtn.addEventListener("click", openMobileMenu);
  if (backdrop) backdrop.addEventListener("click", closeMobileMenu);

  document.querySelectorAll(".app-sidebar .nav-item").forEach(item => {
    item.addEventListener("click", closeMobileMenu);
  });

  document.querySelectorAll("#mobile-bottom-nav .mobile-nav-btn[data-page]").forEach(btn => {
    btn.addEventListener("click", () => {
      const pageId = btn.dataset.page;
      if (typeof window.navTo === "function") window.navTo(pageId);
      document.querySelectorAll("#mobile-bottom-nav .mobile-nav-btn").forEach(b => b.classList.toggle("active", b === btn));
      closeMobileMenu();
    });
  });
})();
