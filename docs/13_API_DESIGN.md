# 13. API Design

## Overview

The **TabletTime** REST API connects both the **Source (Caregiver)** and **Destination (Elderly Patient)** clients to the backend services. All endpoints use JSON payloads over HTTPS and require JWT authentication (except registration, login, and pairing-code redemption).

- **Base URL:** `/api/v1`
- **Authentication Header:** `Authorization: Bearer <access_token>`

---

## 1. Authentication & Role Pairing

| Method | Endpoint | Role | Description |
| :--- | :--- | :--- | :--- |
| `POST` | `/auth/register` | Public | Register a new Source (Caregiver) account |
| `POST` | `/auth/login` | Public | Authenticate and receive JWT access/refresh tokens |
| `POST` | `/auth/refresh` | Public | Refresh an expired access token |
| `POST` | `/pairing/generate` | Source | Generate a time-limited, single-use pairing code/QR for a patient profile |
| `POST` | `/pairing/link` | Public | Link a Destination device using a valid pairing code and receive a scoped device token |
| `GET` | `/patients` | Source | List all patient profiles managed by the caregiver |
| `POST` | `/patients` | Source | Create a new elderly patient profile |

---

## 2. Medications & Schedules

| Method | Endpoint | Role | Description |
| :--- | :--- | :--- | :--- |
| `GET` | `/patients/:patientId/medications` | Source / Destination | Fetch active medications and schedules for a patient |
| `POST` | `/patients/:patientId/medications` | Source | Add a new medication entry and schedule |
| `PUT` | `/medications/:medicationId` | Source | Update medication details, dosage, stock count, or pause state |
| `DELETE` | `/medications/:medicationId` | Source | Remove a medication entry |
| `POST` | `/medications/:medicationId/photo` | Source | Upload a pill or medicine strip image (`multipart/form-data`) |
| `GET` | `/patients/:patientId/sync` | Destination | Fetch delta schedule updates since `?since=<ISO_timestamp>` for offline caching |

---

## 3. Dose Events & Adherence Logs

| Method | Endpoint | Role | Description |
| :--- | :--- | :--- | :--- |
| `GET` | `/patients/:patientId/doses/today` | Source / Destination | Retrieve today's scheduled doses with live status (`PENDING`, `TAKEN`, `SNOOZED`, `MISSED`) |
| `POST` | `/doses/:doseId/confirm` | Destination | Mark a scheduled dose as `TAKEN` (decrements stock count) |
| `POST` | `/doses/:doseId/snooze` | Destination | Mark a dose as `SNOOZED` and return the next trigger time |
| `POST` | `/doses/sync-batch` | Destination | Upload offline-recorded dose confirmations after reconnecting |
| `GET` | `/patients/:patientId/adherence` | Source | Retrieve historical logs filtered by `from`, `to`, and optional `medicationId` |

---

## 4. Notifications & Emergency

| Method | Endpoint | Role | Description |
| :--- | :--- | :--- | :--- |
| `GET` | `/notifications` | Source | List missed-dose escalations and low-stock refill alerts |
| `PATCH` | `/notifications/:id/read` | Source | Mark a notification as read |
| `POST` | `/devices/token` | Source / Destination | Register/update the FCM or APNs push notification token |
| `GET` | `/patients/:patientId/emergency-contact` | Destination | Fetch the primary caregiver contact for the one-tap SOS call button |

---

## Standard Error Response Format

```json
{
  "error": {
    "code": "PAIRING_CODE_EXPIRED",
    "message": "The pairing code has expired. Please generate a new code.",
    "timestamp": "2026-12-29T17:20:00Z"
  }
}
```
