// MediaGrabber Pro - Background Service Worker
// Automatically syncs authenticated YouTube & Facebook cookies to local companion server
const SERVER_URL = "http://127.0.0.1:8765";

function formatNetscapeCookies(cookies) {
  let lines = ["# Netscape HTTP Cookie File", "# https://curl.haxx.se/rfc/cookie_spec.html", ""];
  cookies.forEach(c => {
    const domain = c.domain.startsWith(".") ? c.domain : "." + c.domain;
    const flag = domain.startsWith(".") ? "TRUE" : "FALSE";
    const path = c.path || "/";
    const secure = c.secure ? "TRUE" : "FALSE";
    const expiry = Math.floor(c.expirationDate || (Date.now() / 1000 + 86400 * 365));
    lines.push(`${domain}\t${flag}\t${path}\t${secure}\t${expiry}\t${c.name}\t${c.value}`);
  });
  return lines.join("\n");
}

async function syncCookies() {
  try {
    const ytCookies = await chrome.cookies.getAll({ domain: "youtube.com" });
    const fbCookies = await chrome.cookies.getAll({ domain: "facebook.com" });
    const allCookies = [...(ytCookies || []), ...(fbCookies || [])];
    if (allCookies.length > 0) {
      const netscapeText = formatNetscapeCookies(allCookies);
      await fetch(`${SERVER_URL}/api/sync-cookies`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ cookies: netscapeText })
      });
      console.log("[MediaGrabber] Synced", allCookies.length, "cookies with server");
    }
  } catch (e) {
    console.warn("[MediaGrabber] Failed to sync cookies:", e);
  }
}

// Sync on extension install/update & startup
chrome.runtime.onInstalled.addListener(() => syncCookies());
chrome.runtime.onStartup.addListener(() => syncCookies());

// Sync when user visits YouTube or Facebook
chrome.tabs.onUpdated.addListener((tabId, changeInfo, tab) => {
  if (changeInfo.status === "complete" && tab.url && (tab.url.includes("youtube.com") || tab.url.includes("facebook.com"))) {
    syncCookies();
  }
});

// Sync on demand from popup or content script
chrome.runtime.onMessage.addListener((msg, sender, sendResponse) => {
  if (msg.action === "sync_cookies") {
    syncCookies().then(() => sendResponse({ success: true }));
    return true;
  }
});
