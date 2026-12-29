# 16. Deployment Guide

## Overview

This document outlines the planned environments, configuration requirements, CI/CD workflow, and release checklist for deploying **TabletTime** once implementation is complete.

---

## Environments

| Environment | Purpose | Backend & DB | Notifications |
| :--- | :--- | :--- | :--- |
| **Development (Local)** | Daily coding & unit tests | Local API + Docker PostgreSQL | Mock / Sandbox FCM |
| **Staging** | End-to-end integration, offline sync & UAT | Cloud staging instance + managed DB | Dedicated staging Firebase project |
| **Production** | Live caregiver & elderly patient users | Auto-scaled cloud service + backed-up PostgreSQL | Production FCM / APNs |

---

## Required Environment Variables

```env
# Server
NODE_ENV=production
PORT=8080

# Database & Cache
DATABASE_URL=postgresql://<user>:<password>@<host>:5432/tablettime
REDIS_URL=redis://<host>:6379

# Authentication
JWT_SECRET=<strong-random-secret>
JWT_REFRESH_SECRET=<strong-random-refresh-secret>
PAIRING_CODE_TTL_MINUTES=15

# Object Storage (Pill Photos)
STORAGE_BUCKET=tablettime-pill-photos
STORAGE_ACCESS_KEY=<key>
STORAGE_SECRET_KEY=<secret>

# Push Notifications
FCM_PROJECT_ID=<firebase-project-id>
FCM_SERVICE_ACCOUNT_JSON=<base64-encoded-credentials>
```

---

## Planned CI/CD Pipeline (GitHub Actions)

```mermaid
flowchart LR
    A["Push / PR to main"] --> B["Lint & Format Check"]
    B --> C["Unit & Integration Tests"]
    C --> D["Build Backend Container & Mobile Artifacts"]
    D --> E["Deploy to Staging"]
    E --> F["Manual Approval & UAT"]
    F --> G["Deploy to Production"]
```

---

## Pre-Release Production Checklist

- [ ] HTTPS/TLS certificates enabled on all API endpoints (`NFR-10`).
- [ ] Database migrations applied cleanly and automated daily backups configured.
- [ ] Push notification keys verified on both Android (FCM) and iOS (APNs).
- [ ] All secrets stored in platform secret manager (never committed to Git).
- [ ] Health-check endpoint (`/health`) and error/uptime monitoring active (`NFR-06`).
- [ ] Android APK/AAB and iOS build signed for release distribution.
