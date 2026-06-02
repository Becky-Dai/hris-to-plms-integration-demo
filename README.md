# HRIS-to-PLMS Integration Demo

A local integration demo that simulates syncing employee records from an open-source HRIS system into a capability-led Performance Learning Management System (PLMS).

This project was built to practise real-world SaaS integration workflows, including authenticated REST API access, data mapping, validation, workflow automation, conditional routing, and integration logging.

## Project Overview

This demo connects three local systems:

```text
Frappe HR
   ↓
n8n Workflow Automation
   ↓
Mock Acorn-style PLMS API
```

The workflow retrieves employee records from Frappe HR, validates and transforms the HRIS schema into a PLMS learner schema, assigns capability profiles based on job designation, and syncs valid learners into a mock PLMS API.

Invalid or inactive employee records are not synced. Instead, they are routed to an integration log endpoint with clear failure or skip reasons.

## Why This Project

Enterprise SaaS platforms often need to integrate with customer systems such as HRIS, HCM, CRM, and productivity tools. This project simulates that type of customer integration scenario.

It demonstrates:

- REST API integration
- Token-based authentication
- HRIS-to-PLMS data mapping
- Workflow automation using n8n
- JavaScript-based data transformation
- Validation and conditional routing
- Error / skip logging
- Mock API design with FastAPI
- Local multi-service development with Docker

## Tech Stack

| Component | Technology |
|---|---|
| Source HRIS | Frappe HR |
| Workflow Automation | n8n |
| Target API | FastAPI |
| Runtime | Python |
| Local Services | Docker |
| API Testing | Browser / n8n / Postman optional |
| Data Format | JSON |

## System Architecture

```text
Frappe HR Employee Records
        ↓
n8n HTTP Request Node
        ↓
n8n Code Node
- validation
- field mapping
- role-to-capability assignment
        ↓
n8n IF Node
        ↓
 ┌───────────────────────────────┬────────────────────────────────┐
 │ should_sync = true             │ should_sync = false             │
 │                               │                                │
 │ POST /acorn/users              │ POST /integration-logs          │
 │ Create or update learner       │ Record validation / skip reason │
 └───────────────────────────────┴────────────────────────────────┘
        ↓
Mock Acorn-style PLMS API
```

## Current Workflow

The n8n workflow contains the following nodes:

```text
Manual Trigger
   ↓
HTTP Request: Get employees from Frappe HR
   ↓
Code in JavaScript: Validate and transform employee records
   ↓
IF: should_sync == true
   ├─ true  → HTTP Request: POST learner to /acorn/users
   └─ false → HTTP Request: POST log to /integration-logs
```

## Example Source Data

Example employee record from Frappe HR:

```json
{
  "name": "HR-EMP-00001",
  "employee_name": "Alice Liu",
  "company_email": "alice.liu@example.com",
  "designation": "Sales Representative",
  "department": "Marketing - UNSWD",
  "employment_type": "Full-time",
  "date_of_joining": "2026-05-01",
  "status": "Active"
}
```

## Example Transformed PLMS Payload

The workflow transforms the HRIS employee record into an Acorn-style PLMS learner payload:

```json
{
  "external_user_id": "HR-EMP-00001",
  "full_name": "Alice Liu",
  "email": "alice.liu@example.com",
  "role": "Sales Representative",
  "department": "Marketing - UNSWD",
  "employment_type": "Full-time",
  "onboarding_start_date": "2026-05-01",
  "active": true,
  "capability_profile": [
    {
      "capability": "Product Positioning",
      "required_level": "Developing"
    },
    {
      "capability": "Stakeholder Communication",
      "required_level": "Developing"
    },
    {
      "capability": "Customer and Stakeholder Communication",
      "required_level": "Foundational"
    }
  ],
  "learning_pathway": "Sales New Starter Onboarding",
  "source_system": "Frappe HR"
}
```

## Role-to-Capability Mapping

The workflow assigns capability profiles based on the employee's job designation.

| Designation | Learning Pathway | Capability Profile |
|---|---|---|
| Sales Representative | Sales New Starter Onboarding | Product Positioning, Stakeholder Communication, Customer and Stakeholder Communication |
| Associate Integrations Engineer | Technical Integration Onboarding | API Integration, Database Principles, Technical Troubleshooting, Documentation |
| Unknown Role | General Employee Onboarding | Workplace Communication |

## Validation Logic

Before syncing a learner to the mock PLMS API, the workflow checks:

- Employee ID exists
- Employee name exists
- Email exists
- Email format is valid
- Designation / job title exists
- Employee status is `Active`

If validation fails, the record is not synced to `/acorn/users`.

Instead, it is sent to `/integration-logs`.

## Example Validation Failure

Example output for an employee with missing email:

```json
{
  "should_sync": false,
  "sync_status": "validation_failed",
  "validation_errors": [
    "Missing employee email"
  ],
  "external_user_id": "HR-EMP-00002",
  "full_name": "Bob Chen",
  "source_system": "Frappe HR"
}
```

## Example Skipped Employee

Example output for an inactive employee:

```json
{
  "should_sync": false,
  "sync_status": "skipped",
  "reason": "Employee status is Inactive",
  "external_user_id": "HR-EMP-00003",
  "full_name": "Cathy Wang",
  "source_system": "Frappe HR"
}
```

## Mock Acorn API Endpoints

The mock PLMS API is built with FastAPI.

### Health Check

```http
GET /health
```

Example response:

```json
{
  "status": "ok",
  "service": "Mock Acorn PLMS API"
}
```

### Create or Update Learner

```http
POST /acorn/users
Authorization: Bearer demo-acorn-token
Content-Type: application/json
```

This endpoint creates a learner if the `external_user_id` does not exist. If the learner already exists, it updates the existing learner.

