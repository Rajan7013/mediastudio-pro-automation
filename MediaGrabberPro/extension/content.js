// ==========================================================
// MediaGrabber Pro - Master IDM Engine (v18.0 Rock-Solid Precision)
// 1. Precise Video Box Targeting: Bar sits strictly on the video player (not post headers)
// 2. High-Performance Window-Level Drag: Capture-phase tracking prevents Facebook gestures from breaking drag
// 3. Persistent Clamping: Bar stays firmly glued to the active video during scroll and drag
// 4. Instant Multi-Stream Downloads: 8K/4K/1080p and Facebook HD/SD
// ==========================================================

const SERVER_URL = "http://127.0.0.1:8765";

let currentDownloadDir = "";
function checkInitialDownloadDir() {
  fetch(`${SERVER_URL}/api/status`).then(r => r.json()).then(d => {
    if (d && d.download_dir) currentDownloadDir = d.download_dir;
  }).catch(() => {});
}
checkInitialDownloadDir();

// Purge any legacy bars or elements
try {
  document.querySelectorAll(".idm-floating-bar:not(#idm-master-floating-bar), #idm-toast-alert, .idm-portal-menu, .idm-modal-overlay").forEach(el => el.remove());
  ["idm_bar_pos", "mgp_yt_player_pos", "mgp_yt_shorts_pos", "mgp_fb_reel_pos"].forEach(k => localStorage.removeItem(k));
} catch (e) {}

// --- Toast Notification ---
function showToast(message, isError = false) {
  try {
    let toast = document.getElementById("idm-toast-alert");
    if (!toast) {
      toast = document.createElement("div");
      toast.id = "idm-toast-alert";
      toast.className = "idm-toast-alert";
      document.body.appendChild(toast);
    }
    toast.textContent = message;
    toast.className = isError ? "idm-toast-alert error show" : "idm-toast-alert show";
    clearTimeout(toast._timer);
    toast._timer = setTimeout(() => {
      if (toast) toast.className = "idm-toast-alert";
    }, 3500);
  } catch (e) {}
}

function stopEvent(e) {
  if (!e) return;
  e.stopPropagation();
  if (typeof e.stopImmediatePropagation === "function") e.stopImmediatePropagation();
  if (typeof e.preventDefault === "function") e.preventDefault();
}

// --- Trigger Download ---
async function triggerDownload(url, quality = "best", title = "Video") {
  if (!url || url.includes("/results?") || url === "about:blank") {
    showToast("❌ Could not resolve video URL", true);
    return;
  }
  try { chrome.runtime.sendMessage({ action: "sync_cookies" }); } catch (e) {}
  const displayTitle = (title || "Video").slice(0, 50);
  showToast(`🚀 Sending "${displayTitle}" (${quality}) to MediaGrabber...`);
  try {
    const res = await fetch(`${SERVER_URL}/api/download`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ urls: [url], quality: quality })
    });
    const data = await res.json();
    if (data.success) {
      showToast(`✅ Queued: "${displayTitle}" in MediaGrabber!`);
    } else {
      showToast(`❌ Error: ${data.error || "Failed to download"}`, true);
    }
  } catch (e) {
    showToast(`⚠️ Server offline! Please start MediaGrabber server.`, true);
  }
}

// --- Fetch Video Formats from Local Server (with caching) ---
const clientFormatCache = new Map();
async function fetchVideoFormats(url) {
  if (!url || url.includes("/results?")) return null;
  if (clientFormatCache.has(url)) return clientFormatCache.get(url);
  try {
    const res = await fetch(`${SERVER_URL}/api/formats`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ url: url })
    });
    const data = await res.json();
    if (data && data.success) {
      clientFormatCache.set(url, data);
    }
    return data;
  } catch (e) {
    return null;
  }
}

