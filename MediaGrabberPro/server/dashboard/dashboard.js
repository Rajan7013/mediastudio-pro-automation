// ==========================================================
// MediaStudio Pro - Unified Social Publisher & Scheduler
// Frontend Dashboard Engine (v1.0.0)
// ==========================================================

const API_BASE = "http://127.0.0.1:8765";

// State
let editingPostId = null;
let currentTags = [];
let selectedVideo = {
  path: "",
  filename: "",
  url: "",
  isDownloaded: false
};
let selectedThumbnail = {
  path: "",
  url: ""
};
let allPosts = [];
let currentFilter = "all";

// ==========================================================
// TOAST NOTIFICATIONS
// ==========================================================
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

// ==========================================================
// INITIALIZATION
// ==========================================================
document.addEventListener("DOMContentLoaded", () => {
  initTabs();
  initComposer();
  initQueue();
  initDownloads();
  initChannels();
  initPresets();

  // Periodic polling for status & queue
  checkPlatformStatus();
  loadQueue();
  loadDownloadedVideos();

  setInterval(() => {
    loadQueue(false);
  }, 10000);
});

// ==========================================================
// TAB NAVIGATION
// ==========================================================
function initTabs() {
  const tabs = document.querySelectorAll(".nav-tab");
  tabs.forEach(tab => {
    tab.addEventListener("click", () => {
      const targetTab = tab.getAttribute("data-tab");
      switchTab(targetTab);
    });
  });
}

function switchTab(tabId) {
  document.querySelectorAll(".nav-tab").forEach(t => {
    t.classList.toggle("active", t.getAttribute("data-tab") === tabId);
  });
  document.querySelectorAll(".tab-view").forEach(v => {
    v.classList.toggle("active", v.id === tabId);
  });

  if (tabId === "tab-queue") {
    loadQueue();
  } else if (tabId === "tab-downloads") {
    loadDownloadedVideos();
  } else if (tabId === "tab-channels") {
    checkPlatformStatus();
  }
}

// ==========================================================
// PLATFORM & SERVER STATUS
// ==========================================================
async function checkPlatformStatus() {
  try {
    const res = await fetch(`${API_BASE}/api/platforms/status`);
    const data = await res.json();
    if (data.success && data.status) {
      const { youtube, facebook } = data.status;

      // Update Nav YouTube
      const navYt = document.getElementById("nav-yt-status");
      const navYtName = document.getElementById("nav-yt-name");
      if (youtube && (youtube.connected || youtube.authorized)) {
        navYt.className = "platform-chip yt active";
        navYtName.textContent = `YouTube: ${youtube.channel_title || youtube.title || "Connected"}`;
      } else {
        navYt.className = "platform-chip yt";
        navYtName.textContent = "YouTube: Not Connected";
      }

      // Update Nav Facebook
      const navFb = document.getElementById("nav-fb-status");
      const navFbName = document.getElementById("nav-fb-name");
      if (facebook && (facebook.connected || facebook.token_valid)) {
        navFb.className = "platform-chip fb active";
        navFbName.textContent = `Facebook: ${facebook.page_name || "Page Connected"}`;
      } else {
        navFb.className = "platform-chip fb";
        navFbName.textContent = facebook && facebook.error ? `Facebook: Token Expired` : "Facebook: Not Configured";
      }

      // Update Tab 4 Details
      updateChannelsTab(youtube, facebook);
    }
  } catch (e) {
    const pill = document.getElementById("server-status-pill");
    if (pill) pill.textContent = "Engine Offline";
  }
}

