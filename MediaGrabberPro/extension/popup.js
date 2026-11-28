// MediaGrabber Pro - Popup Logic
const SERVER_URL = "http://127.0.0.1:8765";

// DOM Elements
const statusDot = document.querySelector(".status-dot");
const statusText = document.getElementById("server-status-text");
const offlineBanner = document.getElementById("offline-banner");
const inputUrl = document.getElementById("input-url");
const selectQuality = document.getElementById("select-quality");
const btnPaste = document.getElementById("btn-paste");
const btnDownload = document.getElementById("btn-start-download");
const btnToggleSettings = document.getElementById("btn-open-settings");
const btnOpenStudio = document.getElementById("btn-open-studio");
const settingsPane = document.getElementById("settings-pane");
const cfgDownloadDir = document.getElementById("cfg-download-dir");
const cfgCookies = document.getElementById("cfg-cookies");
const btnSaveSettings = document.getElementById("btn-save-settings");
const queueList = document.getElementById("queue-list");
const btnClearCompleted = document.getElementById("btn-clear-completed");
const btnCopyLogs = document.getElementById("btn-copy-logs");
const displayDownloadDir = document.getElementById("display-download-dir");
const btnBrowseFolder = document.getElementById("btn-browse-folder");
const btnSaveFolder = document.getElementById("btn-save-folder");

let isServerOnline = false;
let lastTasksData = [];

// --- Server Health Poller ---
async function checkServerHealth() {
  try {
    const res = await fetch(`${SERVER_URL}/api/status`, { method: "GET" });
    const data = await res.json();
    if (data.status === "online") {
      isServerOnline = true;
      statusDot.className = "status-dot online";
      statusText.textContent = `Online (Port 8765)`;
      offlineBanner.style.display = "none";
      if (data.download_dir) {
        if (displayDownloadDir && !displayDownloadDir.dataset.touched) {
          displayDownloadDir.value = data.download_dir;
        }
        if (!cfgDownloadDir.dataset.touched) cfgDownloadDir.value = data.download_dir;
      }
      // Request background service worker to sync cookies
      try { chrome.runtime.sendMessage({ action: "sync_cookies" }); } catch(e) {}
      return true;
    }
  } catch (err) {
    isServerOnline = false;
    statusDot.className = "status-dot offline";
    statusText.textContent = "Server Offline";
    offlineBanner.style.display = "block";
    return false;
  }
}

// --- Fetch and Render Queue & Downloaded Tabs ---
const bulkQueueBar = document.getElementById("mgp-bulk-queue-actions");
const queueCountBadge = document.getElementById("queue-count-badge");
const downloadedCountBadge = document.getElementById("downloaded-count-badge");
const tabBtnQueue = document.getElementById("tab-btn-queue");
const tabBtnDownloaded = document.getElementById("tab-btn-downloaded");
const panelQueue = document.getElementById("panel-queue");
const panelDownloaded = document.getElementById("panel-downloaded");
const downloadedList = document.getElementById("downloaded-list");
const btnPauseAll = document.getElementById("btn-pause-all");
const btnResumeAll = document.getElementById("btn-resume-all");
const btnCancelAll = document.getElementById("btn-cancel-all");
const btnDeleteAll = document.getElementById("btn-delete-all");

let activeBottomTab = "queue";

if (tabBtnQueue && tabBtnDownloaded) {
  tabBtnQueue.addEventListener("click", () => {
    activeBottomTab = "queue";
    tabBtnQueue.classList.add("active");
    tabBtnDownloaded.classList.remove("active");
    panelQueue.style.display = "block";
    panelDownloaded.style.display = "none";
    updateQueue();
  });
  tabBtnDownloaded.addEventListener("click", () => {
    activeBottomTab = "downloaded";
    tabBtnDownloaded.classList.add("active");
    tabBtnQueue.classList.remove("active");
    panelQueue.style.display = "none";
    panelDownloaded.style.display = "block";
    updateDownloadedList();
  });
}

