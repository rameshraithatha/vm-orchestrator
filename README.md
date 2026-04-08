# VM Orchestrator

A lightweight control plane service for managing virtual machine lifecycle operations.

---

## Objective

Design and implement a set of REST APIs to manage VM lifecycle operations, demonstrating clean architecture, sound design principles, asynchronous processing, persistence, and structured logging.

---

## Working Prototype

This repository contains a **fully functional prototype** with:

- REST APIs for VM lifecycle management
- Asynchronous VM provisioning simulation
- Persistent storage using SQLite (via SQLAlchemy)
- State machine-based lifecycle enforcement
- Structured JSON logging

---

## Architecture Overview

```
Client
  ↓
API Layer (Flask-RESTful)
  ↓
Service Layer (Business Logic + State Machine)
  ↓
Provider Layer (Mock OpenStack)
  ↓
Persistence Layer (SQLite via SQLAlchemy)
```

---

## Sequence Flow (Create VM)

```
Client → API → Service → DB (CREATING)
               ↓
        Background Thread
               ↓
        Provider
               ↓
        DB (update → ACTIVE)
```

---

## Features

- Create VM (asynchronous)
- Get VM details
- List all VMs
- Start / Stop / Delete VM
- State transition validation
- Persistent storage
- Structured logging

---

## API Endpoints

### Create VM
```
POST /v1/vms
```

```json
{
  "name": "test-vm",
  "image": "ubuntu-22.04",
  "flavor": "small"
}
```

---

### Get VM

```
GET /v1/vms/{vm_id}
```

---

### List VMs

```
GET /v1/vms
```

---

### Perform Action

```
POST /v1/vms/{vm_id}/actions
```

```json
{
  "action": "START | STOP | DELETE"
}
```

---

## VM Lifecycle (State Machine)

```
CREATING → ACTIVE → STOPPED → ACTIVE → DELETED
```

- Enforced via explicit state machine
- Invalid transitions are rejected

---

## Asynchronous Processing

- VM creation is asynchronous
- API responds immediately with `CREATING`
- Background thread simulates provisioning delay
- Status updated to `ACTIVE` after completion

---

## Persistence Layer

- SQLite database using SQLAlchemy ORM
- Tables auto-created via `Base.metadata.create_all()`

---

## Design Decisions

### 1. Layered Architecture
Separation of concerns across:
- API (HTTP handling)
- Service (business logic)
- Provider (infra abstraction)
- Storage (persistence)

---

### 2. Domain vs Persistence Models
- `VM` → domain model
- `VMModel` → database model

Ensures flexibility and maintainability.

---

### 3. State Machine Enforcement
Explicit transition rules prevent invalid operations and ensure system correctness.

---

### 4. ORM over Raw SQL
SQLAlchemy chosen for:
- Maintainability
- Database abstraction
- Cleaner code

---

### 5. Asynchronous Simulation
Threading is used to simulate real-world provisioning latency without blocking API responses.

---

### 6. Structured Logging
- JSON-based logs
- Contextual metadata (`vm_id`, `operation`, `status`)
- Improves observability and debugging

---

## Tradeoffs

| Decision | Tradeoff |
|--------|--------|
| Threading | Simple but not durable |
| SQLite | Lightweight but not scalable |
| No Auth | Simpler but not secure |
| No retries | Less resilient |

---

## Roadmap / Backlog (Beyond Timebox)
- Add request validation layer
- Add idempotency support for create requests
- Implement retry mechanisms for failures
- Add pagination and filtering for list APIs
- Replace threading with task queue (Celery / Kafka)
- Add authentication (JWT / OAuth2)

---

### Advanced Improvements
- Keep database code separate from business logic
- Add database migrations (Alembic)
- Add rate limiting
- Add metrics and monitoring

---

## Running the Application

```bash
pip install -r requirements.txt
python app.py
```

---

## Running Tests

```bash
pytest
```