// ==========================================================
// 1. YouTube Target Resolver
// ==========================================================
function getYouTubeTarget(target) {
  if (!location.hostname.includes("youtube.com")) return null;

  // A. YouTube Watch Page Player
  if (location.pathname === "/watch") {
    const player = target.closest("#movie_player, .html5-video-player");
    if (player) {
      const r = player.getBoundingClientRect();
      if (r.width > 200 && r.height > 140) {
        let title = "";
        const titleEl = document.querySelector("h1.ytd-watch-metadata yt-formatted-string, #title h1, .ytp-title-link");
        if (titleEl) title = titleEl.innerText.trim();
        return {
          type: "yt-watch",
          el: player,
          card: player,
          url: location.href,
          title: title || document.title.replace(/ - YouTube$/, "").trim() || "YouTube Video",
          isPlaylist: location.search.includes("list=")
        };
      }
    }
  }

  // B. YouTube Shorts Player
  if (location.pathname.startsWith("/shorts")) {
    const shorts = target.closest("ytd-reel-video-renderer[is-active], #shorts-player, ytd-shorts");
    if (shorts) {
      const r = shorts.getBoundingClientRect();
      if (r.width > 140 && r.height > 200) {
        let title = "";
        const titleEl = shorts.querySelector("h2.title, #shorts-player h2");
        if (titleEl) title = titleEl.innerText.trim();
        return {
          type: "yt-shorts",
          el: shorts,
          card: shorts,
          url: location.href,
          title: title || "YouTube Short",
          isPlaylist: false
        };
      }
    }
  }

  // C. YouTube Cards (Search, Home, Channel, Mixes, Sidebar)
  const card = target.closest(
    "ytd-video-renderer, ytd-rich-item-renderer, ytd-grid-video-renderer, " +
    "ytd-compact-video-renderer, ytd-playlist-video-renderer, ytd-playlist-panel-video-renderer, " +
    "ytd-reel-item-renderer, ytd-radio-renderer, ytd-movie-renderer"
  );

  if (card) {
    let url = "";
    const linkEl = card.querySelector("a#video-title, a#video-title-link, a#thumbnail, a[href*='/watch'], a[href*='/shorts']");
    if (linkEl && linkEl.getAttribute("href")) {
      const href = linkEl.getAttribute("href");
      url = href.startsWith("http") ? href : new URL(href, location.origin).href;
    }

    let title = "";
    const titleEl = card.querySelector("#video-title, #video-title-link, h3, #title");
    if (titleEl) {
      title = (titleEl.innerText || titleEl.getAttribute("title") || "").trim();
    }
    if (!title) {
      const img = card.querySelector("img[alt]");
      if (img && img.alt) title = img.alt.trim();
    }

    const anchorEl = card.querySelector("ytd-thumbnail, ytd-playlist-thumbnail, a#thumbnail") || card;
    const r = anchorEl.getBoundingClientRect();
    if (r.width > 60 && r.height > 40 && url) {
      return {
        type: "yt-card",
        el: anchorEl,
        card: card,
        url: url,
        title: title || "YouTube Video",
        isPlaylist: url.includes("list=")
      };
    }
  }

  // Standalone thumbnail fallback
  const thumb = target.closest("ytd-thumbnail, ytd-playlist-thumbnail");
  if (thumb && !thumb.closest("#movie_player")) {
    const a = thumb.querySelector("a[href*='/watch'], a[href*='/shorts']");
    if (a && a.getAttribute("href")) {
      const url = new URL(a.getAttribute("href"), location.origin).href;
      const img = thumb.querySelector("img[alt]");
      const title = img ? img.alt.trim() : "YouTube Video";
      return {
        type: "yt-card",
        el: thumb,
        card: thumb,
        url: url,
        title: title,
        isPlaylist: url.includes("list=")
      };
    }
  }

  // D. YouTube Playlist View Page (/playlist?list=...)
  if (location.pathname === "/playlist" || location.search.includes("list=")) {
    const plHeader = target.closest("ytd-playlist-header-renderer, #page-manager ytd-browse[page-subtype='playlist'], ytd-playlist-sidebar-renderer");
    if (plHeader) {
      let title = "";
      const titleEl = document.querySelector("yt-dynamic-sizing-formatted-string#text, #title h1, h1.ytd-playlist-header-renderer");
      if (titleEl) title = titleEl.innerText.trim();
      return {
        type: "yt-playlist-page",
        el: plHeader,
        card: plHeader,
        url: location.href,
        title: title || document.title.replace(/ - YouTube$/, "").trim() || "YouTube Playlist",
        isPlaylist: true
      };
    }
  }

  // D2. YouTube Channel Pages (/@handle/shorts, /@handle/videos, /channel/...)
  const isChannelPage = /^\/(@[^/]+|channel\/[^/]+|c\/[^/]+|user\/[^/]+)(\/(shorts|videos|streams|playlists|featured))?\/?$/.test(location.pathname);
  if (isChannelPage) {
    const chHeader = target.closest("ytd-c4-tabbed-header-renderer, yt-page-header-renderer, #channel-header, #tabsContainer");
    if (chHeader) {
      let title = document.title.replace(/ - YouTube$/, "").trim() || "YouTube Channel";
      return {
        type: "yt-channel-page",
        el: chHeader,
        card: chHeader,
        url: location.href,
        title: title,
        isPlaylist: true
      };
    }
  }

  return null;
}