async function updateDownloadedList() {
  if (!isServerOnline || !downloadedList) return;
  try {
    const res = await fetch(`${SERVER_URL}/api/media/downloaded`);
    const data = await res.json();
    const videos = data.videos || [];
    if (downloadedCountBadge) {
      downloadedCountBadge.textContent = videos.length > 0 ? `(${videos.length})` : "";
    }
    if (activeBottomTab !== "downloaded") return;

    if (videos.length === 0) {
      downloadedList.innerHTML = `<div class="mgp-empty-state">No downloaded videos found yet.</div>`;
      return;
    }

    downloadedList.innerHTML = videos.slice(0, 80).map((v, i) => {
      const title = v.title || v.name;
      const tagCount = Array.isArray(v.tags) ? v.tags.length : 0;
      return `
        <div class="mgp-task-item">
          <div class="mgp-task-top">
            <span class="mgp-done-tick" title="Downloaded 100%">✔</span>
            <span class="mgp-task-title" title="${title}">${title}</span>
            <div class="mgp-task-actions">
              <span class="mgp-task-badge completed">${v.size_mb} MB</span>
              <button class="mgp-task-icon-btn danger dl-delete-file-btn" data-path="${encodeURIComponent(v.path)}" title="Delete video file">🗑</button>
            </div>
          </div>
          <div class="mgp-task-meta">
            <span>${v.has_metadata ? `Title + Desc${tagCount ? ` + ${tagCount} #Tags` : ""}` : v.name}</span>
            <span style="color:#10b981;font-weight:600;">100%</span>
          </div>
        </div>
      `;
    }).join("");

    downloadedList.querySelectorAll(".dl-delete-file-btn").forEach(btn => {
      btn.addEventListener("click", async () => {
        const fpath = decodeURIComponent(btn.dataset.path || "");
        if (!fpath) return;
        btn.disabled = true;
        btn.textContent = "⏳";
        try {
          await fetch(`${SERVER_URL}/api/media/downloaded/delete`, {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify({ path: fpath })
          });
          await updateDownloadedList();
        } catch (e) {
          btn.disabled = false;
          btn.textContent = "🗑";
        }
      });
    });
  } catch (e) {}
}

async function callQueueAction(endpoint) {
  if (!isServerOnline) return;
  try {
    await fetch(`${SERVER_URL}${endpoint}`, { method: "POST" });
    await updateQueue();
  } catch (e) {}
}

if (btnPauseAll) btnPauseAll.addEventListener("click", () => callQueueAction("/api/queue/pause-all"));
if (btnResumeAll) btnResumeAll.addEventListener("click", () => callQueueAction("/api/queue/resume-all"));
if (btnCancelAll) btnCancelAll.addEventListener("click", () => callQueueAction("/api/queue/cancel-all"));
if (btnDeleteAll) btnDeleteAll.addEventListener("click", () => callQueueAction("/api/queue/delete-all"));

