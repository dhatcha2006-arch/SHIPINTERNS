# ShipInterns Backend Architecture & API Specification

## 1. Entity-Relationship Overview

```mermaid
erDiagram
    ROLES ||--o{ USERS : assigns
    USERS ||--o| STUDENTS : has
    USERS ||--o| MENTORS : has
    USERS ||--o| EMPLOYEES : has
    INTERNSHIP_PROGRAMS ||--o{ INTERNSHIP_BATCHES : contains
    STUDENTS ||--o{ INTERNSHIP_APPLICATIONS : submits
    STUDENTS ||--o{ ENROLLMENTS : joins
    INTERNSHIP_BATCHES ||--o{ ENROLLMENTS : includes
    COURSES ||--o{ COURSE_MODULES : contains
    COURSE_MODULES ||--o{ LESSONS : contains
    STUDENTS ||--o{ LESSON_PROGRESS : tracks
    STUDENTS ||--o{ ASSIGNMENT_SUBMISSIONS : submits
    STUDENTS ||--o{ ASSESSMENT_ATTEMPTS : takes
    MENTORS ||--o{ MENTOR_ALLOCATIONS : supervises
    STUDENTS ||--o{ MENTOR_ALLOCATIONS : assigned_to
    STUDENTS ||--o{ GITHUB_SUBMISSIONS : opens
    STUDENTS ||--o{ EVALUATIONS : receives
    STUDENTS ||--o{ CERTIFICATES : earns
```

## 2. Database Tables (31)
- **Identity & RBAC:** `roles`, `users`, `students`, `mentors`, `employees`
- **Internships:** `internship_programs`, `internship_batches`, `internship_applications`, `enrollments`
- **Learning:** `courses`, `course_modules`, `lessons`, `lesson_progress`, `learning_paths`
- **Assessments:** `assignments`, `assignment_submissions`, `assessments`, `questions`, `assessment_attempts`
- **Projects & Collaboration:** `projects`, `project_members`, `mentor_allocations`, `github_submissions`, `meetings`
- **Operations & Analytics:** `attendance`, `daily_reports`, `evaluations`, `feedback`, `certificates`, `notifications`, `audit_logs`

## 3. Role-Permission Matrix

| Endpoint / Capability | Student | Mentor | Admin | Employee (HR) |
| :--- | :---: | :---: | :---: | :---: |
| Register / Login / Profile (`/auth/*`) | Yes | Yes | Yes | Yes |
| Apply for Internships (`/applications`) | Yes | Read | Read | Read |
| Create Programs / Batches / Enrollments | - | - | Yes | - |
| Create Courses / Assignments | - | Yes | Yes | - |
| Submit Assignments / Assessments / PRs | Yes | - | - | - |
| Allocate Mentors (`/mentors/allocate`) | - | Yes | Yes | - |
| Grade Evaluations & Issue Certificates | - | Yes | Yes | - |
| Verify Certificates (`/certificates/verify/<code>`) | Public | Public | Public | Public |
| Admin Overview & Audit Logs | - | - | Yes | - |
| HR Candidate Directory (`/hr/candidates`) | - | - | Yes | Yes |

## 4. Third-Party Integrations
- **Zoom:** Server-to-Server OAuth (`ZOOM_ACCOUNT_ID`, `ZOOM_CLIENT_ID`, `ZOOM_CLIENT_SECRET`) with graceful sandbox fallback when credentials are unset.
- **Google Meet:** Google Calendar API (`GOOGLE_CLIENT_ID`, `GOOGLE_CLIENT_SECRET`, `GOOGLE_REFRESH_TOKEN`) creating events with Meet links.
- **GitHub:** Server-side PR & CI verification (`GITHUB_TOKEN`, `GITHUB_ORG`), never exposed to browser JS.