// ==========================================================
// 2. Facebook Target Resolver (Strict Video Box Identification)
// ==========================================================
function getFacebookTarget(target) {
  if (!location.hostname.includes("facebook.com")) return null;

  // A. Facebook Fullscreen / Modal Reel View (facebook.com/reel/...)
  if (location.pathname.includes("/reel/") || location.pathname.includes("/reels/")) {
    const reelContainer = document.querySelector("div[role='main']") || document.body;
    const vid = reelContainer.querySelector("video") || document.querySelector("video");
    const anchorEl = vid ? (vid.parentElement || vid) : reelContainer;
    const r = anchorEl.getBoundingClientRect();
    if (r.width > 120 && r.height > 120) {
      let title = "";
      const tEl = reelContainer.querySelector("h2, span[dir='auto']");
      if (tEl) title = tEl.innerText.trim().slice(0, 60);
      return {
        type: "fb-reel",
        el: anchorEl,
        card: reelContainer,
        url: location.href,
        title: title || "Facebook Reel",
        isPlaylist: false
      };
    }
  }

  // B. Facebook Feed, Watch, Search, and Page Posts
  const vid = target.closest("video") || target.querySelector("video");
  let videoBox = null;
  let postCard = null;
  let videoUrl = "";
  let videoTitle = "";

  if (vid) {
    videoBox = vid.parentElement || vid;
    postCard = vid.closest("div[role='article'], div[data-pagelet*='FeedUnit'], div[data-pagelet*='Video']") || videoBox;
  } else {
    // Check if hovering a reel/video link directly
    const link = target.closest("a[href*='/reel/'], a[href*='/reels/'], a[href*='/videos/'], a[href*='/watch']");
    if (link) {
      videoUrl = link.href;
      const img = link.querySelector("img") || link.parentElement?.querySelector("img");
      videoBox = img ? img.parentElement : link;
      postCard = link.closest("div[role='article'], div[data-pagelet*='FeedUnit']") || link.parentElement;
    } else {
      // Check if hovering inside a post container with video
      const art = target.closest("div[role='article'], div[data-pagelet*='FeedUnit'], div[data-pagelet*='Video']");
      if (art) {
        const foundVid = art.querySelector("video");
        const foundLink = art.querySelector("a[href*='/reel/'], a[href*='/videos/'], a[href*='/watch']");
        if (foundVid || foundLink) {
          postCard = art;
          videoBox = foundVid ? (foundVid.parentElement || foundVid) : (art.querySelector("img")?.parentElement || art);
          if (foundLink) videoUrl = foundLink.href;
          else if (foundVid && foundVid.src) videoUrl = foundVid.src;
        }
      }
    }
  }

  if (videoBox) {
    const r = videoBox.getBoundingClientRect();
    if (r.width > 120 && r.height > 80) {
      if (!videoUrl) {
        const a = postCard?.querySelector("a[href*='/reel/'], a[href*='/videos/'], a[href*='/watch']");
        if (a && a.href) videoUrl = a.href;
        else if (vid && vid.src) videoUrl = vid.src;
        else videoUrl = location.href;
      }

      if (!videoTitle && postCard) {
        const t = postCard.querySelector("h2, h3, span[dir='auto']");
        if (t) videoTitle = t.innerText.trim().slice(0, 60);
      }
      if (!videoTitle && videoBox) {
        const img = videoBox.querySelector("img[alt]");
        if (img && img.alt) videoTitle = img.alt.trim().slice(0, 60);
      }

      return {
        type: "fb-feed",
        el: videoBox, // Strictly the video player box!
        card: postCard || videoBox,
        url: videoUrl,
        title: videoTitle || "Facebook Video",
        isPlaylist: false
      };
    }
  }

  return null;
}

// Master target resolver
function findVideoTarget(target) {
  if (!target || target === document.body || target === document.documentElement) return null;
  return getYouTubeTarget(target) || getFacebookTarget(target);
}

// ==========================================================
// Master IDM Floating Bar Controller
// ==========================================================
let masterBar = null;
let currentTarget = null;
let hideTimer = null;
let isMouseOverBar = false;
let isMouseOverVideo = false;

// Dragging States
let isDragging = false;
let isDragMoved = false;
let justFinishedDragging = false;
let dragStartX = 0, dragStartY = 0;
let dragStartLeft = 0, dragStartTop = 0;
let customOffset = null; // Stored per-drag offset relative to active video box