async function updateQueue() {
  if (!isServerOnline) return;

  try {
    const res = await fetch(`${SERVER_URL}/api/queue`);
    const data = await res.json();
    const tasks = data.tasks || [];
    lastTasksData = tasks;

    if (queueCountBadge) {
      queueCountBadge.textContent = tasks.length > 0 ? `(${tasks.length})` : "";
    }
    if (bulkQueueBar) {
      bulkQueueBar.style.display = tasks.length > 0 ? "flex" : "none";
    }

    if (tasks.length === 0) {
      queueList.innerHTML = `<div class="mgp-empty-state">No downloads yet. Click Download to start!</div>`;
      return;
    }

    queueList.innerHTML = tasks.slice(0, 80).map(t => {
      const percent = t.progress_percent || 0;
      const statusClass = t.status || "queued";
      const isFailed = statusClass === "failed";
      const isActive = ["queued", "starting", "downloading", "processing"].includes(statusClass);
      const isPausedOrStopped = ["paused", "cancelled", "failed"].includes(statusClass);

      const isCompleted = statusClass === "completed";
      const badgeHtml = isCompleted
        ? `<span class="mgp-done-tick" title="Downloaded 100%">✔</span>`
        : `<span class="mgp-task-badge ${statusClass}">${statusClass}</span>`;

      return `
        <div class="mgp-task-item">
          <div class="mgp-task-top">
            <span class="mgp-task-title" title="${t.title || t.url}">${t.title || t.url}</span>
            <div class="mgp-task-actions">
              ${badgeHtml}
              ${isActive ? `<button class="mgp-task-icon-btn task-act-btn" data-id="${t.task_id}" data-act="pause" title="Pause">⏸</button>` : ""}
              ${isActive ? `<button class="mgp-task-icon-btn task-act-btn" data-id="${t.task_id}" data-act="cancel" title="Cancel">✖</button>` : ""}
              ${isPausedOrStopped ? `<button class="mgp-task-icon-btn task-act-btn" data-id="${t.task_id}" data-act="resume" title="Resume / Retry">▶</button>` : ""}
              <button class="mgp-task-icon-btn danger task-act-btn" data-id="${t.task_id}" data-act="delete" title="Delete">🗑</button>
            </div>
          </div>
          ${isFailed ? `
            <div style="font-size:11px;color:#ef4444;margin:3px 0;display:flex;justify-content:space-between;align-items:center;">
              <span style="overflow:hidden;text-overflow:ellipsis;white-space:nowrap;max-width:260px;">${t.error || 'Download failed'}</span>
              <button class="mgp-text-btn copy-single-error-btn" data-err="${encodeURIComponent(t.error || '')}">Copy</button>
            </div>
          ` : `
            <div class="mgp-progress-bar-bg">
              <div class="mgp-progress-bar-fill" style="width: ${percent}%;"></div>
            </div>
          `}
          <div class="mgp-task-meta">
            <span>${t.speed || '--'} • ETA: ${t.eta || '--'}</span>
            <span>${percent}%</span>
          </div>
        </div>
      `;
    }).join('');

    // Per-task action listeners
    queueList.querySelectorAll(".task-act-btn").forEach(btn => {
      btn.addEventListener("click", () => {
        const tid = btn.dataset.id;
        const act = btn.dataset.act;
        callQueueAction(`/api/task/${tid}/${act}`);
      });
    });

    // Single error copy listeners
    queueList.querySelectorAll(".copy-single-error-btn").forEach(b => {
      b.addEventListener("click", (e) => {
        const err = decodeURIComponent(b.dataset.err || "");
        navigator.clipboard.writeText(err);
        b.textContent = "Copied!";
        setTimeout(() => b.textContent = "Copy", 2000);
      });
    });
  } catch (e) {}
}

// Copy All Diagnostic Logs
if (btnCopyLogs) {
  btnCopyLogs.addEventListener("click", () => {
    const logs = {
      timestamp: new Date().toISOString(),
      serverOnline: isServerOnline,
      tasks: lastTasksData
    };
    navigator.clipboard.writeText(JSON.stringify(logs, null, 2)).then(() => {
      btnCopyLogs.textContent = "✅ Copied!";
      setTimeout(() => btnCopyLogs.textContent = "📋 Copy Logs", 2500);
    }).catch(() => {
      alert("Failed to copy logs to clipboard.");
    });
  });
}

// --- Event Handlers ---

// --- In-Popup Visual Folder Explorer ---
const folderModal = document.getElementById("mgp-folder-picker-modal");
const btnCloseFolderModal = document.getElementById("btn-close-folder-modal");
const folderShortcutsRow = document.getElementById("folder-shortcuts-row");
const folderCurrentPathText = document.getElementById("folder-current-path-text");
const folderItemsList = document.getElementById("folder-items-list");
const btnFolderGoUp = document.getElementById("btn-folder-go-up");
const btnConfirmChooseFolder = document.getElementById("btn-confirm-choose-folder");

let activeExplorerPath = "";
let parentExplorerPath = null;