function updateChannelsTab(yt, fb) {
  // YouTube Card
  const ytTitle = document.getElementById("ch-yt-title");
  const ytId = document.getElementById("ch-yt-id");
  const ytBadge = document.getElementById("ch-yt-badge");
  const ytSubs = document.getElementById("ch-yt-subs");
  const ytAvatar = document.getElementById("ch-yt-avatar");

  if (yt && (yt.connected || yt.authorized)) {
    ytTitle.textContent = yt.channel_title || yt.title || "YouTube Channel";
    ytId.textContent = `Channel ID: ${yt.channel_id || "Authorized"}`;
    ytBadge.textContent = "Connected";
    ytBadge.className = "status-chip connected";
    ytSubs.textContent = yt.subscribers !== undefined ? Number(yt.subscribers).toLocaleString() : "Active";
    if (yt.avatar && ytAvatar) {
      ytAvatar.innerHTML = `<img src="${yt.avatar}" style="width: 100%; height: 100%; border-radius: 50%; object-fit: cover;" alt="Avatar">`;
    }
  } else {
    ytTitle.textContent = "YouTube Channel";
    ytId.textContent = yt && yt.error ? yt.error : "Missing authorization in youtube_token.json";
    ytBadge.textContent = "Disconnected";
    ytBadge.className = "status-chip disconnected";
    ytSubs.textContent = "--";
  }

  // Facebook Card
  const fbTitle = document.getElementById("ch-fb-title");
  const fbId = document.getElementById("ch-fb-id");
  const fbBadge = document.getElementById("ch-fb-badge");
  const fbTokenStatus = document.getElementById("ch-fb-token-status");
  const fbAvatar = document.getElementById("ch-fb-avatar");

  if (fb && (fb.connected || fb.token_valid)) {
    fbTitle.textContent = fb.page_name || "Facebook Page";
    fbId.textContent = `Page ID: ${fb.page_id || "Connected"}`;
    fbBadge.textContent = "Connected";
    fbBadge.className = "status-chip connected";
    fbTokenStatus.textContent = "Valid";
    if (fb.picture && fbAvatar) {
      fbAvatar.innerHTML = `<img src="${fb.picture}" style="width: 100%; height: 100%; border-radius: 50%; object-fit: cover;" alt="Avatar">`;
    }
  } else {
    fbTitle.textContent = fb && fb.page_name ? fb.page_name : "Facebook Page";
    fbId.textContent = fb && fb.page_id ? `Page ID: ${fb.page_id}` : "Not configured in .env";
    fbBadge.textContent = fb && fb.error ? "Token Expired" : "Disconnected";
    fbBadge.className = "status-chip disconnected";
    fbTokenStatus.textContent = fb && fb.error ? "Expired" : "None";
  }
}

// ==========================================================
// COMPOSER MODULE
// ==========================================================
function initComposer() {
  const dropzone = document.getElementById("video-dropzone");
  const inputVideoFile = document.getElementById("input-video-file");
  const videoPlayer = document.getElementById("composer-video-player");
  const emptyState = document.getElementById("dropzone-empty-state");
  const pathRow = document.getElementById("media-path-row");
  const btnClearMedia = document.getElementById("btn-clear-selected-video");

  const btnSnapFrame = document.getElementById("btn-snap-frame");
  const inputThumbFile = document.getElementById("input-thumb-file");
  const btnImportDl = document.getElementById("btn-import-from-dl");

  const postTitle = document.getElementById("post-title");
  const titleCharCounter = document.getElementById("title-char-counter");
  const postDesc = document.getElementById("post-description");

  const modeInstant = document.getElementById("mode-instant");
  const modeScheduled = document.getElementById("mode-scheduled");
  const dtPickerRow = document.getElementById("datetime-picker-row");
  const quickPresetsRow = document.getElementById("quick-presets-row");

  const btnSubmit = document.getElementById("btn-submit-post");
  const btnDraft = document.getElementById("btn-save-draft");
  const btnReset = document.getElementById("btn-reset-composer");

  // Title character counter
  postTitle.addEventListener("input", () => {
    const len = postTitle.value.length;
    titleCharCounter.textContent = `${len} / 100`;
    if (len > 100) {
      titleCharCounter.style.color = "#ef4444";
    } else {
      titleCharCounter.style.color = "";
    }
  });

  // Drag and drop video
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
    if (e.dataTransfer && e.dataTransfer.files && e.dataTransfer.files.length > 0) {
      handleVideoUpload(e.dataTransfer.files[0]);
    }
  });

  // Browse Computer Video
  inputVideoFile.addEventListener("change", (e) => {
    if (e.target.files && e.target.files[0]) {
      handleVideoUpload(e.target.files[0]);
    }
  });

  // Clear Selected Video
  btnClearMedia.addEventListener("click", () => {
    resetVideoStage();
  });

  // Snap Frame Thumbnail Button
  btnSnapFrame.addEventListener("click", () => {
    if (!selectedVideo.path) {
      showToast("Select or upload a video first to extract frames!", "error");
      return;
    }
    const currentTime = videoPlayer.currentTime || 1.0;
    extractFrameAt(selectedVideo.path, currentTime);
  });

  // Custom Thumbnail Image Upload
  inputThumbFile.addEventListener("change", (e) => {
    if (e.target.files && e.target.files[0]) {
      handleThumbnailUpload(e.target.files[0]);
    }
  });

  // Quick Hashtag Pills
  document.querySelectorAll(".tag-pill").forEach(pill => {
    pill.addEventListener("click", () => {
      const tag = pill.getAttribute("data-tag");
      if (tag) {
        if (!postDesc.value.includes(tag)) {
          postDesc.value = (postDesc.value.trim() + " " + tag).trim();
          showToast(`Added ${tag} to caption`);
        }
      }
    });
  });

  // Tag Chips Input
  initTagChips();

  // Mode radio toggle
  const updateModeVisibility = () => {
    if (modeInstant.checked) {
      dtPickerRow.style.display = "none";
      quickPresetsRow.style.display = "none";
      btnSubmit.textContent = "⚡ Publish Now to Platforms";
    } else {
      dtPickerRow.style.display = "flex";
      quickPresetsRow.style.display = "flex";
      btnSubmit.textContent = editingPostId ? "💾 Save Scheduled Post" : "🚀 Schedule & Queue Post";
    }
  };
  modeInstant.addEventListener("change", updateModeVisibility);
  modeScheduled.addEventListener("change", updateModeVisibility);

  // Jump to Downloads tab
  btnImportDl.addEventListener("click", () => {
    switchTab("tab-downloads");
  });

  // Reset / Clear Composer
  btnReset.addEventListener("click", () => {
    resetComposer();
  });

  // Save as Draft
  btnDraft.addEventListener("click", () => {
    submitPostForm("draft");
  });

  // Submit / Schedule
  btnSubmit.addEventListener("click", () => {
    const isInstant = modeInstant.checked;
    submitPostForm(isInstant ? "scheduled" : "scheduled", isInstant);
  });
}

