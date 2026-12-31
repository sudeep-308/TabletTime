# Sender-to-Receiver Workflow — TabletTime

This document describes the complete **Sender (Caregiver / Source) → Receiver (Elderly Patient / Destination)** workflow across onboarding, scheduling, reminder delivery, escalation, and safety alerts.

---

## Sequence Diagram

```mermaid
sequenceDiagram
    participant S as Sender (Caregiver / Source)
    participant B as TabletTime Backend
    participant R as Receiver (Patient / Destination)

    Note over S,R: 1. Pairing
    S->>B: Create patient profile & generate pairing code
    B-->>S: One-time pairing code / QR
    R->>B: Submit pairing code
    B-->>R: Scoped device token + initial schedule

    Note over S,R: 2. Remote Scheduling
    S->>B: Add / update medicine, timing, stock & pill photo
    B-->>R: Push delta sync to local SQLite cache

    Note over R: 3. Scheduled Reminder
    R->>R: Trigger local visual + audio/voice reminder

    alt Receiver taps "TAKEN"
        R->>B: Confirm dose (or queue offline & sync later)
        B->>B: Log TAKEN + decrement stock count
        B-->>S: Live status update ("TAKEN")
    else Receiver taps "SNOOZE"
        R->>R: Reschedule local alarm (+snooze_minutes)
        R->>B: Log SNOOZED
        B-->>S: Live status update ("SNOOZED")
    else Taps "TAKEN" again too soon
        R->>R: Duplicate-Dose Safety Guard warning
        B-->>S: Notify caregiver if overridden
    else No response past grace period
        B->>B: Mark dose MISSED
        B-->>S: Send escalation alert to on-duty caregiver
    end
```

---

## Step-by-Step Workflow

1. **Pairing:** Sender creates a patient profile and shares a short-lived pairing code/QR. Receiver enters or scans it once to lock into the simplified patient view.
2. **Schedule Delivery:** Sender adds or edits medications, dosages, meal timings, pill photos, and stock counts. Updates automatically sync to the Receiver's local cache.
3. **Reminder Trigger:** At the scheduled time, the Receiver sees a full-screen, high-contrast reminder with pill photo and audio/voice prompt.
4. **Confirmation & Feedback:**
   - **Taken:** Logged immediately (offline-safe), stock decremented by `1`, and pushed back to the Sender's dashboard.
   - **Snooze:** Reschedules the local alarm for the configured snooze interval and notifies the Sender.
   - **Duplicate Guard:** Warns the Receiver if already confirmed within the same window.
5. **Escalation & Monitoring:**
   - **Missed Dose:** Past `grace_minutes`, the dose becomes `MISSED` and notifies the on-duty Sender.
   - **Refill Alert:** Low stock triggers a refill reminder to the Sender.
   - **Device Health:** Low battery or extended offline status notifies the Sender.
   - **Handoff Notes:** Multiple Senders can share shift notes and track upcoming doctor appointments.

---

For additional context, see [docs/10_APPLICATION_WORKFLOW.md](./docs/10_APPLICATION_WORKFLOW.md).