async function loadFolderExplorer(targetPath = "") {
  if (!isServerOnline) return;
  folderCurrentPathText.textContent = "Loading...";
  folderItemsList.innerHTML = `<div style="padding:10px;text-align:center;color:#64748b;font-size:11px;">Scanning folders...</div>`;
  
  try {
    const url = targetPath ? `${SERVER_URL}/api/fs/browse?path=${encodeURIComponent(targetPath)}` : `${SERVER_URL}/api/fs/browse`;
    const res = await fetch(url);
    const data = await res.json();
    if (data.success) {
      activeExplorerPath = data.current;
      parentExplorerPath = data.parent;
      folderCurrentPathText.textContent = data.current;
      folderCurrentPathText.title = data.current;

      // Populate Drives & Shortcuts
      let chipsHtml = "";
      if (data.drives && data.drives.length > 0) {
        data.drives.forEach(drv => {
          chipsHtml += `<button class="mgp-shortcut-chip" data-path="${drv}">💾 ${drv}</button>`;
        });
      }
      if (data.shortcuts && data.shortcuts.length > 0) {
        data.shortcuts.forEach(sc => {
          chipsHtml += `<button class="mgp-shortcut-chip" data-path="${sc.path}">${sc.name}</button>`;
        });
      }
      folderShortcutsRow.innerHTML = chipsHtml;

      // Click listener for shortcut chips
      folderShortcutsRow.querySelectorAll(".mgp-shortcut-chip").forEach(chip => {
        chip.addEventListener("click", () => {
          loadFolderExplorer(chip.dataset.path);
        });
      });

      // Populate Subfolders List
      if (data.folders && data.folders.length > 0) {
        folderItemsList.innerHTML = data.folders.map(fname => `
          <div class="mgp-folder-item" data-folder="${fname}">
            <span class="mgp-folder-item-icon">📁</span>
            <span class="mgp-folder-item-name" title="${fname}">${fname}</span>
          </div>
        `).join("");

        folderItemsList.querySelectorAll(".mgp-folder-item").forEach(item => {
          item.addEventListener("click", () => {
            const separator = activeExplorerPath.endsWith("\\") || activeExplorerPath.endsWith("/") ? "" : "\\";
            const newPath = activeExplorerPath + separator + item.dataset.folder;
            loadFolderExplorer(newPath);
          });
        });
      } else {
        folderItemsList.innerHTML = `<div style="padding:10px;text-align:center;color:#94a3b8;font-size:11px;">(No subfolders found)</div>`;
      }

      if (btnFolderGoUp) btnFolderGoUp.disabled = !parentExplorerPath;
    }
  } catch (err) {
    folderCurrentPathText.textContent = "Error loading folders";
  }
}

// Browse / Select Custom Folder
if (btnBrowseFolder) {
  btnBrowseFolder.addEventListener("click", () => {
    if (!folderModal) return;
    if (folderModal.style.display === "none" || !folderModal.style.display) {
      folderModal.style.display = "flex";
      const startDir = displayDownloadDir ? displayDownloadDir.value.trim() : "";
      loadFolderExplorer(startDir);
    } else {
      folderModal.style.display = "none";
    }
  });
}

if (btnCloseFolderModal) {
  btnCloseFolderModal.addEventListener("click", () => {
    if (folderModal) folderModal.style.display = "none";
  });
}

if (btnFolderGoUp) {
  btnFolderGoUp.addEventListener("click", () => {
    if (parentExplorerPath) {
      loadFolderExplorer(parentExplorerPath);
    }
  });
}

if (btnConfirmChooseFolder) {
  btnConfirmChooseFolder.addEventListener("click", () => {
    if (activeExplorerPath) {
      if (displayDownloadDir) {
        displayDownloadDir.value = activeExplorerPath;
        displayDownloadDir.dataset.touched = "true";
      }
      if (folderModal) folderModal.style.display = "none";
      saveCustomFolder();
    }
  });
}

