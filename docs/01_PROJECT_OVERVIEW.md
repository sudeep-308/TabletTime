# 01. Project Overview

## What is TabletTime?

**TabletTime** is a dedicated medication reminder and remote adherence-monitoring platform built to help elderly individuals take their prescribed medicines accurately and on time, while giving family members and caregivers real-time peace of mind.

Unlike conventional reminder apps that expect the patient to configure schedules, parse small text, and navigate cluttered menus, TabletTime uses a **two-role model**:
1. **Source Role (Caregiver / Family Member):** Manages the entire medication plan remotely—adding medicines, setting dosages, defining schedules, uploading pill photos, and monitoring compliance.
2. **Destination Role (Elderly Patient):** Interacts with a distraction-free, senior-friendly interface that delivers clear visual and audio reminders and requires only a single tap to confirm a dose.

---

## How TabletTime Works

### 1. Account Setup & Pairing
- A family member or caregiver registers as a **Source** user and creates a patient profile (or links with the elderly user's **Destination** device using a simple pairing code or QR code).
- Once paired, the caregiver has full control over the medication schedule without the elderly user needing to touch any settings.

### 2. Medication Scheduling
- The caregiver enters each medicine's name, dosage (e.g., *1 tablet*, *5 ml*), timing (e.g., *8:00 AM after breakfast*), frequency, stock count, and an optional photo of the pill or strip.
- Schedules sync automatically to the elderly patient's device.

### 3. Timely Reminders & Confirmation
- At the scheduled time, the patient's device triggers a prominent reminder featuring:
  - Large, high-contrast text and the medicine's photo.
  - Clear audio/voice chime or spoken prompt.
  - Two large, unmistakable action buttons: **Taken** and **Snooze**.
- Tapping **Taken** logs the dose with a timestamp and decrements the remaining stock count.
- Tapping **Snooze** delays the reminder for a short, configurable interval (e.g., 10–15 minutes).

### 4. Caregiver Monitoring & Alerts
- Every confirmation or snooze updates the caregiver's dashboard in real time.
- If a dose is not confirmed within a defined grace period, TabletTime sends an **escalation alert** (push notification/SMS/call prompt) to the caregiver so they can check in on their loved one.

### 5. Refill & Adherence Tracking
- When a medicine's remaining quantity drops below a threshold, TabletTime notifies the caregiver to arrange a refill.
- Caregivers can review daily, weekly, and monthly adherence logs to spot missed-dose patterns or share accurate histories during doctor visits.