// Last known pointer coordinates
let lastMouseX = 0;
let lastMouseY = 0;

// Active Dropdown Menu
let activePortalMenu = null;

function closePortalMenu() {
  if (activePortalMenu) {
    activePortalMenu.remove();
    activePortalMenu = null;
  }
  if (masterBar) {
    masterBar.classList.remove("idm-active");
  }
}

document.addEventListener("click", (e) => {
  if (activePortalMenu && !activePortalMenu.contains(e.target) && !masterBar?.contains(e.target)) {
    closePortalMenu();
    if (!isMouseOverVideo && !isMouseOverBar) {
      scheduleHide(400);
    }
  }
}, true);

// ==========================================================
// Build the Master IDM Floating Bar DOM
// ==========================================================
function getOrCreateMasterBar() {
  if (masterBar && document.body.contains(masterBar)) return masterBar;

  masterBar = document.createElement("div");
  masterBar.id = "idm-master-floating-bar";
  masterBar.className = "idm-floating-bar";

  masterBar.innerHTML = `
    <div class="idm-drag-handle" title="Drag to reposition"><span class="idm-drag-dots">⋮⋮</span></div>
    <div class="idm-btn-main" title="Click to choose quality or download">
      <span class="idm-play-icon">▶</span>
      <span class="idm-btn-text">Download this video</span>
    </div>
    <div class="idm-btn-sep"></div>
    <div class="idm-btn-extra idm-btn-arrow" title="Choose quality">▼</div>
    <div class="idm-btn-sep"></div>
    <div class="idm-btn-extra idm-btn-help" title="Help">?</div>
    <div class="idm-btn-sep"></div>
    <div class="idm-btn-extra idm-btn-close" title="Hide">✖</div>
    <div class="idm-tooltip">Download this video with MediaGrabber</div>
  `;

  document.body.appendChild(masterBar);

  const dragHandle = masterBar.querySelector(".idm-drag-handle");
  const btnMain = masterBar.querySelector(".idm-btn-main");
  const btnArrow = masterBar.querySelector(".idm-btn-arrow");
  const btnHelp = masterBar.querySelector(".idm-btn-help");
  const btnClose = masterBar.querySelector(".idm-btn-close");

  // Drag Start (Mousedown & Pointerdown)
  const onDragStart = (e) => {
    if (e.button !== 0) return;
    isDragging = true;
    isDragMoved = false;
    dragStartX = e.clientX;
    dragStartY = e.clientY;
    const r = masterBar.getBoundingClientRect();
    dragStartLeft = r.left;
    dragStartTop = r.top;
    masterBar.classList.add("idm-drag-active");
    stopEvent(e);
  };

  dragHandle.addEventListener("mousedown", onDragStart);
  dragHandle.addEventListener("pointerdown", onDragStart);

  // Main Download Button Click
  btnMain.addEventListener("click", (e) => {
    stopEvent(e);
    if (justFinishedDragging) return;
    const meta = masterBar?._lockedMetadata || currentTarget;
    if (meta && meta.isPlaylist) {
      closePortalMenu();
      openPlaylistModal(meta.url);
    } else {
      openDropdownMenu();
    }
  });

  // Arrow Quality Dropdown Click
  btnArrow.addEventListener("click", (e) => {
    stopEvent(e);
    if (justFinishedDragging) return;
    openDropdownMenu();
  });

  // Help Button
  btnHelp.addEventListener("click", (e) => {
    stopEvent(e);
    showToast("ℹ️ MediaGrabber Pro: Drag ⋮⋮ to position. Click ▶ to download in 8K, 4K, 1080p, or Audio.");
  });

  // Close Button
  btnClose.addEventListener("click", (e) => {
    stopEvent(e);
    closePortalMenu();
    hideMasterBarImmediate();
  });

  // Hover lock listeners on the bar
  masterBar.addEventListener("mouseenter", () => {
    isMouseOverBar = true;
    clearTimeout(hideTimer);
    masterBar.classList.add("idm-visible");
  });

  masterBar.addEventListener("mouseleave", () => {
    isMouseOverBar = false;
    if (!isMouseOverVideo && !activePortalMenu && !isDragging) {
      scheduleHide(800);
    }
  });

  return masterBar;
}