// Save Custom Folder Directly (Input Box + Button)
async function saveCustomFolder() {
  if (!isServerOnline) {
    alert("MediaGrabber server is offline!");
    return;
  }
  const folderPath = displayDownloadDir ? displayDownloadDir.value.trim() : "";
  if (!folderPath) {
    alert("Please enter a valid folder path!");
    return;
  }
  if (btnSaveFolder) {
    btnSaveFolder.disabled = true;
    btnSaveFolder.textContent = "⏳ Saving...";
  }
  try {
    const res = await fetch(`${SERVER_URL}/api/config`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ download_dir: folderPath })
    });
    const data = await res.json();
    if (data.success && data.config) {
      if (displayDownloadDir) displayDownloadDir.value = data.config.download_dir;
      if (cfgDownloadDir) cfgDownloadDir.value = data.config.download_dir;
      if (btnSaveFolder) {
        btnSaveFolder.textContent = "✅ Saved!";
        setTimeout(() => { btnSaveFolder.textContent = "💾 Save"; }, 1500);
      }
    } else {
      if (btnSaveFolder) {
        btnSaveFolder.textContent = "❌ Error";
        setTimeout(() => { btnSaveFolder.textContent = "💾 Save"; }, 1500);
      }
    }
  } catch (e) {
    if (btnSaveFolder) {
      btnSaveFolder.textContent = "❌ Failed";
      setTimeout(() => { btnSaveFolder.textContent = "💾 Save"; }, 1500);
    }
  } finally {
    if (btnSaveFolder) btnSaveFolder.disabled = false;
  }
}

if (displayDownloadDir) {
  displayDownloadDir.addEventListener("input", () => {
    displayDownloadDir.dataset.touched = "true";
  });
  displayDownloadDir.addEventListener("keypress", (e) => {
    if (e.key === "Enter") {
      saveCustomFolder();
    }
  });
}

if (btnSaveFolder) {
  btnSaveFolder.addEventListener("click", saveCustomFolder);
}

// Paste from Clipboard
btnPaste.addEventListener("click", async () => {
  try {
    const text = await navigator.clipboard.readText();
    if (text && text.trim()) {
      inputUrl.value = text.trim();
      inputUrl.focus();
      checkPlaylistUrl();
      btnPaste.textContent = "✅";
      setTimeout(() => btnPaste.textContent = "📋", 1500);
    } else {
      inputUrl.focus();
    }
  } catch (err) {
    // Fallback if clipboard permission is requested
    inputUrl.focus();
    document.execCommand("paste");
    setTimeout(checkPlaylistUrl, 200);
  }
});

// --- Playlist / Batch Mode Detection ---
const playlistBanner = document.getElementById("mgp-playlist-detected-banner");
const btnOpenBatchModal = document.getElementById("btn-open-batch-modal");
const playlistModal = document.getElementById("mgp-playlist-picker-modal");
const btnClosePlaylistModal = document.getElementById("btn-close-playlist-modal");
const batchPlaylistTitle = document.getElementById("batch-playlist-title");
const chkSelectAllBatch = document.getElementById("chk-select-all-batch");
const batchSelectedCountLabel = document.getElementById("batch-selected-count-label");
const batchPlaylistItemsList = document.getElementById("batch-playlist-items-list");
const btnStartBatchDownload = document.getElementById("btn-start-batch-download");

let loadedPlaylistVideos = [];

function checkPlaylistUrl() {
  const u = (inputUrl.value || "").trim();
  const isChannel = /youtube\.com\/(@|channel\/|c\/|user\/)/.test(u);
  const isPlaylist = u.includes("list=") || u.includes("/playlist") || isChannel;
  if (playlistBanner) {
    playlistBanner.style.display = isPlaylist ? "flex" : "none";
    const plText = playlistBanner.querySelector(".mgp-pl-text");
    if (plText) {
      plText.textContent = isChannel
        ? (u.includes("/shorts") ? "Channel Shorts detected" : "Channel Videos detected")
        : "Playlist / Batch detected";
    }
    if (btnOpenBatchModal) {
      btnOpenBatchModal.textContent = isChannel ? "📋 Select & Download All" : "📋 Download Playlist";
    }
  }
}

inputUrl.addEventListener("input", checkPlaylistUrl);