function handleVideoUpload(file) {
  showToast(`Uploading video: ${file.name}...`);
  const formData = new FormData();
  formData.append("file", file);

  fetch(`${API_BASE}/api/media/upload`, {
    method: "POST",
    body: formData
  })
  .then(r => r.json())
  .then(data => {
    if (data.success) {
      const vUrl = data.url ? (data.url.startsWith("http") ? data.url : `${API_BASE}${data.url}`) : `${API_BASE}/api/media/file/${encodeURIComponent(data.filename)}`;
      setComposerVideo(data.path, data.filename, vUrl);
      showToast("✅ Video uploaded successfully!", "success");
      // Auto-extract initial frame at 1s for instant thumbnail
      setTimeout(() => extractFrameAt(data.path, 1.0), 500);
    } else {
      showToast(`Upload failed: ${data.error}`, "error");
    }
  })
  .catch(err => {
    showToast(`Error uploading video: ${err.message}`, "error");
  });
}

function handleThumbnailUpload(file) {
  showToast(`Uploading thumbnail: ${file.name}...`);
  const formData = new FormData();
  formData.append("file", file);

  fetch(`${API_BASE}/api/media/upload`, {
    method: "POST",
    body: formData
  })
  .then(r => r.json())
  .then(data => {
    if (data.success) {
      const tUrl = data.url ? (data.url.startsWith("http") ? data.url : `${API_BASE}${data.url}`) : `${API_BASE}/api/media/file/${encodeURIComponent(data.filename)}`;
      setComposerThumbnail(data.path, tUrl);
      showToast("✅ Custom thumbnail applied!", "success");
    } else {
      showToast(`Thumbnail upload failed: ${data.error}`, "error");
    }
  })
  .catch(err => {
    showToast(`Error uploading thumbnail: ${err.message}`, "error");
  });
}

function extractFrameAt(videoPath, timeSec) {
  showToast(`Extracting frame at ${timeSec.toFixed(1)}s...`);
  fetch(`${API_BASE}/api/media/extract-frame`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ video_path: videoPath, timestamp_sec: timeSec })
  })
  .then(r => r.json())
  .then(data => {
    if (data.success) {
      const thumbPath = data.path || data.thumbnail_path;
      const thumbUrl = data.url ? (data.url.startsWith("http") ? data.url : `${API_BASE}${data.url}`) : "";
      setComposerThumbnail(thumbPath, thumbUrl);
      showToast("📸 Snapped frame as thumbnail!", "success");
    } else {
      showToast(`Frame snap failed: ${data.error}`, "error");
    }
  })
  .catch(err => {
    showToast(`Error snapping frame: ${err.message}`, "error");
  });
}