// ==========================================================
// Window-Level Drag & Move Handlers (Capture Phase)
// ==========================================================
function handleGlobalDragMove(e) {
  lastMouseX = e.clientX;
  lastMouseY = e.clientY;

  if (!isDragging || !masterBar) return;

  const dx = e.clientX - dragStartX;
  const dy = e.clientY - dragStartY;

  if (Math.abs(dx) > 3 || Math.abs(dy) > 3) {
    isDragMoved = true;
    closePortalMenu();

    const maxLeft = window.innerWidth - masterBar.offsetWidth - 8;
    const maxTop = window.innerHeight - masterBar.offsetHeight - 8;
    const newLeft = Math.max(8, Math.min(maxLeft, dragStartLeft + dx));
    const newTop = Math.max(8, Math.min(maxTop, dragStartTop + dy));

    masterBar.style.left = `${newLeft}px`;
    masterBar.style.top = `${newTop}px`;
    masterBar.style.right = "auto";
  }

  stopEvent(e);
}

function handleGlobalDragEnd(e) {
  if (isDragging) {
    isDragging = false;
    if (masterBar) masterBar.classList.remove("idm-drag-active");

    if (isDragMoved) {
      justFinishedDragging = true;
      setTimeout(() => { justFinishedDragging = false; }, 120);

      // Record offset relative to current video box
      if (currentTarget && currentTarget.el && masterBar) {
        try {
          const cardRect = currentTarget.el.getBoundingClientRect();
          const barRect = masterBar.getBoundingClientRect();
          customOffset = {
            dx: barRect.left - cardRect.left,
            dy: barRect.top - cardRect.top
          };
        } catch (err) {}
      }
    }
    isDragMoved = false;
    stopEvent(e);
  }
}

// Attach to window in capture phase to prevent Facebook/YouTube from blocking drag
window.addEventListener("mousemove", handleGlobalDragMove, { capture: true, passive: false });
window.addEventListener("mouseup", handleGlobalDragEnd, { capture: true, passive: false });
window.addEventListener("pointermove", handleGlobalDragMove, { capture: true, passive: false });
window.addEventListener("pointerup", handleGlobalDragEnd, { capture: true, passive: false });

// ==========================================================
// Position Master Bar Over Active Target
// ==========================================================
function updateMasterBarPosition() {
  if (!masterBar || !currentTarget || !currentTarget.el) return;

  try {
    const cardRect = currentTarget.el.getBoundingClientRect();

    // If card is scrolled completely off-screen, hide bar
    if (cardRect.bottom < 10 || cardRect.top > window.innerHeight - 10 || cardRect.right < 10 || cardRect.left > window.innerWidth - 10) {
      hideMasterBarImmediate();
      return;
    }

    let left, top;

    // Use custom offset if user dragged it, clamped cleanly within/around the video box
    if (customOffset) {
      const minLeft = Math.max(8, cardRect.left - 10);
      const maxLeft = Math.min(window.innerWidth - masterBar.offsetWidth - 8, cardRect.right - masterBar.offsetWidth + 10);
      const minTop = Math.max(8, cardRect.top - 20);
      const maxTop = Math.min(window.innerHeight - masterBar.offsetHeight - 8, cardRect.bottom - masterBar.offsetHeight + 10);

      left = Math.max(minLeft, Math.min(maxLeft, cardRect.left + customOffset.dx));
      top = Math.max(minTop, Math.min(maxTop, cardRect.top + customOffset.dy));
    } else {
      // Default: top-right corner of the video target box
      left = cardRect.right - masterBar.offsetWidth - 8;
      top = cardRect.top + 8;
    }

    // Viewport bounds clamp
    const maxScreenLeft = window.innerWidth - masterBar.offsetWidth - 8;
    const maxScreenTop = window.innerHeight - masterBar.offsetHeight - 8;
    left = Math.max(8, Math.min(maxScreenLeft, left));
    top = Math.max(8, Math.min(maxScreenTop, top));

    masterBar.style.left = `${left}px`;
    masterBar.style.top = `${top}px`;
    masterBar.style.right = "auto";
    masterBar.classList.add("idm-visible");
  } catch (e) {}
}

function showMasterBarForTarget(targetInfo) {
  clearTimeout(hideTimer);
  getOrCreateMasterBar();

  // If already locked on this target and mouse is over the bar, keep stable
  if (currentTarget && currentTarget.card === targetInfo.card && (isMouseOverBar || isDragging)) {
    masterBar.classList.add("idm-visible");
    return;
  }

  // Lock target metadata directly onto master bar
  masterBar._lockedMetadata = {
    url: targetInfo.url,
    title: targetInfo.title,
    isPlaylist: targetInfo.isPlaylist
  };

  const btnText = masterBar.querySelector(".idm-btn-text");
  const playIcon = masterBar.querySelector(".idm-play-icon");
  if (targetInfo.isPlaylist) {
    if (btnText) btnText.textContent = "Download Playlist / Batch";
    if (playIcon) playIcon.textContent = "📋";
  } else {
    if (btnText) btnText.textContent = "Download this video";
    if (playIcon) playIcon.textContent = "▶";
  }

  currentTarget = targetInfo;
  updateMasterBarPosition();
}