async function loadPlaylistItems(url) {
  if (!playlistModal || !batchPlaylistItemsList) return;
  playlistModal.style.display = "flex";
  batchPlaylistTitle.textContent = "Scanning playlist...";
  batchPlaylistItemsList.innerHTML = `<div style="padding:12px;text-align:center;color:#64748b;font-size:11px;">Scanning videos with MediaGrabber...</div>`;
  btnStartBatchDownload.disabled = true;
  btnStartBatchDownload.textContent = "⏳ Scanning...";

  try {
    const res = await fetch(`${SERVER_URL}/api/playlist-info`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ url: url })
    });
    const data = await res.json();
    if (data.success && data.videos && data.videos.length > 0) {
      loadedPlaylistVideos = data.videos;
      batchPlaylistTitle.textContent = `${data.title || 'Playlist'} (${data.videos.length})`;
      batchPlaylistTitle.title = data.title || 'Playlist';

      batchPlaylistItemsList.innerHTML = data.videos.map((v, i) => `
        <div class="mgp-batch-item-row">
          <input type="checkbox" class="mgp-batch-chk" data-idx="${i}" checked style="accent-color:#38bdf8; width:16px; height:16px;">
          ${v.thumbnail ? `<img src="${v.thumbnail}" class="mgp-batch-item-thumb" onerror="this.style.display='none'">` : ''}
          <div class="mgp-batch-item-info">
            <div class="mgp-batch-item-title" title="${v.title}">${v.title}</div>
            <div class="mgp-batch-item-duration">${v.duration}</div>
          </div>
        </div>
      `).join("");

      const updateBatchCount = () => {
        const checked = batchPlaylistItemsList.querySelectorAll(".mgp-batch-chk:checked");
        batchSelectedCountLabel.textContent = `${checked.length} selected`;
        btnStartBatchDownload.textContent = `⬇️ Start Download (${checked.length})`;
        btnStartBatchDownload.disabled = checked.length === 0;
        if (chkSelectAllBatch) chkSelectAllBatch.checked = checked.length === loadedPlaylistVideos.length;
      };

      batchPlaylistItemsList.querySelectorAll(".mgp-batch-chk").forEach(cb => {
        cb.addEventListener("change", updateBatchCount);
      });

      if (chkSelectAllBatch) {
        chkSelectAllBatch.checked = true;
        chkSelectAllBatch.onchange = () => {
          batchPlaylistItemsList.querySelectorAll(".mgp-batch-chk").forEach(cb => cb.checked = chkSelectAllBatch.checked);
          updateBatchCount();
        };
      }

      updateBatchCount();
    } else {
      batchPlaylistItemsList.innerHTML = `<div style="padding:12px;text-align:center;color:#ef4444;font-size:11px;">${data.error || "No videos found in playlist"}</div>`;
      btnStartBatchDownload.disabled = true;
      btnStartBatchDownload.textContent = "❌ Failed to load";
    }
  } catch (e) {
    batchPlaylistItemsList.innerHTML = `<div style="padding:12px;text-align:center;color:#ef4444;font-size:11px;">Server offline or error loading playlist</div>`;
    btnStartBatchDownload.disabled = true;
    btnStartBatchDownload.textContent = "❌ Server Offline";
  }
}

if (btnOpenBatchModal) {
  btnOpenBatchModal.addEventListener("click", () => {
    const u = inputUrl.value.trim();
    if (u) loadPlaylistItems(u);
  });
}

if (btnClosePlaylistModal) {
  btnClosePlaylistModal.addEventListener("click", () => {
    if (playlistModal) playlistModal.style.display = "none";
  });
}

