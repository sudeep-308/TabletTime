# 11. Technology Stack

## Overview

**TabletTime** requires a reliable, cross-platform mobile experience for both elderly patients (**Destination**) and caregivers (**Source**), paired with a real-time backend, local offline storage, and dependable notification delivery.

---

## Recommended Stack

| Layer | Technology | Purpose |
| :--- | :--- | :--- |
| **Mobile App (Source & Destination)** | **Flutter** (or React Native) | Single codebase for Android and iOS with responsive, high-contrast UI components |
| **Local Offline Storage** | **SQLite** (via `sqflite` / Drift) | Stores synced medication schedules and offline dose confirmations on the patient's device |
| **Local Alarms & TTS** | **Local Notifications + Text-to-Speech** | Triggers reliable offline alarms and spoken medication reminders |
| **Backend API** | **Node.js (Express / NestJS)** or **Python (FastAPI)** | RESTful APIs for authentication, pairing, schedule CRUD, inventory, and adherence logs |
| **Primary Database** | **PostgreSQL** | Relational storage for users, caregiver–patient links, schedules, and dose history |
| **Media / Object Storage** | **AWS S3 / Firebase Storage / Cloudinary** | Stores compressed pill and medicine strip photos |
| **Push Notifications** | **Firebase Cloud Messaging (FCM) & APNs** | Real-time schedule sync alerts, missed-dose escalations, and refill notifications |
| **Background Worker** | **BullMQ (Redis)** or **Cron Worker** | Monitors grace periods and dispatches missed-dose escalation alerts |
| **Version Control & CI/CD** | **Git, GitHub, GitHub Actions** | Source control, automated linting/testing, and build pipelines |

---

## Key Technical Rationale

1. **Offline-First Patient Reliability:** Elderly patients cannot afford missed alarms due to poor Wi-Fi or mobile data drops. Using **SQLite + OS-level local notifications** guarantees reminders fire on time even without internet access.
2. **Relational Data Integrity:** **PostgreSQL** enforces strict relationships between caregivers, patients, medications, schedules, and timestamped dose logs.
3. **Low-Latency Escalation:** A lightweight background job queue checks unconfirmed doses as soon as their grace period expires and dispatches push notifications immediately.
4. **Cross-Platform Reach:** **Flutter** allows consistent large-text, high-contrast layouts across affordable Android devices (common among elderly users) and iOS devices (common among family caregivers).