function scheduleHide(delay = 800) {
  if (isDragging || activePortalMenu || isMouseOverBar) return;
  clearTimeout(hideTimer);
  hideTimer = setTimeout(() => {
    if (!isDragging && !activePortalMenu && !isMouseOverBar && !isMouseOverVideo) {
      hideMasterBarImmediate();
    }
  }, delay);
}

function hideMasterBarImmediate() {
  if (masterBar && !activePortalMenu && !isDragging && !isMouseOverBar) {
    masterBar.classList.remove("idm-visible");
    currentTarget = null;
  }
}

// Check element under cursor on scroll
function checkPointerOnScroll() {
  if (isDragging || isMouseOverBar || activePortalMenu) return;

  if (lastMouseX > 0 && lastMouseY > 0) {
    const elUnderCursor = document.elementFromPoint(lastMouseX, lastMouseY);
    if (elUnderCursor) {
      const target = findVideoTarget(elUnderCursor);
      if (target) {
        isMouseOverVideo = true;
        showMasterBarForTarget(target);
        return;
      }
    }
  }

  if (currentTarget) {
    updateMasterBarPosition();
  }
}

window.addEventListener("scroll", () => {
  checkPointerOnScroll();

  if (activePortalMenu && masterBar) {
    const r = masterBar.getBoundingClientRect();
    if (r.bottom < 0 || r.top > window.innerHeight) {
      closePortalMenu();
    } else {
      activePortalMenu.style.top = `${r.bottom + 2}px`;
      let left = r.left;
      if (left + 440 > window.innerWidth) left = Math.max(10, window.innerWidth - 450);
      activePortalMenu.style.left = `${Math.max(10, left)}px`;
    }
  }
}, true);

window.addEventListener("resize", () => {
  if (currentTarget && !isDragging) updateMasterBarPosition();
});

// ==========================================================
// Global Mouse Tracker (Zero Dead-Zone Hover Engine)
// ==========================================================
document.addEventListener("mouseover", (e) => {
  // 1. Entering the master bar or portal menu
  if (e.target.closest("#idm-master-floating-bar, .idm-portal-menu, .idm-modal-overlay")) {
    isMouseOverBar = true;
    clearTimeout(hideTimer);
    if (masterBar) masterBar.classList.add("idm-visible");
    return;
  }

  // 2. Entering a video card or player
  const target = findVideoTarget(e.target);
  if (target) {
    isMouseOverVideo = true;
    showMasterBarForTarget(target);
  } else {
    // 3. Moved outside video
    isMouseOverVideo = false;
    if (!isMouseOverBar && !activePortalMenu) {
      scheduleHide(800);
    }
  }
}, true);