function setComposerVideo(path, filename, streamUrl) {
  selectedVideo = { path, filename, url: streamUrl };
  const player = document.getElementById("composer-video-player");
  const empty = document.getElementById("dropzone-empty-state");
  const pathRow = document.getElementById("media-path-row");
  const nameLabel = document.getElementById("selected-video-filename");

  player.src = streamUrl;
  player.style.display = "block";
  empty.style.display = "none";
  pathRow.style.display = "flex";
  nameLabel.textContent = filename || path.split(/[\/\\]/).pop();

  // If title is empty, suggest one from filename
  const titleInput = document.getElementById("post-title");
  if (!titleInput.value) {
    let clean = (filename || path.split(/[\/\\]/).pop())
      .replace(/\.[^/.]+$/, "")
      .replace(/[_\-\.]+/g, " ")
      .trim();
    titleInput.value = clean;
    document.getElementById("title-char-counter").textContent = `${clean.length} / 100`;
  }
}

function resetVideoStage() {
  selectedVideo = { path: "", filename: "", url: "" };
  const player = document.getElementById("composer-video-player");
  const empty = document.getElementById("dropzone-empty-state");
  const pathRow = document.getElementById("media-path-row");

  player.pause();
  player.removeAttribute("src");
  player.load();
  player.style.display = "none";
  empty.style.display = "flex";
  pathRow.style.display = "none";
  document.getElementById("input-video-file").value = "";
}

function setComposerThumbnail(path, url) {
  selectedThumbnail = { path, url };
  const img = document.getElementById("thumb-preview-img");
  const empty = document.getElementById("thumb-empty-state");

  img.src = url;
  img.style.display = "block";
  empty.style.display = "none";
}

function resetThumbnailStage() {
  selectedThumbnail = { path: "", url: "" };
  const img = document.getElementById("thumb-preview-img");
  const empty = document.getElementById("thumb-empty-state");

  img.removeAttribute("src");
  img.style.display = "none";
  empty.style.display = "flex";
  document.getElementById("input-thumb-file").value = "";
}

// ==========================================================
// TAG CHIPS
// ==========================================================
function initTagChips() {
  const container = document.getElementById("tags-chip-container");
  const input = document.getElementById("input-tag-chip");

  input.addEventListener("keydown", (e) => {
    if (e.key === "Enter" || e.key === ",") {
      e.preventDefault();
      const val = input.value.trim().replace(/^,+|,+$/g, "");
      if (val && !currentTags.includes(val)) {
        currentTags.push(val);
        renderTags();
        input.value = "";
      }
    } else if (e.key === "Backspace" && !input.value && currentTags.length > 0) {
      currentTags.pop();
      renderTags();
    }
  });

  container.addEventListener("click", (e) => {
    if (e.target.classList.contains("tag-chip-remove")) {
      const idx = parseInt(e.target.dataset.index, 10);
      currentTags.splice(idx, 1);
      renderTags();
    }
  });
}

function renderTags() {
  const container = document.getElementById("tags-chip-container");
  const input = document.getElementById("input-tag-chip");

  // Remove existing chips
  container.querySelectorAll(".tag-chip").forEach(el => el.remove());

  // Insert before input
  currentTags.forEach((tag, idx) => {
    const chip = document.createElement("span");
    chip.className = "tag-chip";
    chip.innerHTML = `${tag} <span class="tag-chip-remove" data-index="${idx}">&times;</span>`;
    container.insertBefore(chip, input);
  });
}

// ==========================================================
// PRESETS & SCHEDULER HELPERS
// ==========================================================
function initPresets() {
  const dateInput = document.getElementById("sched-date");
  const timeInput = document.getElementById("sched-time");

  // Set default to today + 2 hours
  const now = new Date(Date.now() + 2 * 60 * 60 * 1000);
  dateInput.value = now.toISOString().split("T")[0];
  timeInput.value = `${String(now.getHours()).padStart(2, '0')}:${String(now.getMinutes()).padStart(2, '0')}`;

  document.querySelectorAll(".btn-preset").forEach(btn => {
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

      dateInput.value = target.toISOString().split("T")[0];
      timeInput.value = `${String(target.getHours()).padStart(2, '0')}:${String(target.getMinutes()).padStart(2, '0')}`;
      showToast(`Set schedule to ${target.toLocaleString([], { month: 'short', day: 'numeric', hour: '2-digit', minute: '2-digit' })}`);
    });
  });
}

