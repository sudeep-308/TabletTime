# 09. System Architecture

## Overview

**TabletTime** follows a **client–server, event-driven architecture** designed to separate caregiver administration (**Source Role**) from elderly patient interaction (**Destination Role**), while ensuring local offline reliability on the patient's device.

---

## High-Level Architecture Diagram

```mermaid
flowchart TD
    subgraph Client_Layer["Client Layer"]
        SRC["Source App (Caregiver / Family)"]
        DST["Destination App (Elderly Patient)"]
        LOCAL["Local Alarm Scheduler & Offline Cache"]
        DST <--> LOCAL
    end

    subgraph Backend_Layer["Backend Services"]
        API["REST / Real-Time API Gateway"]
        AUTH["Auth & Role Pairing Service"]
        SCHED["Schedule & Inventory Service"]
        ESC["Escalation & Monitoring Worker"]
        NOTIFY["Push / SMS Notification Service"]
    end

    subgraph Data_Layer["Data & Storage Layer"]
        DB["Primary Database (Users, Meds, Logs)"]
        MEDIA["Object Storage (Pill Photos)"]
    end

    SRC <--> API
    DST <--> API
    API --> AUTH
    API --> SCHED
    SCHED --> DB
    SCHED --> MEDIA
    AUTH --> DB
    ESC --> DB
    ESC --> NOTIFY
    NOTIFY --> SRC
    NOTIFY --> DST
```

---

## Core Architectural Components

### 1. Client Layer
- **Source App (Caregiver):** Provides schedule management, pill photo uploads, real-time adherence dashboards, refill alerts, and historical reports.
- **Destination App (Elderly Patient):** Runs a simplified, high-contrast interface with a **local alarm scheduler** and **offline storage**. Even if internet connectivity drops, scheduled reminders continue to fire locally and sync once online.

### 2. Backend Services
- **API Gateway:** Handles authenticated requests from both Source and Destination clients and synchronizes schedule updates in real time.
- **Auth & Role Pairing Service:** Manages user accounts, role permissions, and time-limited pairing codes/QR tokens linking caregivers to patient profiles.
- **Schedule & Inventory Service:** Processes medication CRUD operations, calculates next due times, decrements pill counts on confirmation, and triggers low-stock flags.
- **Escalation & Monitoring Worker:** Periodically checks for unconfirmed doses past their grace period and triggers missed-dose alerts.
- **Notification Service:** Delivers push notifications (and optional SMS/call fallbacks) for reminders, missed-dose escalations, and refill warnings.

### 3. Data & Storage Layer
- **Primary Database:** Stores user profiles, caregiver–patient pairings, medication schedules, inventory counts, and timestamped adherence logs.
- **Object Storage:** Stores compressed pill and strip images referenced by medication records.