// ==========================================================
// Portal Dropdown Menu (Exact IDM Formats & Batch)
// ==========================================================
function openDropdownMenu() {
  if (activePortalMenu) {
    closePortalMenu();
    return;
  }

  const bar = getOrCreateMasterBar();
  bar.classList.add("idm-active");

  // Always use locked metadata from master bar
  const metadata = bar._lockedMetadata || currentTarget || { url: "", title: "Video", isPlaylist: false };
  const videoUrl = metadata.url;
  const cleanTitle = metadata.title || "Video";
  const isPlaylist = metadata.isPlaylist;

  const defaultFormats = [
    { height: 1080, label: "MP4 file, quality 1080p Full HD", quality_tag: "1080p" },
    { height: 720, label: "MP4 file, quality 720p HD", quality_tag: "720p" },
    { height: 480, label: "MP4 file, quality 480p", quality_tag: "480p" },
    { height: 360, label: "MP4 file, quality 360p", quality_tag: "360p" },
    { height: 0, label: "Audio only (MP3 / Best Audio)", quality_tag: "audio_only" }
  ];

  const menu = document.createElement("div");
  menu.className = "idm-portal-menu";

  const rect = bar.getBoundingClientRect();
  let left = rect.left;
  let top = rect.bottom + 2;
  if (left + 440 > window.innerWidth) left = Math.max(10, window.innerWidth - 450);
  if (left < 10) left = 10;
  if (top + 320 > window.innerHeight) top = Math.max(10, rect.top - 320);

  menu.style.position = "fixed";
  menu.style.left = `${left}px`;
  menu.style.top = `${top}px`;
  menu.style.right = "auto";
  menu.style.zIndex = "2147483647";

  menu.addEventListener("click", stopEvent);
  menu.addEventListener("mousedown", stopEvent);

  const isChannelPage = location.hostname.includes("youtube.com") && /^\/(@[^/]+|channel\/[^/]+|c\/[^/]+|user\/[^/]+)(\/(shorts|videos|streams|playlists|featured))?\/?$/.test(location.pathname);
  let headerHtml = "";
  let batchTargetUrl = videoUrl;
  if (isChannelPage) {
    batchTargetUrl = location.href;
    const batchLabel = location.pathname.includes("/shorts")
      ? "Download all Shorts from this Channel"
      : (location.pathname.includes("/videos") ? "Download all Videos from this Channel" : "Download all from this Channel");
    headerHtml = `
      <div class="idm-menu-header-item" id="idm-menu-dl-all">
        <span>📋</span>
        <span>${batchLabel}</span>
      </div>
    `;
  } else if (isPlaylist || (videoUrl && videoUrl.includes("list="))) {
    headerHtml = `
      <div class="idm-menu-header-item" id="idm-menu-dl-all">
        <span>📋</span>
        <span>Download all (Playlist / Batch)</span>
      </div>
    `;
  }

  const folderDisplay = currentDownloadDir ? (currentDownloadDir.length > 35 ? "..." + currentDownloadDir.slice(-32) : currentDownloadDir) : "C:\\...\\Video";
  const folderHtml = `
    <div class="idm-menu-folder-item" id="idm-menu-change-folder" title="Click to choose custom download folder">
      <span>📁</span>
      <span class="idm-folder-path-text" id="idm-active-dir-label">Save to: ${folderDisplay}</span>
      <span class="idm-folder-btn-badge">Change</span>
    </div>
  `;

  const renderRows = (title, formats) => {
    return formats.map((fmt, idx) => `
      <div class="idm-menu-row" data-quality="${fmt.quality_tag}">
        <span class="idm-row-num">${idx + 1}.</span>
        <span class="idm-row-title" title="${title}">${title}</span>
        <span class="idm-row-quality">${fmt.label}</span>
        ${fmt.size ? `<span class="idm-row-size">(${fmt.size})</span>` : ""}
      </div>
    `).join("");
  };

  // Render initial menu with real video title in 0ms!
  menu.innerHTML = `
    ${folderHtml}
    ${headerHtml}
    <div class="idm-menu-list">
      ${renderRows(cleanTitle, defaultFormats)}
    </div>
  `;

  document.body.appendChild(menu);
  activePortalMenu = menu;

  const folderBtn = menu.querySelector("#idm-menu-change-folder");
  if (folderBtn) {
    folderBtn.addEventListener("click", async (ev) => {
      stopEvent(ev);
      showToast("📁 Opening folder selector on your screen...");
      try {
        const res = await fetch(`${SERVER_URL}/api/select-folder`, { method: "POST" });
        const data = await res.json();
        if (data && data.success && data.download_dir) {
          currentDownloadDir = data.download_dir;
          showToast(`✅ Saved to folder: "${data.download_dir}"`);
          const lbl = menu.querySelector("#idm-active-dir-label");
          const shortDir = currentDownloadDir.length > 35 ? "..." + currentDownloadDir.slice(-32) : currentDownloadDir;
          if (lbl) lbl.textContent = `Save to: ${shortDir}`;
        }
      } catch (e) {
        showToast("⚠️ Server offline!", true);
      }
    });
  }

  const attachRowListeners = (container, urlToUse, titleToUse) => {
    container.querySelectorAll(".idm-menu-row").forEach(row => {
      row.addEventListener("click", (ev) => {
        stopEvent(ev);
        const q = row.getAttribute("data-quality");
        closePortalMenu();
        triggerDownload(urlToUse, q, titleToUse);
      });
    });
  };

  attachRowListeners(menu, videoUrl, cleanTitle);

  const dlAll = menu.querySelector("#idm-menu-dl-all");
  if (dlAll) {
    dlAll.addEventListener("click", (ev) => {
      stopEvent(ev);
      closePortalMenu();
      openPlaylistModal(batchTargetUrl);
    });
  }

  // Fast format enrichment from cached server
  if (videoUrl && !videoUrl.includes("/results?")) {
    fetchVideoFormats(videoUrl).then(data => {
      if (data && data.formats && data.formats.length > 0 && activePortalMenu === menu) {
        const enrichedTitle = (data.title && data.title !== "Video" && !data.title.includes(" - YouTube")) ? data.title : cleanTitle;
        const listContainer = menu.querySelector(".idm-menu-list");
        if (listContainer) {
          listContainer.innerHTML = renderRows(enrichedTitle, data.formats);
          attachRowListeners(listContainer, videoUrl, enrichedTitle);
        }
      }
    });
  }
}

