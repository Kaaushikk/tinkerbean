# Tinkerbean 🌱

A cozy local learning app for coding, computer systems, and system design, with an integrated AI/ML and data specialization. Make things, make mistakes, keep growing.

## Open it

Double-click **Start Tinkerbean.cmd**. The launcher starts the local database, prepares the Python sandbox, migrates the database, and opens **http://127.0.0.1:8741**.

Requirements: Python 3.12+, Node.js 22+, and Docker Desktop with a working Linux engine. Initial dependency and image downloads require internet. Once downloaded, built-in lessons, editor, Python execution, and saved progress work locally; ChatGPT needs internet.

First setup can take several minutes. Docker may need to be opened once by you to complete its own setup. The launcher generates an app-specific database password under `.local/`; this folder is ignored by Git. Do not delete it while retaining the database volume.

To rebuild after editing the interface: `python scripts/launch.py --rebuild` (stop the running backend first if backend code changed). No cloud resources, domain, or paid API key are created.

## What is implemented

- A responsive, original illustrated learning map with Bean, a little bean companion.
- Light, Dark, and Follow device appearance options in Settings → Appearance on both the website and Android companion. Choices persist separately on each device. Dark mode includes lessons, paths, settings, tutor surfaces, the Python editor on the website, and native Android system-bar surfaces.
- Four connected areas: Coding, Computer Systems, System Design, and AI/ML & Data. Continue Learning follows a single shared, prerequisite-aware sequence across them.
- A Today page recommending an available lesson, a spaced review when due, and an optional project step. Recommendations use explicit lesson prerequisites, not XP or an arbitrary daily limit.
- Ten reviewed beginner Python lessons: printing, variables, arithmetic, strings, input, conditionals, loops, lists, functions, and a plant-care mini-project.
- Two Computer Systems starters covering CPU/RAM/storage and programs/processes, with matching and sequencing activities.
- Two System Design starters covering requirements and interface/API/database responsibilities. Choices are checked on the server; written reflections are saved and compared with reference explanations, not automatically marked correct.
- Read → predict → write → run → check, with progressive hints and unlimited retries.
- Local Monaco editor; its worker and syntax assets are bundled, with no editor CDN.
- Server-side grading against test cases, prerequisite checks, and XP awarded once per lesson.
- PostgreSQL records of attempts, completion, hint use, later reviews, and local-calendar streaks. Reviews first become due after one day; repeated early submissions do not accelerate review credit.
- Progress dashboard, three earned achievements, and JSON export (including submitted code; excluding credentials).
- Documented ChatGPT plan sign-in, OS credential storage, identity verification, token refresh, model discovery, streamed tutor replies, and disconnect/revocation.
- No API-key billing fallback. ChatGPT plan allowance and any purchased-credit permission are managed in ChatGPT Settings.

There are 152 playable lessons (89 coding exercises and 63 matching, case-study, or reflection activities). The original 14 lesson IDs and prerequisites are retained. The current curriculum covers Python, DSA/interview patterns, SQL and data pipelines, operating systems, distributed systems, system design cases, mathematics, ML, deep learning, LLM internals, production AI, and small portfolio exercises. AI/ML and data topics unlock with their own prerequisites. The eight-week plan is a flexible study target, with unlimited practice and reviews.

Lessons include example traces, active predictions, progressive hints, and a shared step-by-step animated visual player. The “My doubt” option requests a generated visual trace through the connected ChatGPT plan on the laptop. It requires internet and account eligibility; built-in visual steps work without ChatGPT. Design reflections are advisory and human-assessed. Reviews revisit the same exercise; larger multi-file projects, full infrastructure labs and independent mock interview grading are future work.

The additive `0002` migration adds a nullable activity-response field while preserving existing Python lesson IDs, attempts, completion dates, XP, drafts, and reviews. Activity evidence is exported alongside code attempts. A migration test upgrades a database containing legacy records and checks they survive unchanged.

## Curriculum sources and study rhythm

