# 07. Functional Requirements

This document defines what **TabletTime** must do to support the Source (Caregiver) and Destination (Elderly Patient) roles effectively.

---

## 1. User Management & Role Pairing
- **FR-01:** The system shall allow users to register and authenticate as a **Source (Caregiver)** or link a device as a **Destination (Elderly Patient)**.
- **FR-02:** The system shall generate a unique pairing code/QR code to securely connect a Source account with a Destination device.
- **FR-03:** The system shall support linking multiple caregivers to a single patient profile, as well as allowing one caregiver to manage multiple patients.

## 2. Medication & Schedule Management (Source)
- **FR-04:** The Source user shall be able to add, edit, pause, and delete medication entries (name, dosage, unit, frequency, time(s), meal instruction, start/end dates).
- **FR-05:** The Source user shall be able to upload or capture a photo of the medication/pill for each entry.
- **FR-06:** Changes made by the Source user shall automatically synchronize to the paired Destination device.

## 3. Reminder Delivery & Patient Interaction (Destination)
- **FR-07:** The Destination application shall trigger visual and audio reminders at the exact scheduled medication times.
- **FR-08:** Each reminder screen shall display the medicine name, dosage, meal instruction, and uploaded pill photo (if available).
- **FR-09:** The Destination user shall be able to confirm a dose by tapping **Taken** or delay it by tapping **Snooze**.
- **FR-10:** Tapping **Snooze** shall reschedule the reminder after a caregiver-configured interval (e.g., 10 or 15 minutes).
- **FR-11:** Reminders shall continue to trigger locally on the Destination device even when offline, and sync confirmation logs once connectivity is restored.

## 4. Adherence Logging & Escalation Alerts
- **FR-12:** The system shall record every dose event (`Taken`, `Snoozed`, `Missed`) with an accurate timestamp.
- **FR-13:** If a dose is not marked **Taken** within the configured grace period after its scheduled time, the system shall mark it as `Missed` and send an escalation notification to the paired Source user(s).
- **FR-14:** The Source dashboard shall display real-time status for all scheduled doses of the current day.

## 5. Inventory & Refill Tracking
- **FR-15:** The system shall automatically decrement the remaining pill count whenever a dose is marked **Taken**.
- **FR-16:** When the remaining stock reaches or falls below the configured threshold, the system shall send a low-stock refill alert to the Source user(s).

## 6. History, Reporting & Emergency Contact
- **FR-17:** The Source user shall be able to view historical adherence logs filtered by date range and medication.
- **FR-18:** The Destination interface shall provide a one-tap **Emergency / Call Caregiver** action.

## 7. Safety Guards & Appointment Tracking
- **FR-19:** The system shall warn the Destination user and prevent duplicate logging (and notify the Source user if overridden) when a dose that was already marked **Taken** is tapped again within the same scheduled window.
- **FR-20:** The Source user shall be able to record doctor appointments and prescription renewal dates and receive timely advance reminders.

## 8. Caregiver Coordination & Device Health
- **FR-21:** Source users shall be able to post shared handoff/observation notes on a patient profile and designate an on-duty primary caregiver for escalation alerts.
- **FR-22:** The system shall notify paired Source users when the Destination device reports a critically low battery level or remains offline beyond a caregiver-configured threshold.
