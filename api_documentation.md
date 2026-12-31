# API Documentation — TabletTime

All endpoints are served under **`/api/v1`**, use **JSON over HTTPS**, and require `Authorization: Bearer <access_token>` unless marked **Public**.

---

## 1. Authentication & Pairing

| Method | Endpoint | Access | Description |
| :--- | :--- | :--- | :--- |
| `POST` | `/auth/register` | Public | Register a new Source (Caregiver) account |
| `POST` | `/auth/login` | Public | Authenticate and return access/refresh JWT tokens |
| `POST` | `/auth/refresh` | Public | Issue a new access token from a valid refresh token |
| `POST` | `/pairing/generate` | Source | Generate a single-use, time-limited pairing code/QR |
| `POST` | `/pairing/link` | Public | Link a Destination device using a pairing code |
| `GET` | `/patients` | Source | List patients managed by the authenticated caregiver |
| `POST` | `/patients` | Source | Create a new elderly patient profile |

## 2. Medications & Schedules

| Method | Endpoint | Access | Description |
| :--- | :--- | :--- | :--- |
| `GET` | `/patients/:patientId/medications` | Source / Destination | List medications and schedules for a patient |
| `POST` | `/patients/:patientId/medications` | Source | Add a new medication and schedule |
| `PUT` | `/medications/:medicationId` | Source | Update dosage, timing, stock count, or pause state |
| `DELETE` | `/medications/:medicationId` | Source | Delete a medication entry |
| `POST` | `/medications/:medicationId/photo` | Source | Upload a pill or medicine-strip photo (`multipart/form-data`) |
| `GET` | `/patients/:patientId/sync?since=<ISO>` | Destination | Fetch delta schedule updates for offline cache |

## 3. Dose Events & Safety Guards

| Method | Endpoint | Access | Description |
| :--- | :--- | :--- | :--- |
| `GET` | `/patients/:patientId/doses/today` | Source / Destination | List today's doses and statuses (`PENDING`, `TAKEN`, `SNOOZED`, `MISSED`) |
| `POST` | `/doses/:doseId/confirm` | Destination | Mark a dose `TAKEN` (checks duplicate-dose guard & decrements stock) |
| `POST` | `/doses/:doseId/snooze` | Destination | Mark a dose `SNOOZED` and return next trigger time |
| `POST` | `/doses/sync-batch` | Destination | Upload offline-queued confirmations using idempotency keys |
| `GET` | `/patients/:patientId/adherence` | Source | Query adherence history by `from`, `to`, and `medicationId` |

## 4. Caregiver Coordination, Appointments & Device Health

| Method | Endpoint | Access | Description |
| :--- | :--- | :--- | :--- |
| `GET` | `/patients/:patientId/notes` | Source | Fetch shared caregiver handoff notes |
| `POST` | `/patients/:patientId/notes` | Source | Add a new shift/observation note |
| `PATCH` | `/patients/:patientId/on-duty` | Source | Designate the active on-duty primary caregiver |
| `GET` | `/patients/:patientId/appointments` | Source | List doctor appointments and prescription renewal dates |
| `POST` | `/patients/:patientId/appointments` | Source | Add a doctor appointment or renewal reminder |
| `POST` | `/devices/heartbeat` | Destination | Report device online status and current battery percentage |
| `POST` | `/devices/token` | Source / Destination | Register/update FCM or APNs push notification token |
| `GET` | `/notifications` | Source | List escalations, refill warnings, and device-health alerts |
| `PATCH` | `/notifications/:id/read` | Source | Mark a notification as read |
| `GET` | `/patients/:patientId/emergency-contact` | Destination | Retrieve primary caregiver phone number for SOS button |

---

## Standard Error Format

```json
{
  "error": {
    "code": "DUPLICATE_DOSE_DETECTED",
    "message": "This dose was already marked as taken within the current window.",
    "timestamp": "2027-01-01T01:08:00Z"
  }
}
```

For additional reference, see [docs/13_API_DESIGN.md](./docs/13_API_DESIGN.md).
