# 08. Non-Functional Requirements

This document specifies the quality attributes, operational constraints, and design standards **TabletTime** must satisfy.

---

## 1. Usability & Accessibility
- **NFR-01 (Senior-Friendly Design):** The Destination interface shall use large, legible typography (minimum 18–24 sp/pt for body/labels), high-contrast color schemes, and large touch targets (minimum 48×48 dp) to accommodate elderly users with reduced vision or motor control.
- **NFR-02 (Minimal Cognitive Load):** The Destination view shall require no more than one tap to confirm or snooze a reminder and shall hide administrative settings from the patient.
- **NFR-03 (Audio Clarity):** Reminder alerts shall support loud, distinct ringtones and optional text-to-speech voice prompts.

## 2. Reliability & Availability
- **NFR-04 (Alarm Dependability):** Scheduled medication reminders must fire reliably on time even if the app is in the background or the device is offline.
- **NFR-05 (Offline Resilience):** Confirmation actions taken offline must be persisted locally and synchronized automatically without data loss when network access returns.
- **NFR-06 (Service Uptime):** Backend synchronization and notification services should target 99.5% or higher availability.

## 3. Performance
- **NFR-07 (Sync Latency):** Schedule updates made by a Source user should propagate to an online Destination device within 5 seconds.
- **NFR-08 (Alert Delivery):** Missed-dose escalation notifications should be dispatched to caregivers within 30 seconds of the grace period expiring.
- **NFR-09 (Responsive UI):** Screen transitions and button responses on the Destination app should complete within 300 ms on standard entry-level smartphones.

## 4. Security & Privacy
- **NFR-10 (Data Encryption):** All sensitive health and medication data shall be encrypted in transit (HTTPS/TLS) and securely stored at rest.
- **NFR-11 (Access Control):** Only authenticated and explicitly paired Source caregivers shall be permitted to view or modify a patient's medication schedule and adherence logs.
- **NFR-12 (Pairing Security):** Device pairing codes shall be time-limited and single-use to prevent unauthorized linking.

## 5. Scalability & Maintainability
- **NFR-13 (Scalable Backend):** The architecture shall support growing numbers of patient-caregiver pairs without degrading notification delivery times.
- **NFR-14 (Modular Codebase):** The application shall follow a clean, modular architecture separating UI, business logic, and data/notification layers to simplify future enhancements (e.g., wearable integration, multi-language packs).
