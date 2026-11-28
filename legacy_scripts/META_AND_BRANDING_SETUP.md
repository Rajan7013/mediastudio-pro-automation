# 🌐 Meta (Facebook & Instagram) API Setup & Channel Branding Blueprint

> **The Definitive Step-by-Step Guide for Generating Meta Graph API Tokens, Retrieving Page & Instagram Account IDs, Configuring Brand Assets, and Automating Multi-Platform Publishing.**

---

## 📑 Table of Contents
1. [🔑 Step-by-Step: Getting Facebook & Instagram Meta Tokens](#1--step-by-step-getting-facebook--instagram-meta-tokens)
   - [Phase 1: Meta Developer App Creation](#phase-1-meta-developer-app-creation)
   - [Phase 2: Connecting Instagram Creator Account to Facebook Page](#phase-2-connecting-instagram-creator-account-to-facebook-page)
   - [Phase 3: Generating the Permanent Page Access Token](#phase-3-generating-the-permanent-page-access-token)
   - [Phase 4: Finding Your Facebook Page ID & Instagram Account ID](#phase-4-finding-your-facebook-page-id--instagram-account-id)
   - [Phase 5: Saving Keys into `.env`](#phase-5-saving-keys-into-env)
2. [🎨 Brand Identity Blueprint: YouTube, Facebook & Instagram](#2--brand-identity-blueprint-youtube-facebook--instagram)
   - [Recommended Brand Names & Slogans](#recommended-brand-names--slogans)
   - [Visual Assets & Dimensions](#visual-assets--dimensions)
   - [Ready-to-Copy Channel Bios & About Sections](#ready-to-copy-channel-bios--about-sections)
3. [📂 High-Retention Playlist & Series Architecture](#3--high-retention-playlist--series-architecture)
4. [🚀 Multi-Platform Automated Publishing Guide](#4--multi-platform-automated-publishing-guide)
   - [The Multi-Publisher Engine (`multi_platform_publisher.py`)](#the-multi-publisher-engine-multi_platform_publisherpy)
   - [Single-Command Multi-Upload Examples](#single-command-multi-upload-examples)

---

## 1. 🔑 Step-by-Step: Getting Facebook & Instagram Meta Tokens

Meta's Graph API requires a **Page Access Token** to post Reels to your Facebook Page and Instagram Creator profile. Follow these exact steps to obtain permanent, non-expiring credentials:

---

### Phase 1: Meta Developer App Creation
1. Go to **[developers.facebook.com](https://developers.facebook.com/)** and log in with your Facebook account.
2. Click **My Apps** in the top-right corner, then click the green **Create App** button.
3. When asked *"What do you want your app to do?"*, select **Other** $\rightarrow$ click **Next**.
4. Select **Business** as the App Type $\rightarrow$ click **Next**.
5. Give your app a name (e.g., `Social Auto Publisher`) and enter your email.
6. Click **Create App** and complete the security check.

---

### Phase 2: Connecting Instagram Creator Account to Facebook Page
> **Crucial Rule:** The Meta Graph API can only publish to Instagram accounts that are set as **Professional (Business or Creator)** and linked to a **Facebook Page**.

1. Open your Instagram Mobile App $\rightarrow$ Go to **Settings** $\rightarrow$ **Account Type and Tools** $\rightarrow$ **Switch to Professional Account (Creator)**.
2. In Instagram Settings, go to **Business / Creator** $\rightarrow$ **Connect or Create a Facebook Page**.
3. Select or create your official Facebook Page (e.g., `MindPulse Media`).

---

### Phase 3: Generating the Permanent Page Access Token
1. In Meta Developer Console, go to **[Graph API Explorer](https://developers.facebook.com/tools/explorer/)**.
2. In the top-right corner, under **Meta App**, make sure your app (`Social Auto Publisher`) is selected.
3. Under **User or Page**, select **User Token**.
4. In the **Permissions** panel on the right, add these **5 required scopes**:
   * `pages_show_list`
   * `pages_read_engagement`
   * `pages_manage_posts`
   * `instagram_basic`
   * `instagram_content_publish`
5. Click the blue **Generate Access Token** button.
6. A Facebook pop-up will appear. Select your Facebook Page and your Instagram Account, grant all permissions, and click **Done**.

#### ⚡ Converting to a Permanent (Never-Expiring) Page Token:
By default, the token lasts only 1 hour. To make it permanent:
1. In Graph API Explorer, paste this into the query box and click **Submit**:
   ```http
   GET /me/accounts?fields=id,name,access_token,instagram_business_account
   ```
2. In the JSON response, you will see your Facebook Page:
   ```json
   {
     "data": [
       {
         "id": "123456789012345",
         "name": "MindPulse Media",
         "access_token": "EAAXxXxXx...",
         "instagram_business_account": {
           "id": "987654321098765"
         }
       }
     ]
   }
   ```
3. The `access_token` listed here inside `/me/accounts` is your **Long-Lived Page Access Token**! It does **NOT expire** unless you change your Facebook password.

---

### Phase 4: Finding Your Facebook Page ID & Instagram Account ID
From the JSON response above:
* **Facebook Page ID:** The `"id"` field under your page name (e.g., `123456789012345`).
* **Instagram Account ID:** The `"id"` field inside `"instagram_business_account"` (e.g., `987654321098765`).

---

### Phase 5: Saving Keys into `.env`
Open your local `c:\Users\rajan\Downloads\Clipping\.env` file and fill in your values:

```env
# 4. Meta (Facebook & Instagram) Graph API
FACEBOOK_PAGE_ID=123456789012345
FACEBOOK_PAGE_ACCESS_TOKEN=EAAXxXxXx...Your_Long_Lived_Page_Token...
INSTAGRAM_ACCOUNT_ID=987654321098765
```

> **Security Guarantee:** The code strictly pulls these values using `os.getenv()`. Your keys are never hardcoded or pushed to public repositories.

---

## 2. 🎨 Brand Identity Blueprint: YouTube, Facebook & Instagram

To maximize algorithmic authority and viewer retention, maintain consistent visual and conceptual branding across all three platforms:

### Recommended Brand Concepts

| Brand Name | Slogan / Tagline | Tone & Theme |
| :--- | :--- | :--- |
| **MindPulse Media** *(#1 Recommended)* | *The Smartest 60 Seconds on the Internet.* | Tech, AI breakthroughs, cyber security, investigative insights, high curiosity. |
| **Cortex Clips** | *Real Experts. Unfiltered Truths.* | Deep-dive podcast highlights, intellectual debates, psychology, cognitive warfare. |
| **Apex Reels** | *High-Octane Cinema & Knowledge.* | Movie monologues, drama climaxes, cultural history, cinema masterclasses. |

---

### Visual Assets & Dimensions

```
┌────────────────────────────────────────────────────────────────────────┐
│                        BRAND ASSET PALETTE                             │
├────────────────────────────────────────────────────────────────────────┤
│  • Primary Background:   Midnight Charcoal (#0B0F17)                   │
│  • Accent Neon Color:    Electric Amber / Gold (#F59E0B)               │
│  • High-Alert Badge:     Crimson Warning (#EF4444)                     │
│  • Clean Typography:     Montserrat Extra Bold / Arial Black           │
└────────────────────────────────────────────────────────────────────────┘
```

1. **Profile Avatar (Logo):**
   * **Size:** 800×800 pixels (Circle crop safe).
   * **Design:** Bold stylized glowing lettermark (e.g., **"MP"** or a glowing neural pulse node) on a matte black textured background.
2. **YouTube Channel Banner:**
   * **Size:** 2560×1440 pixels (Safe zone for mobile: center 1546×423).
   * **Text on Banner:** `MINDPULSE | NEW CLIPS EVERY DAY AT 6 PM`
3. **Facebook Page Cover:**
   * **Size:** 820×312 pixels.
   * **Text on Cover:** `AI Insights • Cyber Truths • Legendary Cinema Clips`

---

### Ready-to-Copy Channel Bios & About Sections

#### 🔴 YouTube Channel Description (About Tab):
```text
Welcome to MindPulse! 🚀

We bring you the most high-impact, mind-expanding clips from the world's greatest thinkers, cyber crime investigators, tech innovators, and legendary cinema masterminds.

⚡ 60-second deep dives into AI, Dark Web, Cognitive Warfare & Iconic Cinema.
🔔 New Shorts released daily at 6:00 PM IST!

Subscribe and elevate your perspective in under 60 seconds.
```

#### 📸 Instagram Creator Bio:
```text
MindPulse 🧠 | Daily Viral Truths
🎙️ AI Secrets • Cyber Security • Cinema Climax
⚡ The smartest 60 seconds on your feed
👇 Watch daily shorts & deep dives!
[Link to your YouTube Channel / Linktree]
```

#### 🔵 Facebook Page "About" Section:
```text
MindPulse delivers curated high-retention video stories, expert interviews, cyber investigations, and legendary cinema monologues. Follow for daily viral reels and unfiltered insights!
```

---

## 3. 📂 High-Retention Playlist & Series Architecture

Algorithms reward channels whose viewers binge watch multiple clips in sequence. Group your clips into these **4 master series playlists** across YouTube and Facebook:

| Series Playlist Name | Content Theme | Example Included Clips |
| :--- | :--- | :--- |
| **1. Cyber Crime & Dark Web Truths** | Digital safety, phone hacking, dark web leaks, OTP fraud. | *Amit Dubey SBI Leak*, *WhatsApp APK Scams*, *Reels Brainwashing*. |
| **2. AI Agents & The Digital Future** | Autonomous agents, zero-day exploits, future tech warfare. | *How AI Agents Hack Banks*, *ChatGPT Privacy Risks*. |
| **3. Legendary Cinema Masterpieces** | Iconic monologues, dramatic movie climaxes, dialogue delivery. | *Nana Patekar Wajood Climax*, *Bollywood Dialogue Gems*. |
| **4. Cognitive Warfare & Psychology** | Attention span manipulation, algorithm psychology, media bias. | *How Reels Hijack Your Dopamine*, *Cognitive Bias Exposed*. |

---

## 4. 🚀 Multi-Platform Automated Publishing Guide

You now have a unified Python publisher: **`multi_platform_publisher.py`**. It reads credentials directly from `.env` and automatically publishes to **YouTube Shorts**, **Facebook Page Reels**, and **Instagram Reels**.

### Command Syntax & Examples

#### Example 1: Publish to ALL Platforms Simultaneously
```cmd
cd c:\Users\rajan\Downloads\Clipping
python multi_platform_publisher.py --video "SBI_KYC_LEAK_REEL_FINAL.mp4" --title "Sirf Account Number Se Chori? 🚨 Amit Dubey Reveals #Shorts" --caption "Amit Dubey reveals how leaked bank account numbers lead to fake KYC account freeze scams on dark web. Follow for more! #Shorts #CyberSecurity #SBI #AmitDubey" --playlist "Cyber Crime & Dark Web Truths" --platforms all
```

#### Example 2: Publish Only to YouTube (Scheduled for 6:30 PM)
```cmd
python multi_platform_publisher.py --video "WAJOOD_NANA_PATEKAR_REEL_FINAL.mp4" --title "Kaun Hoon Main? 🔥 Nana Patekar Wajood Climax #Shorts" --caption "Nana Patekar's iconic monologue from Wajood. #NanaPatekar #Bollywood #Shorts" --playlist "Legendary Cinema Masterpieces" --schedule "2026-11-25T18:30:00" --platforms youtube
```

#### Example 3: Publish Only to Facebook Page Reels
```cmd
python multi_platform_publisher.py --video "VIRAL_REEL_FINAL.mp4" --title "Stop Scrolling! Reels Brainwash Warning 🚨" --caption "How algorithms hijack your mindset without you knowing. #Reels #AI #Viral" --platforms facebook
```

---

### 🛡️ Credential Hygiene Checklist
- [x] `client_secret_youtube.json` saved in project directory.
- [x] `GEMINI_API_KEY` active in `.env`.
- [x] `GROQ_API_KEY` active in `.env`.
- [ ] Paste `FACEBOOK_PAGE_ID` into `.env`.
- [ ] Paste `FACEBOOK_PAGE_ACCESS_TOKEN` into `.env`.
- [ ] Paste `INSTAGRAM_ACCOUNT_ID` into `.env`.
- [x] Zero keys hardcoded in any script.