The original Tinkerbean exercises use a combined, prerequisite-based roadmap informed by [Striver A2Z](https://takeuforward.org/prep-hub/strivers-a2z-dsa-sheet), [NeetCode](https://neetcode.io/roadmap), [Coding Interview University](https://github.com/jwasham/coding-interview-university), [Operating Systems: Three Easy Pieces](https://pages.cs.wisc.edu/~remzi/OSTEP/), [Deep-ML](https://www.deep-ml.com/), [Data Engineering Interview Guide](https://github.com/design-gurus/data-engineering-interview), [System Design Primer](https://github.com/donnemartin/system-design-primer), [Hello Interview](https://www.hellointerview.com/learn/system-design/in-a-hurry/introduction), and [AI System Design](https://github.com/amitshekhariitbhu/ai-system-design). Lessons are individually authored for Tinkerbean; these links provide further practice.

Use a daily rhythm of 45–60 minutes of visual explanation and tracing, 60–90 minutes of solving and building, and 15–30 minutes reviewing mistakes. The system does not enforce dates. For interview questions, clarify requirements, trace a small example, identify edge cases, compare naive and improved approaches, write code, analyze complexity, and optimize where appropriate. The next recommended lesson moves between subject areas automatically; individual unlocked lessons remain available through Paths.

The standard Python image runs pure-Python and SQLite exercises. NumPy, pandas, scikit-learn and CPU PyTorch labs request the isolated `tinkerbean-science:1` image, built by the launcher from `backend/Dockerfile.science`. If its dependencies cannot be downloaded, the rest of the course still works. The science sandbox keeps network disabled, read-only filesystems and resource limits.

## Connect your ChatGPT plan

Open Settings → **Continue with ChatGPT**. Your system browser opens OpenAI's own authorization page. Sign in yourself and review permission to use your ChatGPT plan. Eligible account access must be confirmed by a successful sign-in and tutor request; building this code does not establish that your particular account is eligible.

The connection uses the official local-app flow, not cookies, browser automation, or credentials from another application. OAuth state, PKCE, issuer, audience, expiration, signature, and nonce are checked. Tokens are encrypted locally with a key held in the OS credential store via `keyring`, never returned to the browser or included in progress exports. This accommodates Windows Credential Manager's small credential size limit. A non-secret client/host registration is stored under `.local/`.

Tinkerbean does not see your previous ChatGPT chats or memories. Bean receives the current lesson, the concepts completed, your code or activity work, and a short in-session conversation. Requests use `store: false`, stream responses, and send the necessary context explicitly. Only models offered by the connected account are selectable.

**Usage:** this consumes the Codex / ChatGPT Work allowance shared with other connected apps. In ChatGPT Settings → Usage, set an app limit and disable purchased-credit use if you want to avoid drawing on purchased credits. There is no automatic API-key fallback. When access is limited or offline, deterministic lessons and built-in hints remain available.

Documentation consulted:

- https://developers.openai.com/cookbook/articles/sign-in-with-chatgpt
- https://developers.openai.com/siwc/token-sharing-open-source/sign-in
- https://developers.openai.com/siwc/token-sharing-open-source/models-and-inference
- https://developers.openai.com/siwc/token-sharing-open-source/preview-limitations

## Android companion

**Tinkerbean Pocket** is a separate Android app alongside the computer version. The development APK is generated at `downloads/Tinkerbean-Pocket-0.1.0-debug.apk`. Transfer that file to your Android phone and open it to install; Android may ask you to allow installation from the app opening the file. This is a debug-signed sideload build, not a Play Store release.

The app bundles all 152 authored lessons. Reading, code-output predictions, systems/design matching activities, hints, next-step suggestions, one-day reviews, daily goals, and phone practice XP work without a running computer or an internet connection. Android stores progress through Capacitor Preferences (SharedPreferences). Backups use Android's share sheet; restore uses a JSON file picker and shows a confirmation before replacing phone progress. Export before uninstalling or changing phones. Automatic Android cloud backup is disabled.

Phone predictions earn practice credit separately from verified Python exercises. Completing a phone prediction unlocks subsequent phone reading; it does not mark a desktop coding lesson complete. Written reflections are saved for comparison with a reference explanation, not automatically scored. Recent history keeps 200 attempts; daily summaries preserve streaks and goals independently of that limit.

On Android, open the **Code** step after a prediction to write Python. Drafts stay on your phone, including offline. **Run code** and **Check my program** use the Python sandbox on your paired laptop over Wi-Fi. Passing a check updates both the website and the Android app. The visual player works offline; paired phones can request AI-generated visual steps through the laptop’s connected ChatGPT account.

To pair, put the laptop and Android phone on the same Wi-Fi. Open **Settings → Progress sync → Show pairing code** on the website, then **Settings → Sync with laptop → Scan pairing code** in the installed Android app. You can also paste the pairing code. If Windows Firewall prompts, allow Tinkerbean on the private network. Tinkerbean must be running on your laptop for sync to work. The phone checks for updates while open and has a **Sync now** button.

Sync merges successful records and practice days, keeps the latest successful practice time, and counts each activity completion once. The laptop remains the authority for Python completions. The separate Wi-Fi listener uses HTTPS with the identity in the pairing code. It exchanges completed activity answers and reflections, phone predictions, verified completion summaries, and practice days. Drafts and submitted Python code stay in their existing stores. Use **Disconnect phones** on the laptop to revoke its pairing code.

The native project uses Capacitor 8, React, and TypeScript, with `mobile/` as its own entry and `dist-mobile/` as its own build output. Lessons are exported from the existing Python curriculum by `scripts/export_mobile_catalog.py`. The desktop build remains in `dist/`.

Windows build steps (Node 22+, Python, internet for initial tool downloads):

```text
npm ci
python scripts/setup_android.py
npm run android:build
```

The setup script downloads checksum-verified Temurin JDK 21 and Google's Android command-line tools into the ignored `.local/android-tools/` directory, installs SDK 36/build tools, accepts standard SDK licenses, and writes project-local SDK configuration. It does not change the system Java installation or PATH. Gradle dependencies are cached locally. Keep the Android debug signing key if you want future debug APKs to update an existing installation; a different signing key requires uninstalling the old app, so export a backup first.

The APK declares Android 7+ (API 24), targets Android 16 (API 36), and is configured to require Android System WebView 117+ for the bundled JavaScript. An update-help page is bundled for older WebViews. Installation and six native checks have passed on the project's Android 16 emulator with WebView 133. Compatibility with a particular physical phone still needs real-device testing.

Development and checks:

```text
npm run mobile:dev
npm run build:mobile
npm run mobile:preview
npm run test:mobile
npm run test:mobile-ui
```

The preview is at `http://127.0.0.1:8751`. It uses browser local storage and downloads backups as files; the installed APK uses native Preferences and the share sheet. Browser preview is not an offline-installable PWA. Tests cover offline interactions after loading the preview, persistence, activity drafts, prerequisite gating, backup validation/restore, responsive layouts, and Android inset CSS. The APK bundles its initial page and all assets for offline launch.

Build references: [Capacitor environment setup](https://capacitorjs.com/docs/getting-started/environment-setup), [Android](https://capacitorjs.com/docs/android), and [Preferences](https://capacitorjs.com/docs/apis/preferences).

### Test the actual APK on your laptop

The Android Emulator runs a reusable Android 16 phone on Windows. Android Studio is not required for this setup. The virtual device, system image, and tools stay in the ignored `.local/android-tools/` folder; setup does not change Windows features or BIOS settings. Hardware acceleration through Windows Hypervisor Platform must be available. The first download is several GB, and the device uses about 3 GB RAM plus disk space for Android and its data.

```text
npm run android:emulator:setup
npm run android:dev
```

`android:dev` rebuilds the app, boots the virtual phone if necessary, installs the update with `adb install -r`, and opens Tinkerbean. It preserves the emulator's existing app progress. Reuse it after code changes instead of transferring APKs to a physical phone. To open the already-built APK, double-click **Run Android Test Phone.cmd** or run `npm run android:run`. Close the emulator's phone window when finished, or run `npm run android:stop` (also works for a headless device). The development APK is debug signed; keep the signing key for compatible updates.

The dedicated device is named `Tinkerbean_API_36`, on `emulator-5580`. Scripts verify its name before installing or testing, so connected physical phones and other virtual devices are not used. A headless option supports automation: `python scripts/run_android_emulator.py --headless`.

```text
npm run test:android-apk
npm run test:android-appearance
```

This smoke test connects Playwright to the installed debug APK's WebView over a local ADB port. It checks actual offline process startup in airplane mode, prediction/activity practice, the native Android Back button, native Preferences persistence after force-stop and an APK update, and native Filesystem/share-sheet backup export. It saves and restores the virtual device's original pocket progress and Wi-Fi/airplane-mode settings. A recovery copy of the original progress and test screenshots/report live in `.local/android-apk-test/`. These are development-device tests, not production analytics. Emulator testing complements occasional testing on a real phone for device-specific behavior.

Reference: [Android Emulator command-line documentation](https://developer.android.com/studio/run/emulator-commandline), [Windows hardware acceleration](https://developer.android.com/studio/run/emulator-acceleration), and [debugging Android WebViews](https://developer.chrome.com/docs/devtools/remote-debugging/webviews).

## Safe execution

Learner code runs only in disposable `python:3.12-alpine` Docker containers, never in the web process or in the host Python interpreter. Containers have no network, host-directory mounts, credentials, or Docker socket; they use a non-root user, read-only root filesystem, dropped capabilities, no-new-privileges, bounded temporary storage, memory/CPU/process limits, a wall-clock timeout, and bounded captured output. The app fails closed if Docker is unavailable.

Docker isolation is not a guarantee against every kernel/container escape. This is a personal, loopback-only application, not a public multi-tenant code-execution service. A public deployment needs a stronger execution boundary and a separate security review. Keep the app bound to `127.0.0.1`; do not expose its API or the Docker daemon remotely.

Local mutations require a custom header, browser origins are restricted, and host validation protects against DNS rebinding. Access logging is disabled so OAuth callback codes are not written to ordinary access logs.

## Development

Backend: Python + FastAPI + SQLAlchemy + Alembic + PostgreSQL.
Frontend: React + TypeScript + Vite + Tailwind + Monaco.

Prepare services with the launcher, then stop its backend and run `python -m uvicorn backend.main:app --host 127.0.0.1 --port 8741 --no-access-log` in the project venv with the generated `DATABASE_URL`. Run `npm run dev` in another terminal for the Vite development interface at http://127.0.0.1:5173.

Checks:

```text
npm run build
.venv\Scripts\python.exe -m pytest tests -q
npm run test:ui
```

Backend tests use an isolated temporary SQLite database to verify portable business rules without modifying personal progress. Actual app storage remains PostgreSQL. UI tests use a separate test service and test-only database. Container integration tests require Docker and the Python image.

## Backups

Use **My little wins → Export progress** for a readable JSON copy. For a complete restorable database backup, use `docker compose exec -T db pg_dump -U tinkerbean tinkerbean > tinkerbean-backup.sql` in PowerShell. The named `tinkerbean_progress` volume contains application data. Do not remove that volume unless you intend to erase progress. Keep database passwords, OS credentials, and progress exports private.
