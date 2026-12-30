# 06. Features

TabletTime is structured around two primary user roles—**Source (Caregiver)** and **Destination (Elderly Patient)**—supported by a set of additional safety and convenience features.

---

## 1. Source Role Features (Caregiver / Family Member)

The Source role is responsible for creating, maintaining, and monitoring the patient's medication plan.

- **Patient Profile & Device Pairing:** Create and manage one or more elderly patient profiles and link them securely via a pairing code or QR code.
- **Remote Medication Scheduling:** Add, edit, pause, or delete medications with fields for medicine name, dosage, frequency, exact time slots, and meal instructions (e.g., *Before Food*, *After Food*).
- **Pill Photo & Notes Upload:** Attach clear photos of the tablet or medicine strip and short care notes to assist visual identification.
- **Real-Time Adherence Dashboard:** View today's schedule at a glance with live status indicators (`Pending`, `Taken`, `Snoozed`, `Missed`).
- **Missed-Dose Escalation Alerts:** Receive immediate push notifications when a patient fails to confirm a dose within the grace period.
- **Inventory & Refill Management:** Set initial pill counts and low-stock thresholds, and receive automated refill alerts.
- **Adherence Reports & History:** Inspect daily, weekly, and monthly compliance summaries and export/share logs for doctor consultations.

---

## 2. Destination Role Features (Elderly Patient)

The Destination role is designed for maximum simplicity, visibility, and zero configuration burden.

- **Full-Screen Accessible Reminders:** High-contrast, extra-large text reminders that clearly display the medicine name, dosage, meal instruction, and pill photo.
- **Audio & Voice Prompts:** Loud, persistent chime options and optional spoken reminders (e.g., *"Time to take your morning blood pressure tablet"*).
- **One-Tap Confirmation:** Large, unmistakable **Taken** and **Snooze** buttons to prevent accidental mis-taps.
- **Today's Simple Schedule View:** A clean, read-only list of today's upcoming and completed medicines without cluttered menus or settings.
- **Emergency Quick-Call / SOS Button:** A prominent one-tap button to call the primary caregiver or emergency contact directly.

---

## 3. Additional Features

- **Multi-Caregiver Support:** Allow multiple family members (e.g., siblings or a spouse) to share Source-level visibility and receive alerts.
- **Offline Reminder Fallback:** Scheduled alarms continue to trigger locally on the patient's device even if internet connectivity is temporarily lost, syncing logs once reconnected.
- **Multi-Language Support:** Interface and voice prompts adaptable to regional/preferred languages for elderly users.
- **Customizable Grace Periods & Snooze Intervals:** Caregivers can tailor how long the system waits before escalating a missed dose.
- **Medication Pause / Vacation Mode:** Temporarily pause specific prescriptions without deleting historical data.
- **Duplicate-Dose Safety Guard:** Detects and warns the elderly patient (and notifies the caregiver) if a dose is accidentally tapped as **Taken** again shortly after already being confirmed, preventing double-dosing.
- **Doctor Appointment & Prescription Renewal Reminders:** Lets caregivers track upcoming doctor check-ups and prescription expiry dates, with quick exportable adherence summaries for medical visits.
- **Caregiver Handoff & Shift Notes:** Enables multiple family caregivers to share short observation notes (e.g., side effects or temporary doctor instructions) and assign an on-duty primary caregiver for escalation alerts.
- **Low-Battery & Device Offline Alerts:** Alerts caregivers if the elderly patient's Destination device drops below a low-battery threshold (e.g., 15%) or stays offline beyond a configured interval, helping prevent silently missed alarms.