if (btnStartBatchDownload) {
  btnStartBatchDownload.addEventListener("click", async () => {
    const checked = Array.from(batchPlaylistItemsList.querySelectorAll(".mgp-batch-chk:checked"));
    const selectedUrls = checked.map(cb => loadedPlaylistVideos[parseInt(cb.dataset.idx, 10)].url).filter(Boolean);
    if (selectedUrls.length === 0) return;

    btnStartBatchDownload.disabled = true;
    btnStartBatchDownload.textContent = `Queuing ${selectedUrls.length} videos...`;

    try {
      const res = await fetch(`${SERVER_URL}/api/download`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          urls: selectedUrls,
          quality: selectQuality.value
        })
      });
      const data = await res.json();
      if (data.success) {
        if (playlistModal) playlistModal.style.display = "none";
        inputUrl.value = "";
        checkPlaylistUrl();
        updateQueue();
      } else {
        alert("Error queuing batch: " + (data.error || "Failed"));
      }
    } catch (e) {
      alert("Failed to queue batch downloads: Server offline");
    } finally {
      btnStartBatchDownload.disabled = false;
      btnStartBatchDownload.textContent = "⬇️ Start Batch Download";
    }
  });
}

// Start Download
btnDownload.addEventListener("click", async () => {
  const url = inputUrl.value.trim();
  if (!url) {
    inputUrl.focus();
    return;
  }

  if (!isServerOnline) {
    alert("MediaGrabber server is offline!\nPlease run 'start_server.bat' first.");
    return;
  }

  btnDownload.disabled = true;
  btnDownload.textContent = "Queuing...";

  try {
    const res = await fetch(`${SERVER_URL}/api/download`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({
        urls: [url],
        quality: selectQuality.value
      })
    });
    const result = await res.json();
    if (result.success) {
      inputUrl.value = "";
      updateQueue();
    } else {
      alert("Error: " + (result.error || "Failed to queue"));
    }
  } catch (err) {
    alert("Connection to local server failed.");
  } finally {
    btnDownload.disabled = false;
    btnDownload.textContent = "⬇️ Download";
  }
});

// Open Studio Dashboard
if (btnOpenStudio) {
  btnOpenStudio.addEventListener("click", () => {
    chrome.tabs.create({ url: "http://127.0.0.1:8765/dashboard" });
  });
}

// Toggle Settings Pane
btnToggleSettings.addEventListener("click", () => {
  settingsPane.style.display = settingsPane.style.display === "none" ? "flex" : "none";
});

cfgDownloadDir.addEventListener("input", () => {
  cfgDownloadDir.dataset.touched = "true";
});

// Save Settings
btnSaveSettings.addEventListener("click", async () => {
  if (!isServerOnline) return;
  const newDir = (displayDownloadDir ? displayDownloadDir.value.trim() : "") || cfgDownloadDir.value.trim();
  const cookies = cfgCookies.value;

  try {
    await fetch(`${SERVER_URL}/api/config`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({
        download_dir: newDir,
        browser_cookies: cookies
      })
    });
    alert("Settings saved successfully!");
    settingsPane.style.display = "none";
  } catch (e) {
    alert("Failed to save settings to server.");
  }
});

// Clear Completed
btnClearCompleted.addEventListener("click", async () => {
  if (!isServerOnline) return;
  try {
    await fetch(`${SERVER_URL}/api/clear-completed`, { method: "POST" });
    updateQueue();
  } catch (e) {}
});

// --- Auto-fill from active tab if it's a video ---
try {
  chrome.tabs.query({ active: true, currentWindow: true }, (tabs) => {
    if (tabs && tabs[0] && tabs[0].url) {
      const u = tabs[0].url;
      if (u.includes("youtube.com/watch") || u.includes("youtube.com/shorts") || u.includes("youtube.com/playlist") || u.includes("youtube.com/@") || u.includes("youtube.com/channel/") || u.includes("youtube.com/c/") || u.includes("youtube.com/user/") || u.includes("facebook.com/reel") || u.includes("facebook.com/watch")) {
        if (!inputUrl.value) {
          inputUrl.value = u;
          checkPlaylistUrl();
        }
      }
    }
  });
} catch (e) {}

// --- Initialization & Loop ---
(async () => {
  await checkServerHealth();
  await updateQueue();
  await updateDownloadedList();
  setInterval(async () => {
    await checkServerHealth();
    await updateQueue();
    await updateDownloadedList();
  }, 2500);
})();
