# 15. Testing Plan

## Overview

This testing plan verifies that **TabletTime** satisfies all 18 Functional Requirements (`FR-01`–`FR-18`) and 14 Non-Functional Requirements (`NFR-01`–`NFR-14`), with special emphasis on **alarm reliability**, **offline sync**, **missed-dose escalation**, and **senior accessibility**.

---

## Testing Levels

| Level | Scope | Tools / Approach |
| :--- | :--- | :--- |
| **Unit Testing** | Schedule calculators, stock decrement logic, grace-period expiry checks, token validation | Jest / Pytest / Flutter Test |
| **Integration Testing** | REST API endpoints, PostgreSQL transactions, FCM/APNs notification triggers, pairing flows | Supertest / Pytest + test database |
| **UI & Accessibility Testing** | Large text rendering, contrast ratios, touch-target sizes (`>= 48×48dp`), one-tap flows | Flutter Integration Tests, Accessibility Scanner |
| **Offline & Sync Testing** | Local SQLite cache, background alarm firing in airplane mode, batch sync recovery | Physical Android/iOS device testing |
| **User Acceptance Testing (UAT)** | Real-world usability check with caregiver & elderly test pairs | Guided scenario checklist |

---

## Critical Test Scenarios

| ID | Scenario | Expected Result | Covers |
| :--- | :--- | :--- | :--- |
| **TC-01** | Pair Destination device with valid code | Device links successfully and loads locked-down patient schedule | `FR-02`, `NFR-12` |
| **TC-02** | Attempt pairing with expired or reused code | Server rejects with `400` / `PAIRING_CODE_EXPIRED` | `NFR-11`, `NFR-12` |
| **TC-03** | Caregiver adds medicine with pill photo | Online Destination device syncs update within 5 seconds | `FR-04`–`FR-06`, `NFR-07` |
| **TC-04** | Reminder fires while app is backgrounded & offline | Full-screen visual + audio alarm triggers accurately on schedule | `FR-07`, `FR-11`, `NFR-04` |
| **TC-05** | Patient taps **Taken** while offline, then reconnects | Dose saves locally and syncs to backend; stock decrements once (idempotent) | `FR-09`, `FR-15`, `NFR-05` |
| **TC-06** | Patient taps **Snooze** | Follow-up alarm triggers after configured interval; caregiver sees `SNOOZED` | `FR-10`, `FR-12` |
| **TC-07** | Patient ignores reminder past grace period | Dose marked `MISSED`; caregiver receives push alert within 30 seconds | `FR-13`, `NFR-08` |
| **TC-08** | Stock reaches low-stock threshold | Caregiver receives refill alert notification | `FR-16` |
| **TC-09** | Patient taps **SOS** button | Opens phone dialer / places quick call to primary caregiver | `FR-18` |
| **TC-10** | Accessibility audit on Destination screens | Text contrast `>= 4.5:1`, tap targets `>= 48×48dp`, buttons respond `< 300ms` | `NFR-01`, `NFR-02`, `NFR-09` |

---

## Exit Criteria

- 100% pass rate on all critical test scenarios (`TC-01`–`TC-10`).
- Zero open severity-1 (missed alarm, data loss, or unauthorized access) defects.
- Verified offline-to-online sync without duplicate dose records.
