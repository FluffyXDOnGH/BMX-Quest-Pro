# <img src="assets/icon.png" width="38" align="absmiddle" /> BMX Quest Pro

**A modern, bilingual (Arabic & English with full RTL/LTR support) desktop application built with PySide6 for exploring and automating Discord Quests, Gateway Game Presence, HypeSquad, and Proxy routing.**

**[Latest Release (v2.7.4)](https://github.com/bo7med-x/BMX-Quest-Pro/releases)** • **Languages:** Arabic & English • **Python:** 3.10+ • **UI:** PySide6 • **Platform:** Windows • **[License](LICENSE)**

![BMX Quest Pro Preview](preview.png)

---

> [!WARNING]
> **Educational & Research Purposes Only**
>
> **BMX Quest Pro** is provided strictly for **educational and research purposes** (such as studying PySide6 glassmorphic UI design, asynchronous HTTP/Gateway networking, and local Fernet encryption).
>
> **Account Risk Notice:** Automating actions on Discord or using third-party tools outside the official client is against Discord's Terms of Service. While account restrictions or flags are **rare**, they are **possible** depending on usage patterns, rate limits, or account standing. Use this project responsibly and at your own risk.

> [!CAUTION]
> **Orbs Accumulation & Quest Ban Advisory**
>
> There has been **one isolated report** of a user receiving a warning for a potential **1-year Discord Quests ban** after their account exceeded **60,000 Orbs**, which triggered automated suspicion.
>
> **Recommendation:** Avoid hoarding large amounts of Orbs. If you choose to use this tool, spend your Orbs regularly before reaching high numbers—ideally keeping your balance **under 20,000 Orbs**—to reduce the risk of flagging your account.

---

## Application Sections

### 0. Account Manager & Token Gate
- **Multi-Account Support:** Add, switch between, and manage multiple Discord accounts from a clean card-based launcher.
- **Token Extraction & Verification:** Supports pasting a token directly or extracting tokens locally, then verifying account details against Discord's API.
- **Encrypted Local Storage:** Account tokens are encrypted locally using **Fernet** (`cryptography`) and stored in an SQLite database (`bmx.db` paired with a local `.encryption_key`).

### 1. Dashboard
- **Account Overview:** Displays your Discord avatar, username, User ID, and account/Nitro status at a glance.
- **Orbs & Quest Metrics:** Summarizes your current Discord Orbs balance and quest completion statistics with quick refresh controls.

### 2. Quests
- **Automated Quest Runner:** Automatically enrolls in and progresses eligible Discord Quests, including:
  - **Video Quests** (simulated video watch progress)
  - **Play / Stream Quests** (automated game/activity heartbeat)
  - **Activity / Achievement Quests**
- **Quest Library & Filtering:** Search quests by name or game title and filter by type (`All`, `Video`, `Play`, `Achievements`) or status (`Ready`, `Completed`, `Expired`).
- **Batch Execution & Logs:** Select individual or all available quests, monitor overall progress, inspect a live activity log, and review past runs in the History dialog.
- **Rate-Limit Protection:** Built-in cooldown and rate-limit guard to reduce rapid API bursts.
- **Anti-Ban Pacing (on by default):** Waits ~1 minute between starting quests and keeps quest completions ~5 minutes apart (applies across video, play and achievement quests and across separate runs), with a live countdown in the run log. Can be turned off in **Settings → Anti-ban protection**, but only after confirming a risk warning.
- **Orbs Pre-Flight Check:** Before a run starts, the account's Orbs balance is read from Discord. At **20,000 Orbs or more** you get a prominent warning recommending you spend/redeem Orbs first; you can cancel or explicitly accept the risk and continue. If the balance can't be read, the run is not blocked and a notice is shown.

### 3. HypeSquad
- **House Switcher:** Instantly switch your Discord HypeSquad house between **Bravery**, **Brilliance**, and **Balance**, or leave your current house with one click.

### 4. Fake Game (PC)
- **PC Game Presence Simulator:** Connects to Discord's WebSocket Gateway (`wss://gateway.discord.gg`) to simulate playing any game from Discord's detectable applications list, complete with live elapsed timer controls.

### 5. Fake Game (PlayStation)
- **Console Presence Simulator:** Simulates PlayStation game activity on your Discord profile using the same detectable catalog and Gateway presence engine.

### 5b. Fake Game (Xbox)
- **Console Presence Simulator:** Simulates Xbox game activity ("Playing X on Xbox") on your Discord profile using the same detectable catalog and Gateway presence engine.

### 5c. Extra Features
- **Presence Lab:** Appear as Desktop / iPhone / Android, pick your status, and set a custom activity (Playing, Streaming, Listening, Watching, Competing, or a custom status) with details, link and elapsed timer.

### 6. Proxies
- **Proxy Manager:** Add, import, enable/disable, and organize proxies with support for standard formats (`host:port`, `user:pass@host:port`, `host:port:user:pass`, and `http://` / `socks4://` / `socks5://`).
- **Health Checks:** Test proxy connectivity and latency against Discord endpoints before routing account traffic through them.

### 7. Settings
- **Full Arabic & English Support:** Switch seamlessly between **Arabic (RTL)** and **English (LTR)** at any time from the Settings page or startup gate.
- **Anti-Ban Protection:** Toggle the mandatory quest delays. Disabling them requires explicit confirmation that you accept the increased ban risk.
- **Themes & Visuals:** Choose from multiple dark glassmorphic backgrounds (`Abyss`, `Aurora`, `Dusk`, `Ember`, `Emerald`, `Graphite`, `Nebula`, `Obsidian`, `Ocean`, `Royal`, `Twilight`), plus sound effects and startup audio toggles.
- **System & Integrations:** Toggle Windows autostart, Discord Rich Presence (`pypresence`), and check for app updates.

### 8. About
- **Developer & Links:** Displays the current app version (`v2.7.4`), creator info (`BO7MEDX`), and direct links to official social channels.

---

## Auto-Updates (GitHub Releases)

BMX Quest Pro includes a built-in auto-updater (`core/updater.py`) configured to pull updates directly from this repository:

- **Update Endpoint:** `https://api.github.com/repos/bo7med-x/BMX-Quest-Pro/releases/latest`
- **How Releases Work:** Whenever a new non-draft, non-prerelease GitHub Release tagged `v<version>` (e.g. `v2.7.5`) is published with a Windows installer asset (`BMX_Setup_<version>.exe`), the app automatically detects it, verifies the SHA-256 checksum, downloads the installer, and updates in place while preserving your local database and settings.

---

## Running from Source

1. **Clone the repository:**
   ```bash
   git clone https://github.com/bo7med-x/BMX-Quest-Pro.git
   cd BMX-Quest-Pro
   ```

2. **Install dependencies (Python 3.10+):**
   ```bash
   pip install -r requirements.txt
   ```

3. **Launch the application:**
   ```bash
   python main.py
   ```

To build a standalone executable and Windows installer, run `build.bat` and compile `BMX_Setup.iss` with Inno Setup.

---

## License & Attribution

This project is open-source under the **[MIT License](LICENSE)**.

- You are free to **use, modify, redistribute, and rename** the application.
- **Attribution Requirement:** You **must not remove or obscure** the original author credit (**BO7MEDX**) or the copyright/license notices from the source code or any distributed/derivative builds.

---

## Contact & Support

For more information, questions, or feedback, feel free to reach out on Discord:

- **Discord:** `bo7medx`
- **GitHub:** [bo7med-x/BMX-Quest-Pro](https://github.com/bo7med-x/BMX-Quest-Pro)
