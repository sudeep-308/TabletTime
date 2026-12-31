# Technical System Design — TabletTime

This document outlines the technical design choices, core modules, reliability mechanisms, and security controls powering **TabletTime**.

---

## 1. Key Design Principles

- **Offline-First Patient Delivery:** Reminders on the **Destination (Receiver)** device must trigger reliably from local storage (`SQLite` + OS alarms), independent of network state.
- **Role Separation:** Administrative complexity lives strictly in the **Source (Sender)** interface; the Receiver sees only the next/active dose and emergency call action.
- **Idempotent Syncing:** Offline batch confirmations include unique client-generated IDs (`dose_log_id` / idempotency key) so retries never double-decrement pill stock or duplicate logs.
- **Safety by Default:** Built-in checks prevent accidental double-dosing (`FR-19`) and warn caregivers about low battery or prolonged offline status (`FR-22`).

---

## 2. Core Technical Modules

| Module | Responsibility | Key Edge Cases Handled |
| :--- | :--- | :--- |
| **Auth & Pairing Module** | JWT access/refresh tokens + single-use 15-min pairing codes | Expired code rejection, device revocation, multi-caregiver access |
| **Schedule Sync Module** | Delta sync (`?since=<ISO>`) from backend to Destination cache | Clock drift, paused medications, timezone consistency |
| **Alarm & TTS Engine** | Fires local full-screen visual/audio reminders and spoken prompts | App backgrounded, airplane mode, snooze rescheduling |
| **Adherence & Safety Engine** | Records `TAKEN` / `SNOOZED` / `MISSED`, duplicate-dose guard, stock decrement | Duplicate tap within same window, offline batch merge |
| **Escalation & Health Worker** | Checks missed grace periods, low stock, low battery, offline heartbeat | Avoiding duplicate alerts, routing to on-duty primary caregiver |
| **Reporting & Notes Module** | Daily/weekly/monthly adherence metrics, appointment tracking, handoff notes | Date-range filtering, shareable summary export |

---

## 3. Data Consistency & Synchronization Flow

1. **Source writes** go straight to PostgreSQL via the API and trigger a push notification telling the Destination device to pull delta updates.
2. **Destination confirmations** write immediately to local SQLite first (instant UI response `< 300 ms`), then sync to the backend when online.
3. **Conflict resolution** uses server timestamps and idempotent dose-event keys so late offline uploads never overwrite valid state incorrectly.

---

## 4. Security & Privacy Design

- **Transport & Storage:** HTTPS/TLS for all network calls; hashed passwords (`bcrypt`/`argon2`); encrypted secrets via environment variables.
- **Authorization:** Every endpoint enforces ownership checks against `caregiver_patient_links`.
- **Pairing Tokens:** Short TTL (`15 min`), single-use (`is_used = true` after redemption), and scoped strictly to one patient profile.

---

## 5. Scalability & Deployment Target

- **Web/API Option:** Deployable on **Vercel** (Next.js / REST API) + **Supabase** (PostgreSQL + Storage) + **Vercel Cron / Upstash QStash** for escalation jobs.
- **Mobile Option:** **Flutter / React Native** client consuming the same `/api/v1` contract for native offline alarms.

See [docs/11_TECHNOLOGY_STACK.md](./docs/11_TECHNOLOGY_STACK.md) and [docs/16_DEPLOYMENT_GUIDE.md](./docs/16_DEPLOYMENT_GUIDE.md) for deployment details.
