# Database Schema — TabletTime

**TabletTime** uses a relational PostgreSQL schema supporting multi-caregiver coordination, offline-safe dose tracking, safety guards, appointments, and device health alerts.

---

## Entity-Relationship Diagram

```mermaid
erDiagram
    USERS ||--o{ CAREGIVER_PATIENT_LINKS : "participates in"
    USERS ||--o{ PAIRING_CODES : "generates"
    USERS ||--o{ MEDICATIONS : "assigned to"
    USERS ||--o{ HANDOFF_NOTES : "writes"
    USERS ||--o{ APPOINTMENTS : "tracks"
    USERS ||--o{ NOTIFICATIONS : "receives"
    MEDICATIONS ||--o{ MEDICATION_SCHEDULES : "has"
    MEDICATIONS ||--o{ DOSE_LOGS : "tracks"
    MEDICATION_SCHEDULES ||--o{ DOSE_LOGS : "triggers"

    USERS {
        uuid id PK
        string full_name
        string phone_or_email UK
        string password_hash
        enum role "SOURCE | DESTINATION"
        string language_pref
        int battery_level
        timestamp last_seen_at
        timestamp created_at
    }

    CAREGIVER_PATIENT_LINKS {
        uuid id PK
        uuid caregiver_id FK
        uuid patient_id FK
        boolean is_primary
        boolean is_on_duty
        timestamp linked_at
    }

    PAIRING_CODES {
        uuid id PK
        uuid caregiver_id FK
        uuid patient_id FK
        string code UK
        timestamp expires_at
        boolean is_used
    }

    MEDICATIONS {
        uuid id PK
        uuid patient_id FK
        string name
        string dosage
        string meal_instruction
        string photo_url
        int stock_count
        int low_stock_threshold
        boolean is_paused
        timestamp created_at
    }

    MEDICATION_SCHEDULES {
        uuid id PK
        uuid medication_id FK
        time reminder_time
        string days_of_week
        int snooze_minutes
        int grace_minutes
        boolean is_active
    }

    DOSE_LOGS {
        uuid id PK
        uuid schedule_id FK
        uuid medication_id FK
        string idempotency_key UK
        timestamp scheduled_at
        enum status "PENDING | TAKEN | SNOOZED | MISSED"
        timestamp action_at
        boolean duplicate_override
        boolean synced_from_offline
    }

    HANDOFF_NOTES {
        uuid id PK
        uuid patient_id FK
        uuid author_id FK
        text note
        timestamp created_at
    }

    APPOINTMENTS {
        uuid id PK
        uuid patient_id FK
        string title
        string doctor_name
        timestamp appointment_at
        date prescription_expiry
        text notes
    }

    NOTIFICATIONS {
        uuid id PK
        uuid user_id FK
        enum type "MISSED_DOSE | REFILL | DUPLICATE_DOSE | DEVICE_HEALTH | APPOINTMENT | SYSTEM"
        string title
        string body
        boolean is_read
        timestamp sent_at
    }
```

---

## Core Tables Reference

| Table | Purpose |
| :--- | :--- |
| `USERS` | Stores Sender (`SOURCE`) and Receiver (`DESTINATION`) accounts plus device health fields (`battery_level`, `last_seen_at`) |
| `CAREGIVER_PATIENT_LINKS` | Many-to-many link supporting multiple caregivers and an `is_on_duty` primary contact |
| `PAIRING_CODES` | Short-lived, single-use codes used to pair a Receiver device safely |
| `MEDICATIONS` | Medicine metadata, pill photo URL, pause state, and inventory counts |
| `MEDICATION_SCHEDULES` | Recurring daily/weekly times, snooze duration, and grace period |
| `DOSE_LOGS` | Timestamped adherence records with `idempotency_key` for safe offline sync and `duplicate_override` flag |
| `HANDOFF_NOTES` | Shared caregiver shift and observation notes |
| `APPOINTMENTS` | Doctor check-ups and prescription renewal dates |
| `NOTIFICATIONS` | Audit log for escalation, refill, safety, appointment, and device-health alerts |

---

For the original design doc, see [docs/12_DATABASE_DESIGN.md](./docs/12_DATABASE_DESIGN.md).
