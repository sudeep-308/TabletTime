# 10. Application Workflow

## Overview

This document describes the end-to-end operational flows in **TabletTime**, from initial device pairing to daily medication reminders, missed-dose escalation, and refill alerts.

---

## End-to-End Medication Reminder Workflow

```mermaid
sequenceDiagram
    participant C as Caregiver (Source)
    participant S as TabletTime Backend
    participant P as Elderly Patient (Destination)

    C->>S: Create/Update Medication Schedule + Pill Photo
    S-->>P: Sync Schedule to Local Alarm Cache
    Note over P: At Scheduled Time
    P->>P: Trigger Full-Screen Visual + Audio Reminder
    alt Patient Taps "Taken"
        P->>S: Log Dose as Taken (with Timestamp)
        S->>S: Decrement Pill Stock Count
        S-->>C: Real-Time Update ("Dose Taken")
    else Patient Taps "Snooze"
        P->>S: Log Dose as Snoozed
        P->>P: Reschedule Local Alarm (e.g., +10 min)
        S-->>C: Update Status ("Snoozed")
    else No Response Within Grace Period
        S->>S: Mark Dose as Missed
        S-->>C: Send Missed-Dose Escalation Alert
    end
```

---

## Step-by-Step Operational Flows

### 1. Onboarding & Device Pairing Flow
1. The **Caregiver (Source)** registers an account and creates a patient profile.
2. TabletTime generates a time-limited pairing code / QR code.
3. The **Elderly Patient's device (Destination)** enters or scans the code once to link with the patient profile.
4. Once paired, the Destination device enters its simplified, locked-down patient mode.

### 2. Schedule Setup & Sync Flow
1. The Caregiver adds each medicine (name, dosage, timing, meal instructions, stock count, and optional pill photo).
2. The backend saves the schedule and pushes updates to the paired Destination device.
3. The Destination app stores the schedule in its local alarm cache so reminders work even offline.

### 3. Daily Reminder & Confirmation Flow
1. At the scheduled time, the Destination app triggers a full-screen reminder with large text, pill photo, and audio/voice prompt.
2. **Taken:** The patient taps **Taken**. The app logs the timestamp, deducts `1` dose from inventory, and notifies the Caregiver's dashboard.
3. **Snooze:** The patient taps **Snooze**. The app schedules a follow-up alarm after the configured snooze interval.
4. **Offline Case:** If offline, the confirmation is saved locally and synced automatically as soon as connectivity returns.

### 4. Missed-Dose Escalation Flow
1. If a scheduled dose is not marked **Taken** within the configured grace period (e.g., 30 minutes), the backend marks the dose as `Missed`.
2. An immediate escalation alert is sent to all paired Caregivers so a family member can call or check on the patient.

### 5. Refill Alert Flow
1. Each `Taken` confirmation decrements the medicine's remaining stock.
2. When the remaining count reaches the low-stock threshold, TabletTime sends a refill notification to the Caregiver.
