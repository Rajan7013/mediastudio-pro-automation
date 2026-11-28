// ==========================================================
// MediaStudio Pro - API Client
// ==========================================================

const API_BASE = window.location.origin;

const API = {
  // Status
  async getStatus() {
    const r = await fetch(`${API_BASE}/api/status`);
    return await r.json();
  },

  async getPlatformStatus() {
    const r = await fetch(`${API_BASE}/api/platforms/status`);
    return await r.json();
  },

  // Posts CRUD
  async getPosts(status = "all") {
    const r = await fetch(`${API_BASE}/api/posts?status=${encodeURIComponent(status)}`);
    return await r.json();
  },

  async getPost(id) {
    const r = await fetch(`${API_BASE}/api/posts/${id}`);
    return await r.json();
  },

  async createPost(data) {
    const r = await fetch(`${API_BASE}/api/posts`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(data)
    });
    return await r.json();
  },

  async updatePost(id, data) {
    const r = await fetch(`${API_BASE}/api/posts/${id}`, {
      method: "PUT",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(data)
    });
    return await r.json();
  },

  async deletePost(id) {
    const r = await fetch(`${API_BASE}/api/posts/${id}`, { method: "DELETE" });
    return await r.json();
  },

  async publishPostNow(id) {
    const r = await fetch(`${API_BASE}/api/posts/${id}/publish-now`, { method: "POST" });
    return await r.json();
  },

  async bulkCreatePosts(data) {
    const r = await fetch(`${API_BASE}/api/posts/bulk`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(data)
    });
    return await r.json();
  },

  // Media
  async getMediaLibrary(type = "all") {
    const r = await fetch(`${API_BASE}/api/media/library?type=${encodeURIComponent(type)}`);
    return await r.json();
  },

  async uploadMedia(file) {
    const formData = new FormData();
    formData.append("file", file);
    const r = await fetch(`${API_BASE}/api/media/upload`, {
      method: "POST",
      body: formData
    });
    return await r.json();
  },

  async extractFrame(videoPath, timeSec = 1.0) {
    const r = await fetch(`${API_BASE}/api/media/extract-frame`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ video_path: videoPath, timestamp_sec: timeSec })
    });
    return await r.json();
  },

  async getDownloadedMedia() {
    const r = await fetch(`${API_BASE}/api/media/downloaded`);
    return await r.json();
  },

  // Analytics
  async getAnalytics(period = "30D") {
    const r = await fetch(`${API_BASE}/api/analytics?period=${encodeURIComponent(period)}`);
    return await r.json();
  },

  // Notifications
  async getNotifications() {
    const r = await fetch(`${API_BASE}/api/notifications`);
    return await r.json();
  },

  async markNotificationsRead() {
    const r = await fetch(`${API_BASE}/api/notifications`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ action: "mark_read" })
    });
    return await r.json();
  },

  async clearNotifications() {
    const r = await fetch(`${API_BASE}/api/notifications`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ action: "clear" })
    });
    return await r.json();
  },

  // Settings
  async getSettings() {
    const r = await fetch(`${API_BASE}/api/settings`);
    return await r.json();
  },

  async saveSettings(data) {
    const r = await fetch(`${API_BASE}/api/settings`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(data)
    });
    return await r.json();
  }
};
