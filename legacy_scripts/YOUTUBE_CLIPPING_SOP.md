# 🎬 Viral Shorts & Reels Production SOP (Standard Operating Procedure)

> **The Permanent Master Protocol for Ingesting YouTube Links, Extracting Complete Viral Concepts, Generating Native-Language Word Subtitles, and Automating Multi-Platform Publishing & YouTube Direct Uploads.**

---

## 📌 Table of Contents
1. [🎯 Core Workflow Principles (The Golden Rules)](#1-core-workflow-principles-the-golden-rules)
2. [🌐 Native Language Subtitling Protocol](#2-native-language-subtitling-protocol)
3. [📹 Visual & Audio Production Pipeline (9:16 Vertical)](#3-visual--audio-production-pipeline-916-vertical)
4. [📱 Multi-Platform Copywriting Standards](#4-multi-platform-copywriting-standards)
   - [A. Facebook / Instagram Reels Package](#a-facebook--instagram-reels-package)
   - [B. YouTube Shorts Package](#b-youtube-shorts-package)
5. [🚀 Automated YouTube Direct Upload & Scheduling Guide](#5-automated-youtube-direct-upload--scheduling-guide)
   - [Step 1: One-Time Google Cloud OAuth Setup](#step-1-one-time-google-cloud-oauth-setup)
   - [Step 2: Installing YouTube API Dependencies](#step-2-installing-youtube-api-dependencies)
   - [Step 3: Running the Automated Uploader Command](#step-3-running-the-automated-uploader-command)
6. [📋 Step-by-Step Execution Checklist for Every New Link](#6-step-by-step-execution-checklist-for-every-new-link)

---

## 1. 🎯 Core Workflow Principles (The Golden Rules)

Every time you paste a YouTube link, the pipeline strictly adheres to these five non-negotiable rules:

| # | Principle | Requirement |
| :-: | :--- | :--- |
| **1** | **Complete Concept Integrity** | Clips must **NEVER** cut off mid-thought or mid-sentence. Every clip must represent a standalone story arc: **Hook (0-5s) $\rightarrow$ Context/Tension (5-30s) $\rightarrow$ Punchline/Climax (30-55s)**. |
| **2** | **Native Language Fidelity** | Subtitles must **match the video's original spoken language** (e.g., Urdu in Nastaliq or clean Roman Urdu, Chinese in Simplified characters with pinyin/word highlights, Hindi in Devanagari or clean Hinglish, English in English). No accidental multi-language hallucinations. |
| **3** | **Rock-Solid Face Tracking** | Uses **MediaPipe BlazeFace** with a 45-pixel deadband lock. Zero shaking, zero vibration, and instant camera cut snapping. |
| **4** | **Dual Platform Optimization** | Generates tailored copy for both **Instagram/Facebook Reels** and **YouTube Shorts** (with SEO titles, hashtags, and playlists). |
| **5** | **Zero-Friction Direct Upload** | Ready-to-run automated CLI command to upload, tag, categorize, add to playlists, and schedule directly on YouTube. |

---

## 2. 🌐 Native Language Subtitling Protocol

Subtitles must strictly honor the speaker's original language and phonetic rhythm:

```
┌────────────────────────────────────────────────────────────────────────┐
│                   AUDIO-TO-NATIVE SUBTITLE MAPPING                     │
└────────────────────────────────────────────────────────────────────────┘

 [ Audio Input Language ]              [ Subtitle Target Script ]
  • Urdu Speech              ───►       اردو (Nastaliq) or Clean Roman Urdu
  • Mandarin / Chinese       ───►       简体中文 (Simplified Chinese) with Pinyin
  • Hindi Speech             ───►       Clean Hinglish (Latin) or Devanagari (हिन्दी)
  • English Speech           ───►       Clean English (All Caps with Yellow Pop)
  • Spanish / Arabic / etc.  ───►       Native Orthography with Acoustic Sync
```

### Key Subtitle Formatting Rules:
* **Chunking:** Maximum 2 to 3 words per screen. Large walls of text destroy viewer retention.
* **Active Word Glow:** The exact word being spoken lights up in **Bold Electric Yellow (`\c&H0000FFFF&`)** with a **14% zoom punch-in (`\fscx114\fscy114`)**.
* **Pause-Gap Clearance:** Any silence or breath gap $> 0.40\text{s}$ clears the subtitle immediately so text never sits frozen during dramatic pauses.

---

## 3. 📹 Visual & Audio Production Pipeline (9:16 Vertical)

1. **Resolution & Crop:** 1080×1920 (9:16 aspect ratio).
2. **Top Hook Banner:**
   * **Badge Bar (Top):** Red background with white category/speaker tag (e.g., `CYBER EXPERT WARNING` or `NANA PATEKAR CLIMAX`).
   * **Main Headline (Middle):** Translucent dark box with high-contrast Yellow headline and White sub-headline.
3. **Audio Treatment:**
   * Dialogue normalized to `-14 LUFS` for punchy speech clarity.
   * Cinematic ambient suspense drone mixed at `-22dB` to `-24dB` behind the voice for subconscious tension.

---

## 4. 📱 Multi-Platform Copywriting Standards

For every video clipped, the following metadata packages are generated:

### A. Facebook / Instagram Reels Package
* **Primary Hook Line:** 1 captivating question or bold statement.
* **Caption Body:** 2–3 short, high-curiosity sentences designed to trigger comments and debates.
* **Call-to-Action (CTA):** *"Follow for more daily insights | Save this for later!"*
* **Hashtag Matrix:** 8–12 hyper-targeted hashtags split into:
  * 3 Broad: `#reels #viral #trending`
  * 4 Niche: `#cybersecurity #techfraud #dataprivacy #hacked`
  * 3 Personality/Event: `#amitdubey #podcast #darkweb`

### B. YouTube Shorts Package
* **SEO Title (< 60 Chars):** High-CTR, curiosity-driven title with 1 emoji and `#Shorts` tag.
* **Description:**
  * First 2 lines: Search-intent summary.
  * Timestamps / Key takeaway points.
  * Original video credit link.
  * Keyword block and hashtags (`#Shorts #YouTubeShorts #Trending`).
* **Tags (Comma-separated):** 15–20 high search volume tags.
* **Playlist:** Dedicated themed playlist (e.g., `Cyber Crime & AI Scams`, `Bollywood Iconic Moments`).
* **Recommended Schedule Time:** Suggested prime posting window (e.g., `18:00 - 21:00 IST`).

---

## 5. 🚀 Automated YouTube Direct Upload & Scheduling Guide

Videos can be published or scheduled directly to your YouTube channel using the bundled **`youtube_uploader.py`** script.

### Step 1: One-Time Google Cloud OAuth Setup
1. Go to the [Google Cloud Console](https://console.cloud.google.com/).
2. Create a new project (e.g., `YouTube-Automator`).
3. In the sidebar, navigate to **APIs & Services** $\rightarrow$ **Library**.
4. Search for **YouTube Data API v3** and click **Enable**.
5. Navigate to **OAuth consent screen**:
   * User Type: **External**
   * Fill in App Name (e.g., `Shorts Uploader`) and your email.
   * Add test user: Add your personal Google account email.
6. Navigate to **Credentials** $\rightarrow$ **Create Credentials** $\rightarrow$ **OAuth client ID**:
   * Application type: **Desktop app**.
   * Click **Create**, then click **Download JSON**.
7. Rename the downloaded file to **`client_secrets.json`** and place it in this folder:
   ```
   c:\Users\rajan\Downloads\Clipping\client_secrets.json
   ```

### Step 2: Installing YouTube API Dependencies
Run this command once in CMD:
```cmd
pip install google-api-python-client google-auth-oauthlib google-auth-httplib2
```

### Step 3: Running the Automated Uploader Command
Whenever a Reel is generated, upload or schedule it with one command:

#### Option A: Publish Publicly Immediately
```cmd
python youtube_uploader.py --video "SBI_KYC_LEAK_REEL_FINAL.mp4" --title "Sirf Account Number Se Chori? 🚨 Amit Dubey Reveals #Shorts" --description "Amit Dubey explains how leaked bank account numbers lead to KYC account freeze scams on dark web. #Shorts #CyberSecurity" --tags "Shorts,CyberSecurity,AmitDubey,DarkWeb,SBI" --playlist "Cyber Crime & AI Scams" --privacy public
```

#### Option B: Schedule for Prime Time (Recommended)
Schedule the short to go live automatically at a specific date and time (ISO format `YYYY-MM-DDTHH:MM:SS`):
```cmd
python youtube_uploader.py --video "SBI_KYC_LEAK_REEL_FINAL.mp4" --title "Sirf Account Number Se Chori? 🚨 Amit Dubey #Shorts" --description "Full breakdown of dark web bank data leaks. #Shorts" --tags "Shorts,CyberSecurity,BankLeak" --playlist "Cyber Crime & AI Scams" --schedule "2026-11-25T18:30:00"
```

> **Note on First Run:** On your first upload, a browser tab will pop up asking you to grant permission. Once approved, it saves `youtube_token.json` locally. All future uploads will happen 100% silently in the background!

---

## 6. 📋 Step-by-Step Execution Checklist for Every New Link

Whenever you send a YouTube link:

- [ ] **1. Ingest Link:** Fetch metadata and auto-captions via `yt-dlp`.
- [ ] **2. Detect Audio Language:** Determine native speech tongue (Urdu, Chinese, Hindi, English, etc.).
- [ ] **3. Identify Golden Viral Arc:** Pinpoint the exact 40–55s segment containing a complete standalone concept (Hook $\rightarrow$ Context $\rightarrow$ Climax).
- [ ] **4. Build Subtitles:** Generate millisecond acoustic-aligned ASS captions in the **native spoken language** with yellow active word pop and pause clearance.
- [ ] **5. MediaPipe Face Tracking:** Lock camera framing with deadband anti-shake and instant cut snapping.
- [ ] **6. Render Final Reel:** Combine 9:16 crop, top hook banner, ducked suspense audio, and subtitles.
- [ ] **7. Generate Social Copy:** Provide ready-to-paste titles, captions, and hashtags for Instagram/Facebook & YouTube.
- [ ] **8. Run Upload Command:** Execute `youtube_uploader.py` to publish or schedule directly to YouTube.
