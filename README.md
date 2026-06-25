# Student Portal Service

## Overview

Student Portal is a Django REST Framework application designed to manage student enrollment. The project demonstrates common practices used in real-world systems, including authentication, background task processing, audit logging, soft deletion, analytics reporting, API throttling, and Docker-based deployment.

---

# Setup Guide

## Start Services

```bash
docker compose build
```

```bash
docker compose up -d
```

```bash
docker compose logs -f web celery
```
Monitor the logs to retrieve superuser credentials:

---

# API Endpoints

| Method | Endpoint                                 | Description                              | Requirements |
| ------ | ---------------------------------------- | ---------------------------------------- | ------------ |
| POST   | `/api/token/`                            | Obtain JWT access and refresh tokens     | `{"username": "username", "password": "password"}` |
| POST   | `/api/enrollment/students/`              | Create a new student                     | — |
| GET    | `/api/enrollment/students/`              | List enrolled students                   | — |
| DELETE | `/api/enrollment/students/{student_id}/` | Soft delete a student                    | — |
| GET    | `/api/enrollment/regions/analytics/`     | Retrieve student count by region | — |


---

# Business Rules

## Student Age Validation

The enrollment API validates that:

* Date of birth cannot be in the future.
* Grade level must be appropriate for the student's age.

Examples:

| Age     | Allowed Grades   |
| ------- | ---------------- |
| 6 Years | 1st or 2nd Grade |
| 7 Years | 2nd or 3rd Grade |
| 8 Years | 3rd or 4th Grade |

This improve data quality and prevents invalid enrollments.

---

# Features

## Soft Delete Support

Instead of permanently removing student records from the database, the system performs a soft delete by setting an `is_active` flag to `False`, to ensures that the softly-removed students are hidden from API responses.

### Why is this important?

Educational systems require historical records to be available for:

* Reporting
* Student transfer investigations
* Data recovery
---

## Audit Trail

The application automatically records student creation and update activities.

Each audit record contains:

* Action performed (Created / Updated)
* User who performed the action
* Timestamp
* Changed fields metadata

Example:

```json
{
  "action": "Updated",
  "performed_by": "admin_222",
  "performed_at": "2026-06-25 20:09:00",
  "metadata":{
  "first_name": {
    "old_value": "Ahmad",
    "new_value": "Mohammad"
  }},
  }
```

This provides accountability and traceability, which are commonly required in government, educational, and enterprise systems.

---

## API Rate Limiting

The service includes endpoint-specific throttling to be protected against abuse and excessive traffic.

| Type               | Limit              | Description                                                                                      |
| ------------------ | ------------------ | ------------------------------------------------------------------------------------------------ |
| Burst              | 60 requests/minute | A user can make at most 60 requests within a 60-second window. |
| Sustained          | 3000 requests/day  | A user can make at most 3000 requests within a 24-hour period.       |
| Student Creation   | 10 requests/minute | Limits how frequently a user can create new student records.                                     |
| Student Listing    | 30 requests/minute | Limits how frequently a user can retrieve the student list.                                      |
| Regional Analytics | 15 requests/minute | Limits how frequently a user can request regional analytics data.                                |


---

# Unit tests

Run tests with:

```bash
docker compose exec web python manage.py test
```