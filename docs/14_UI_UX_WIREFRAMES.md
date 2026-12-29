# 14. UI/UX Wireframes

## Design Principles

- **Destination (Elderly Patient):** High contrast, extra-large typography (`>= 20sp` body, `>= 28sp` headings), large touch targets (`>= 48×48dp`), zero clutter, and no administrative menus.
- **Source (Caregiver):** Clean dashboard layout focused on rapid status scanning, one-tap edits, and clear alert visibility.

---

## 1. Destination Role Screens (Elderly Patient)

### Full-Screen Reminder Alert

```text
+--------------------------------------+
|          8:00 AM  •  MORNING         |
|--------------------------------------|
|                                      |
|         [  Pill Photo / Icon  ]      |
|                                      |
|        Amlodipine  5 mg              |
|        1 White Tablet                |
|        AFTER BREAKFAST               |
|                                      |
|   +------------------------------+   |
|   |        ✓   TAKEN             |   |
|   +------------------------------+   |
|                                      |
|   +------------------------------+   |
|   |      ⏰  SNOOZE (10 min)     |   |
|   +------------------------------+   |
+--------------------------------------+
```

### Patient Home Screen (Today's Simple Schedule)

```text
+--------------------------------------+
|   Good Morning, Grandpa       [SOS]  |
|   Today's Medicines                  |
|--------------------------------------|
|  [✓]  8:00 AM  Amlodipine  (Taken)   |
|  [•]  1:00 PM  Metformin   (Next)    |
|  [ ]  8:00 PM  Atorvastatin          |
|--------------------------------------|
|      Need Help? Tap [SOS] Above      |
+--------------------------------------+
```

---

## 2. Source Role Screens (Caregiver / Family Member)

### Caregiver Dashboard

```text
+--------------------------------------+
|  TabletTime            [🔔 2 Alerts] |
|  Patient: Grandpa  ▾                 |
|--------------------------------------|
|  Today's Adherence:  67%  (2 / 3)    |
|  Low Stock Alert: Metformin (3 left) |
|--------------------------------------|
|  •  8:00 AM  Amlodipine     [TAKEN]  |
|  •  1:00 PM  Metformin     [MISSED]  |
|  •  8:00 PM  Atorvastatin [PENDING]  |
|--------------------------------------|
|  [+ Add Medicine]   [View History]   |
+--------------------------------------+
```

### Add / Edit Medication Form

```text
+--------------------------------------+
|  ←  Add Medicine                     |
|--------------------------------------|
|  Medicine Name: [ Metformin 500mg  ] |
|  Dosage:        [ 1 Tablet         ] |
|  Meal Timing:   (•) After  ( ) Before|
|  Time Slot:     [ 01:00 PM         ] |
|  Stock Count:   [ 30 ] Alert at: [5] |
|  Pill Photo:    [ + Upload Photo   ] |
|  Snooze / Grace:[ 10m ] / [ 30m ]    |
|--------------------------------------|
|        [ Save & Sync Now ]           |
+--------------------------------------+
```

---

## Screen Flow Summary

```mermaid
flowchart LR
    subgraph Source["Source (Caregiver)"]
        S1["Login / Register"] --> S2["Dashboard"]
        S2 --> S3["Add / Edit Medicine"]
        S2 --> S4["Pair Device (QR / Code)"]
        S2 --> S5["Adherence History"]
        S2 --> S6["Alerts & Refills"]
    end

    subgraph Destination["Destination (Elderly Patient)"]
        D1["Enter / Scan Pairing Code"] --> D2["Today's Simple Schedule"]
        D2 <--> D3["Full-Screen Reminder"]
        D2 --> D4["One-Tap SOS Call"]
    end

    S4 -. "One-time link" .-> D1
    S3 -. "Sync schedule" .-> D3
```