// ==========================================================
// Playlist Batch Modal
// ==========================================================
async function openPlaylistModal(playlistUrl) {
  showToast("🔍 Fetching playlist details...");
  try {
    const res = await fetch(`${SERVER_URL}/api/playlist-info`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ url: playlistUrl })
    });
    const data = await res.json();
    if (!data.success || !data.videos || data.videos.length === 0) {
      showToast(`❌ ${data.error || "No videos found in playlist"}`, true);
      return;
    }

    const items = data.videos;
    const overlay = document.createElement("div");
    overlay.className = "idm-modal-overlay";

    overlay.innerHTML = `
      <div class="idm-modal">
        <div class="idm-modal-header">
          <div class="idm-modal-title">
            <span>🎬</span>
            <span>${data.title || "Playlist"} (${items.length} items)</span>
          </div>
          <button class="idm-modal-close-btn">&times;</button>
        </div>
        <div class="idm-modal-toolbar">
          <label style="display:flex;align-items:center;gap:8px;cursor:pointer;">
            <input type="checkbox" id="idm-select-all" checked style="accent-color:#38bdf8;width:16px;height:16px;">
            <span>Select All / Deselect All</span>
          </label>
          <span id="idm-sel-count" style="color:#38bdf8;font-weight:700;">${items.length} selected</span>
        </div>
        <div class="idm-modal-items">
          ${items.map((item, idx) => `
            <div class="idm-modal-row">
              <input type="checkbox" class="idm-item-chk" data-idx="${idx}" checked style="accent-color:#38bdf8;width:17px;height:17px;">
              ${item.thumbnail ? `<img src="${item.thumbnail}" onerror="this.style.display='none'">` : ""}
              <div class="idm-modal-row-info">
                <div class="idm-modal-row-title">${item.title}</div>
                <div style="font-size:11px;color:#94a3b8;">${item.duration}</div>
              </div>
            </div>
          `).join("")}
        </div>
        <div class="idm-modal-footer">
          <button class="idm-btn-dl" id="idm-btn-start-batch">⬇️ Start Download (${items.length})</button>
        </div>
      </div>
    `;

    document.body.appendChild(overlay);

    const closeBtn = overlay.querySelector(".idm-modal-close-btn");
    const selectAll = overlay.querySelector("#idm-select-all");
    const checkBoxes = overlay.querySelectorAll(".idm-item-chk");
    const countSpan = overlay.querySelector("#idm-sel-count");
    const startBatchBtn = overlay.querySelector("#idm-btn-start-batch");

    const closeModal = () => overlay.remove();
    closeBtn.addEventListener("click", closeModal);
    overlay.addEventListener("click", (e) => { if (e.target === overlay) closeModal(); });

    const updateCounts = () => {
      const checked = Array.from(checkBoxes).filter(cb => cb.checked);
      countSpan.textContent = `${checked.length} selected`;
      startBatchBtn.textContent = `⬇️ Start Download (${checked.length})`;
      selectAll.checked = checked.length === checkBoxes.length;
    };

    selectAll.addEventListener("change", () => {
      checkBoxes.forEach(cb => cb.checked = selectAll.checked);
      updateCounts();
    });

    checkBoxes.forEach(cb => cb.addEventListener("change", updateCounts));

    startBatchBtn.addEventListener("click", async () => {
      const selectedUrls = [];
      checkBoxes.forEach(cb => {
        if (cb.checked) selectedUrls.push(items[parseInt(cb.dataset.idx, 10)].url);
      });
      if (selectedUrls.length === 0) return;
      closeModal();
      showToast(`🚀 Queuing ${selectedUrls.length} videos...`);
      try {
        await fetch(`${SERVER_URL}/api/download`, {
          method: "POST",
          headers: { "Content-Type": "application/json" },
          body: JSON.stringify({ urls: selectedUrls, quality: "best" })
        });
        showToast(`✅ ${selectedUrls.length} videos queued successfully!`);
      } catch (e) {
        showToast("⚠️ Could not reach server", true);
      }
    });
  } catch (e) {
    showToast("⚠️ Server offline!", true);
  }
}

// Initial initialization
getOrCreateMasterBar();