// ==========================================================
// SUBMIT POST FORM
// ==========================================================
async function submitPostForm(status = "scheduled", publishImmediately = false) {
  const title = document.getElementById("post-title").value.trim();
  const description = document.getElementById("post-description").value.trim();
  const chkYt = document.getElementById("chk-platform-yt").checked;
  const chkFb = document.getElementById("chk-platform-fb").checked;

  if (!title) {
    showToast("Please enter a title for your post!", "error");
    document.getElementById("post-title").focus();
    return;
  }

  const platforms = [];
  if (chkYt) platforms.push("youtube");
  if (chkFb) platforms.push("facebook");

  if (platforms.length === 0) {
    showToast("Please select at least one platform (YouTube or Facebook)!", "error");
    return;
  }

  let scheduledAt = null;
  if (status === "scheduled" && !publishImmediately) {
    const dVal = document.getElementById("sched-date").value;
    const tVal = document.getElementById("sched-time").value || "12:00";
    if (!dVal) {
      showToast("Please select a scheduled date and time!", "error");
      return;
    }
    const schedDate = new Date(`${dVal}T${tVal}:00`);
    scheduledAt = schedDate.toISOString();
  }

  const payload = {
    title,
    description,
    tags: currentTags,
    platforms,
    scheduled_at: scheduledAt,
    video_path: selectedVideo.path || null,
    thumbnail_path: selectedThumbnail.path || null,
    status: status
  };

  const isEdit = !!editingPostId;
  const endpoint = isEdit ? `${API_BASE}/api/posts/${editingPostId}` : `${API_BASE}/api/posts`;
  const method = isEdit ? "PUT" : "POST";

  showToast(isEdit ? "Updating post..." : "Saving post to queue...");

  try {
    const res = await fetch(endpoint, {
      method: method,
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(payload)
    });
    const data = await res.json();

    if (data.success) {
      const savedPostId = data.post ? data.post.id : editingPostId;

      if (publishImmediately && savedPostId) {
        showToast("🚀 Triggering immediate publish...");
        fetch(`${API_BASE}/api/posts/${savedPostId}/publish-now`, { method: "POST" })
          .then(r => r.json())
          .then(pubRes => {
            if (pubRes.success) {
              showToast("✅ Published successfully!", "success");
            } else {
              showToast(`Publish error: ${pubRes.error}`, "error");
            }
            loadQueue();
          });
      } else {
        showToast(isEdit ? "✅ Post updated!" : "✅ Post scheduled successfully!", "success");
      }

      resetComposer();
      switchTab("tab-queue");
      loadQueue();
    } else {
      showToast(`Error: ${data.error}`, "error");
    }
  } catch (err) {
    showToast(`Network error: ${err.message}`, "error");
  }
}

function resetComposer() {
  editingPostId = null;
  document.getElementById("composer-mode-title").textContent = "🚀 Create New Post";
  document.getElementById("editing-indicator").style.display = "none";
  document.getElementById("btn-submit-post").textContent = "🚀 Schedule & Queue Post";

  document.getElementById("post-title").value = "";
  document.getElementById("title-char-counter").textContent = "0 / 100";
  document.getElementById("post-description").value = "";

  document.getElementById("chk-platform-yt").checked = true;
  document.getElementById("chk-platform-fb").checked = true;

  document.getElementById("mode-scheduled").checked = true;
  document.getElementById("datetime-picker-row").style.display = "flex";
  document.getElementById("quick-presets-row").style.display = "flex";

  currentTags = [];
  renderTags();

  resetVideoStage();
  resetThumbnailStage();
  initPresets();
}

