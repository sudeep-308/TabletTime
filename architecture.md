# Overall System Architecture — TabletTime

**TabletTime** uses a role-separated, client–server, offline-first architecture designed to bridge **Caregivers (Source / Sender)** and **Elderly Patients (Destination / Receiver)**.

---

## High-Level Architecture

```mermaid
flowchart TD
    subgraph Client_Layer["Client Layer"]
        SRC["Source App (Caregiver / Sender)"]
        DST["Destination App (Elderly Patient / Receiver)"]
        LOCAL["Local Alarm Scheduler & SQLite Cache"]
        DST <--> LOCAL
    end

    subgraph Backend_Layer["Backend & Services Layer"]
        API["REST / Real-Time API Gateway"]
        AUTH["Auth & Role Pairing Service"]
        SCHED["Medication Schedule & Inventory Service"]
        ESC["Escalation & Device Health Worker"]
        NOTIFY["Push / SMS Notification Service"]
    end

    subgraph Data_Layer["Data & Storage Layer"]
        DB["PostgreSQL Database"]
        MEDIA["Object Storage (Pill Photos)"]
    end

    SRC <--> API
    DST <--> API
    API --> AUTH
    API --> SCHED
    AUTH --> DB
    SCHED --> DB
    SCHED --> MEDIA
    ESC --> DB
    ESC --> NOTIFY
    NOTIFY --> SRC
    NOTIFY --> DST
```

---

## Architectural Layers

1. **Client Layer**
   - **Source (Caregiver / Sender):** Full CRUD control over medications, schedules, pill photos, appointments, handoff notes, and adherence reporting.
   - **Destination (Elderly Patient / Receiver):** High-contrast, distraction-free UI backed by a local SQLite cache and OS-level alarm scheduler so reminders work even without internet access.
2. **Backend & Services Layer**
   - **API Gateway:** Routes authenticated REST requests and handles schedule delta sync and offline batch confirmation uploads.
   - **Auth & Role Pairing Service:** Issues JWT tokens and single-use, time-limited pairing codes linking Source accounts to Destination devices.
   - **Schedule & Inventory Service:** Manages medication definitions, decrements stock counts idempotently on dose confirmation, and detects low-stock thresholds.
   - **Escalation & Device Health Worker:** Monitors grace-period expirations (`MISSED` doses), low-battery reports, and offline heartbeats.
   - **Notification Service:** Sends push alerts (FCM/APNs) for escalations, refills, duplicate-dose warnings, and device health alerts.
3. **Data & Storage Layer**
   - **PostgreSQL:** Relational source of truth for users, links, schedules, dose logs, notes, and notifications.
   - **Object Storage:** Stores compressed pill and medicine-strip images referenced by URL.

---

For deeper details, see [docs/09_SYSTEM_ARCHITECTURE.md](./docs/09_SYSTEM_ARCHITECTURE.md).