### List Learners

```http
GET /acorn/users
Authorization: Bearer demo-acorn-token
```

### Create Integration Log

```http
POST /integration-logs
Authorization: Bearer demo-acorn-token
Content-Type: application/json
```

### List Integration Logs

```http
GET /integration-logs
```

## Local Setup

### 1. Start Docker Desktop

Make sure Docker Desktop is running before starting the local services.

### 2. Start Frappe HR

```powershell
cd C:\Users\beiqi\Desktop\demo\hrms\docker
docker compose up -d
```

Frappe HR should be available at:

```text
http://localhost:8000
```

Example Employee API:

```text
http://localhost:8000/api/resource/Employee/HR-EMP-00001
```

### 3. Start n8n

If the n8n container already exists:

```powershell
docker start n8n
```

n8n should be available at:

```text
http://localhost:5678
```

### 4. Start Mock Acorn API

```powershell
cd C:\Users\beiqi\Desktop\demo\mock-acorn-api
.\.venv\Scripts\activate
uvicorn main:app --host 0.0.0.0 --port 8080
```

Mock Acorn API should be available at:

```text
http://localhost:8080/health
```

## n8n Configuration

### Frappe HR GET Request

If n8n is connected to the Frappe Docker network, use:

```text
http://frappe:8000/api/resource/Employee
```

Recommended query version for multiple employees:

```text
http://frappe:8000/api/resource/Employee?fields=%5B%22name%22%2C%22employee_name%22%2C%22company_email%22%2C%22prefered_contact_email%22%2C%22designation%22%2C%22department%22%2C%22employment_type%22%2C%22date_of_joining%22%2C%22status%22%5D&limit_page_length=100
```

Headers:

```text
Authorization: token FRAPPE_API_KEY:FRAPPE_API_SECRET
Host: localhost:8000
```

### Mock Acorn POST Request

URL:

```text
http://host.docker.internal:8080/acorn/users
```

Headers:

```text
Authorization: Bearer demo-acorn-token
Content-Type: application/json
```

### Integration Log POST Request

URL:

```text
http://host.docker.internal:8080/integration-logs
```

Headers:

```text
Authorization: Bearer demo-acorn-token
Content-Type: application/json
```

## Docker Network Note

If n8n cannot reach Frappe HR through `host.docker.internal`, connect the n8n container to the Frappe Docker network:

```powershell
docker network ls
docker network connect docker_default n8n
docker restart n8n
```

Then use the Frappe container URL inside n8n:

```text
http://frappe:8000
```

or:

```text
http://docker-frappe-1:8000
```

## Testing Scenarios

### Scenario 1: Successful Sync

Employee:

```text
Status: Active
Email: exists
Designation: Sales Representative
```

Expected result:

```text
should_sync = true
POST /acorn/users
```

### Scenario 2: Missing Email

Employee:

```text
Status: Active
Email: missing
```

Expected result:

```text
should_sync = false
sync_status = validation_failed
POST /integration-logs
```

### Scenario 3: Inactive Employee

Employee:

```text
Status: Inactive
Email: exists
```

Expected result:

```text
should_sync = false
sync_status = skipped
POST /integration-logs
```

### Scenario 4: Unknown Designation

Employee:

```text
Status: Active
Email: exists
Designation: Unknown Role
```

Expected result:

```text
should_sync = true
learning_pathway = General Employee Onboarding
capability_profile = Workplace Communication
POST /acorn/users
```

## Troubleshooting

### Frappe HR returns 404 in n8n

Check the Frappe URL and Docker network.

Use:

```text
http://frappe:8000/api/resource/Employee
```

or:

```text
http://docker-frappe-1:8000/api/resource/Employee
```

Also ensure the following header is included:

```text
Host: localhost:8000
```

### Frappe HR returns 403

Check that the Frappe API token is correct:

```text
Authorization: token FRAPPE_API_KEY:FRAPPE_API_SECRET
```

### Mock Acorn API returns 401

Check the Bearer token:

```text
Authorization: Bearer demo-acorn-token
```

### Mock Acorn API returns 500

Check the FastAPI terminal logs. Common causes include:

- Missing helper function
- Incorrect endpoint definition
- Invalid request body
- API server not restarted after code changes

### n8n says node was not executed

This is expected when an IF node routes execution down a different branch.

For example:

- If `should_sync = true`, the false branch log node will not execute.
- If `should_sync = false`, the learner sync node will not execute.

## What This Project Demonstrates

This project demonstrates the practical workflow of a SaaS integrations role:

- Reading from a customer-owned source system
- Authenticating API requests
- Understanding source and target schemas
- Mapping fields between systems
- Applying validation before sync
- Routing successful and failed records differently
- Logging integration outcomes
- Using low-code automation with custom JavaScript logic
- Building and testing mock APIs locally

## Interview Summary

A concise way to explain this project:

> I built a local HRIS-to-PLMS integration demo using Frappe HR, n8n, and FastAPI. The workflow retrieves employee records from Frappe HR through authenticated REST API access, validates each employee, maps HRIS fields into a PLMS learner schema, assigns capability profiles based on job designation, and routes valid records to a mock Acorn-style API. Invalid or inactive records are not synced and are instead written to integration logs with clear failure reasons.

## Future Improvements

Potential next steps:

- Add persistent database storage instead of in-memory lists
- Add retry logic for failed API calls
- Add pagination support for larger employee datasets
- Add webhook-triggered sync from Frappe HR
- Add update / deactivate learner logic
- Add dashboard for integration status monitoring
- Export n8n workflow JSON into the repository
- Add automated tests for the FastAPI endpoints

## Disclaimer

This is an independent learning project. It does not use any private Acorn credentials or production APIs. The target PLMS API is a local mock API built for integration practice.