function loadPostIntoComposer(post) {
  editingPostId = post.id;
  document.getElementById("composer-mode-title").textContent = "✏️ Edit Post";
  document.getElementById("editing-indicator").style.display = "inline-block";
  document.getElementById("btn-submit-post").textContent = "💾 Save Changes";

  document.getElementById("post-title").value = post.title || "";
  document.getElementById("title-char-counter").textContent = `${(post.title || "").length} / 100`;
  document.getElementById("post-description").value = post.description || "";

  document.getElementById("chk-platform-yt").checked = (post.platforms || []).includes("youtube");
  document.getElementById("chk-platform-fb").checked = (post.platforms || []).includes("facebook");

  currentTags = Array.isArray(post.tags) ? [...post.tags] : [];
  renderTags();

  if (post.video_path) {
    const fname = post.video_path.split(/[\/\\]/).pop();
    setComposerVideo(post.video_path, fname, `${API_BASE}/api/media/file/${encodeURIComponent(fname)}`);
  } else {
    resetVideoStage();
  }

  if (post.thumbnail_path) {
    const tname = post.thumbnail_path.split(/[\/\\]/).pop();
    setComposerThumbnail(post.thumbnail_path, `${API_BASE}/api/media/file/${encodeURIComponent(tname)}`);
  } else {
    resetThumbnailStage();
  }

  const schedVal = post.scheduled_at || post.scheduled_time;
  if (schedVal) {
    const sched = new Date(schedVal);
    if (!isNaN(sched.getTime())) {
      document.getElementById("sched-date").value = sched.toISOString().split("T")[0];
      document.getElementById("sched-time").value = `${String(sched.getHours()).padStart(2, '0')}:${String(sched.getMinutes()).padStart(2, '0')}`;
    }
  }

  switchTab("tab-composer");
  showToast(`Loaded "${post.title.slice(0, 30)}..." into Composer`);
}

// ==========================================================
// TAB 2: SCHEDULE & QUEUE
// ==========================================================
function initQueue() {
  const filterPills = document.querySelectorAll("#queue-filter-pills .filter-pill");
  filterPills.forEach(pill => {
    pill.addEventListener("click", () => {
      filterPills.forEach(p => p.classList.remove("active"));
      pill.classList.add("active");
      currentFilter = pill.getAttribute("data-filter");
      renderQueue();
    });
  });

  const btnRefresh = document.getElementById("btn-refresh-queue");
  btnRefresh.addEventListener("click", () => {
    loadQueue();
    showToast("Queue refreshed");
  });
}

async function loadQueue(showLoading = true) {
  const grid = document.getElementById("posts-grid");
  if (showLoading && grid.children.length === 0) {
    grid.innerHTML = `<div class="empty-state-box">Loading queue...</div>`;
  }

  try {
    const res = await fetch(`${API_BASE}/api/posts`);
    const data = await res.json();
    if (data.success && Array.isArray(data.posts)) {
      allPosts = data.posts;
      document.getElementById("queue-count-badge").textContent = allPosts.length;
      renderQueue();
    }
  } catch (e) {
    console.error("Queue load failed", e);
  }
}

