# TabletTime

**TabletTime** is a caregiver-assisted medication reminder and adherence tracking application designed specifically for elderly patients and their families. It bridges the gap between family caregivers who manage complex medication schedules and elderly loved ones who need simple, reliable, and accessible reminders.

---

## Purpose

Medication non-adherence among elderly individuals is a widespread challenge caused by memory decline, complex multi-drug regimens, poor eyesight, and unfamiliarity with complicated mobile apps. Families and caregivers often worry about whether their loved ones have taken their medicines on time—especially when living apart.

TabletTime solves this by separating **schedule management** (handled by a caregiver or family member) from **daily reminder interaction** (experienced by the elderly patient through a clean, high-contrast, one-tap interface).

---

## Key Features

- **Dual-Role Architecture**
  - **Source Role (Caregiver / Family Member):** Remotely create, edit, and manage medication schedules, dosages, and refill alerts, while tracking real-time adherence.
  - **Destination Role (Elderly Patient):** Receive clear, loud, and easy-to-read reminders with simple one-tap confirmation (`Taken` / `Snooze`).
- **Real-Time Adherence Notifications:** Instant alerts to caregivers when a dose is confirmed, snoozed, or missed.
- **Visual Pill Identification:** Attach medicine photos and clear dosage instructions to prevent confusion between similar-looking tablets.
- **Refill & Stock Tracking:** Automatic low-stock warnings so essential medications never run out unexpectedly.
- **Accessible & Senior-Friendly UI:** Large typography, high-contrast colors, minimal navigation, and optional voice/audio prompts.
- **Duplicate-Dose Safety Guard:** Warns the elderly patient (and alerts the caregiver if overridden) to prevent accidental double-dosing.
- **Doctor Appointments & Prescription Renewals:** Tracks upcoming check-ups and prescription expiry dates with advance reminders.
- **Caregiver Handoff Notes:** Allows multiple family caregivers to share observation notes and designate an on-duty primary contact.
- **Low-Battery & Device Offline Alerts:** Notifies caregivers if the patient's device battery is critically low or stays offline too long.
- **Adherence History & Reports:** Daily, weekly, and monthly medication logs that can be reviewed by families or shared with healthcare providers.

---

## Core Technical Files

| File | Purpose |
| :--- | :--- |
| [architecture.md](./architecture.md) | Overall system architecture |
| [system_design.md](./system_design.md) | Technical design & reliability/security choices |
| [workflow.md](./workflow.md) | Sender-to-receiver workflow & sequence diagram |
| [database_schema.md](./database_schema.md) | Relational database schema & ER diagram |
| [api_documentation.md](./api_documentation.md) | Complete REST API endpoint reference |
| [.gitignore](./.gitignore) | Git ignore rules for Node/Next.js, Python, Flutter, and secrets |
| [LICENSE](./LICENSE) | MIT License |

---

## Project Documentation

Detailed project planning and requirement specifications are available in the [`docs/`](./docs/) directory:

| No. | Document | Description |
| :--- | :--- | :--- |
| 01 | [Project Overview](./docs/01_PROJECT_OVERVIEW.md) | What TabletTime is and how it works |
| 02 | [Problem Statement](./docs/02_PROBLEM_STATEMENT.md) | Why elderly people forget medicines and challenges faced by families |
| 03 | [Project Objectives](./docs/03_PROJECT_OBJECTIVES.md) | Main goals and expected outcomes |
| 04 | [Existing System](./docs/04_EXISTING_SYSTEM.md) | Existing medicine reminder apps and their limitations |
| 05 | [Proposed Solution](./docs/05_PROPOSED_SOLUTION.md) | How TabletTime solves the identified problems |
| 06 | [Features](./docs/06_FEATURES.md) | Source role, destination role, and additional features |
| 07 | [Functional Requirements](./docs/07_FUNCTIONAL_REQUIREMENTS.md) | Core capabilities and system behaviors |
| 08 | [Non-Functional Requirements](./docs/08_NON_FUNCTIONAL_REQUIREMENTS.md) | Usability, reliability, security, and quality standards |
| 09 | [System Architecture](./docs/09_SYSTEM_ARCHITECTURE.md) | High-level system components and data flow |
| 10 | [Application Workflow](./docs/10_APPLICATION_WORKFLOW.md) | End-to-end operational flows and sequence diagram |
| 11 | [Technology Stack](./docs/11_TECHNOLOGY_STACK.md) | Recommended frameworks, storage, and services |
| 12 | [Database Design](./docs/12_DATABASE_DESIGN.md) | Entity-relationship diagram and core table schemas |
| 13 | [API Design](./docs/13_API_DESIGN.md) | REST endpoints, auth, and offline sync contracts |
| 14 | [UI/UX Wireframes](./docs/14_UI_UX_WIREFRAMES.md) | Source and Destination screen layouts and flows |
| 15 | [Testing Plan](./docs/15_TESTING_PLAN.md) | Testing levels and critical verification scenarios |
| 16 | [Deployment Guide](./docs/16_DEPLOYMENT_GUIDE.md) | Environments, configuration, CI/CD, and release checklist |

---

## Repository Status

> **Current Phase:** Documentation & Technical Design Complete  
> Ready for application implementation (backend API, database setup, and frontend/mobile clients).