function renderQueue() {
  const grid = document.getElementById("posts-grid");
  let filtered = allPosts;

  if (currentFilter !== "all") {
    filtered = allPosts.filter(p => p.status === currentFilter);
  }

  if (filtered.length === 0) {
    grid.innerHTML = `
      <div class="empty-state-box">
        <div style="font-size: 32px; margin-bottom: 8px;">📭</div>
        <div style="font-weight: 600; color: #f8fafc;">No posts found</div>
        <div style="font-size: 13px; color: #64748b; margin-top: 4px;">
          ${currentFilter === 'all' ? 'Create and schedule your first video post from the Composer!' : `No posts with status "${currentFilter}".`}
        </div>
      </div>
    `;
    return;
  }

  grid.innerHTML = filtered.map(post => {
    const thumbUrl = post.thumbnail_path
      ? `${API_BASE}/api/media/file/${encodeURIComponent(post.thumbnail_path.split(/[\/\\]/).pop())}`
      : "";

    const isYT = (post.platforms || []).includes("youtube");
    const isFB = (post.platforms || []).includes("facebook");

    // Format Scheduled Time
    let schedStr = "--";
    const schedVal = post.scheduled_at || post.scheduled_time;
    if (schedVal) {
      const dt = new Date(schedVal);
      if (!isNaN(dt.getTime())) {
        schedStr = dt.toLocaleString([], { month: 'short', day: 'numeric', hour: '2-digit', minute: '2-digit' });
      }
    } else if (post.scheduled_epoch) {
      const dt = new Date(post.scheduled_epoch * 1000);
      schedStr = dt.toLocaleString([], { month: 'short', day: 'numeric', hour: '2-digit', minute: '2-digit' });
    }

    // Status badge class
    const statusClass = `status-${post.status || 'draft'}`;

    // Publish links if available
    let ytLink = "";
    let fbLink = "";
    const resObj = post.results || post.publish_results || {};
    if (resObj.youtube && (resObj.youtube.id || resObj.youtube.video_id)) {
      const yid = resObj.youtube.id || resObj.youtube.video_id;
      ytLink = `<a href="https://youtu.be/${yid}" target="_blank" class="post-result-link yt-link" title="View YouTube Video">🔴 Watch on YouTube</a>`;
    }
    if (resObj.facebook && (resObj.facebook.id || resObj.facebook.video_id)) {
      const fid = resObj.facebook.id || resObj.facebook.video_id;
      fbLink = `<a href="https://facebook.com/${fid}" target="_blank" class="post-result-link fb-link" title="View Facebook Reel">🔵 Watch on Facebook</a>`;
    }

    const errorMsg = post.last_error || (resObj.youtube && resObj.youtube.error) || (resObj.facebook && resObj.facebook.error);
    const hasError = (post.status === "failed") && errorMsg;

    return `
      <div class="post-card" data-id="${post.id}">
        <div class="post-card-thumb">
          ${thumbUrl ? `<img src="${thumbUrl}" alt="Post thumbnail" loading="lazy">` : `<div class="thumb-placeholder">🎬</div>`}
          <span class="post-status-badge ${statusClass}">${post.status.toUpperCase()}</span>
        </div>
        
        <div class="post-card-content">
          <div class="post-card-header">
            <h4 class="post-card-title" title="${escapeHtml(post.title)}">${escapeHtml(post.title)}</h4>
            <div class="post-platforms">
              ${isYT ? `<span class="platform-mini yt" title="YouTube">🔴 YT</span>` : ""}
              ${isFB ? `<span class="platform-mini fb" title="Facebook">🔵 FB</span>` : ""}
            </div>
          </div>

          <p class="post-card-desc">${escapeHtml(post.description || "No description")}</p>

          ${(post.tags && post.tags.length > 0) ? `
            <div class="post-card-tags">
              ${post.tags.slice(0, 4).map(t => `<span class="mini-tag">#${escapeHtml(t)}</span>`).join("")}
              ${post.tags.length > 4 ? `<span class="mini-tag">+${post.tags.length - 4}</span>` : ""}
            </div>
          ` : ""}

          <div class="post-card-meta">
            <div class="post-meta-item">
              <span class="meta-label">Schedule:</span>
              <span class="meta-val">${schedStr}</span>
            </div>
            ${post.published_at ? `
              <div class="post-meta-item">
                <span class="meta-label">Published:</span>
                <span class="meta-val">${new Date(post.published_at).toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' })}</span>
              </div>
            ` : ""}
          </div>

          ${(ytLink || fbLink) ? `
            <div class="post-card-links">
              ${ytLink} ${fbLink}
            </div>
          ` : ""}

          ${hasError ? `
            <div class="post-card-error">
              ⚠️ ${escapeHtml(errorMsg)}
            </div>
          ` : ""}

          <div class="post-card-actions">
            ${post.status !== 'published' ? `
              <button class="btn-action btn-pub-now" onclick="triggerPostPublish('${post.id}')" title="Publish now">⚡ Publish</button>
              <button class="btn-action btn-edit" onclick="triggerPostEdit('${post.id}')" title="Edit post">✏️ Edit</button>
            ` : ""}
            <button class="btn-action btn-del" onclick="triggerPostDelete('${post.id}')" title="Delete post">🗑️</button>
          </div>
        </div>
      </div>
    `;
  }).join("");
}

// Global action handlers on posts
window.triggerPostPublish = async function(postId) {
  showToast("⚡ Triggering immediate publish...");
  try {
    const res = await fetch(`${API_BASE}/api/posts/${postId}/publish-now`, { method: "POST" });
    const data = await res.json();
    if (data.success) {
      showToast("✅ Post published successfully!", "success");
      loadQueue();
    } else {
      showToast(`Publish error: ${data.error}`, "error");
      loadQueue();
    }
  } catch (e) {
    showToast(`Error: ${e.message}`, "error");
  }
};

window.triggerPostEdit = function(postId) {
  const post = allPosts.find(p => p.id === postId);
  if (post) {
    loadPostIntoComposer(post);
  }
};

window.triggerPostDelete = async function(postId) {
  if (!confirm("Are you sure you want to delete this post?")) return;
  try {
    const res = await fetch(`${API_BASE}/api/posts/${postId}`, { method: "DELETE" });
    const data = await res.json();
    if (data.success) {
      showToast("Post deleted");
      allPosts = allPosts.filter(p => p.id !== postId);
      document.getElementById("queue-count-badge").textContent = allPosts.length;
      renderQueue();
    }
  } catch (e) {
    showToast(`Delete failed: ${e.message}`, "error");
  }
};

// ==========================================================
// TAB 3: DOWNLOADED CLIPS (1-CLICK IMPORT)
// ==========================================================
function initDownloads() {
  const btnRefresh = document.getElementById("btn-refresh-downloads");
  btnRefresh.addEventListener("click", () => {
    loadDownloadedVideos();
    showToast("Scanned download directory");
  });
}

async function loadDownloadedVideos() {
  const grid = document.getElementById("downloaded-videos-grid");
  const pathLabel = document.getElementById("dl-dir-path-label");

  try {
    const res = await fetch(`${API_BASE}/api/media/downloaded`);
    const data = await res.json();

    if (data.success) {
      pathLabel.textContent = `Folder: ${data.download_dir || data.directory}`;
      const videos = data.videos || [];
      document.getElementById("downloads-count-badge").textContent = videos.length;

      if (videos.length === 0) {
        grid.innerHTML = `
          <div class="empty-state-box">
            <div style="font-size: 32px; margin-bottom: 8px;">📂</div>
            <div style="font-weight: 600; color: #f8fafc;">No videos found in download directory</div>
            <div style="font-size: 13px; color: #64748b; margin-top: 4px;">Download videos using the MediaGrabber Pro extension to import them with 1-click!</div>
          </div>
        `;
        return;
      }

      grid.innerHTML = videos.map((v, idx) => {
        const streamUrl = v.relative_url ? `${API_BASE}${v.relative_url}` : `${API_BASE}/api/media/file/${encodeURIComponent(v.name)}`;
        const cleanTitle = v.name.replace(/\.[^/.]+$/, "").replace(/[_\-\.]+/g, " ");
        const dateStr = typeof v.modified === "number"
          ? new Date(v.modified * 1000).toLocaleString([], { month: 'short', day: 'numeric', hour: '2-digit', minute: '2-digit' })
          : v.modified;

        return `
          <div class="download-card">
            <div class="download-card-preview">
              <video src="${streamUrl}" preload="metadata" muted></video>
              <span class="video-size-badge">${v.size_mb} MB</span>
            </div>
            <div class="download-card-info">
              <div class="download-video-name" title="${escapeHtml(v.name)}">${escapeHtml(v.name)}</div>
              <div class="download-video-date">${dateStr}</div>
              <button class="btn-import-dl" onclick="importDownloadedVideo(${idx})">⚡ Create Post from this Video</button>
            </div>
          </div>
        `;
      }).join("");

      window._cachedDownloads = videos;
    }
  } catch (e) {
    console.error("Failed to load downloads", e);
  }
}

window.importDownloadedVideo = function(index) {
  const videos = window._cachedDownloads || [];
  const v = videos[index];
  if (!v) return;

  const streamUrl = v.relative_url ? `${API_BASE}${v.relative_url}` : `${API_BASE}/api/media/file/${encodeURIComponent(v.name)}`;
  setComposerVideo(v.path, v.name, streamUrl);

  // Auto-fill Title
  const cleanTitle = v.name.replace(/\.[^/.]+$/, "").replace(/[_\-\.]+/g, " ");
  document.getElementById("post-title").value = cleanTitle;
  document.getElementById("title-char-counter").textContent = `${cleanTitle.length} / 100`;

  // Auto-snap first frame at 1s for thumbnail
  setTimeout(() => extractFrameAt(v.path, 1.0), 400);

  // Switch to Composer
  switchTab("tab-composer");
  showToast(`✅ Imported "${cleanTitle.slice(0, 30)}..." into Composer!`, "success");
};

// ==========================================================
// TAB 4: CHANNELS & SETTINGS
// ==========================================================
function initChannels() {
  // Can add refresh or reconnect buttons
}

// ==========================================================
// HELPERS
// ==========================================================
function escapeHtml(str) {
  if (!str) return "";
  return String(str)
    .replace(/&/g, "&amp;")
    .replace(/</g, "&lt;")
    .replace(/>/g, "&gt;")
    .replace(/"/g, "&quot;")
    .replace(/'/g, "&#039;");
}
