# API Contract

**Base URL:** `/api/v1`  
**Content-Type:** `application/json` (unless noted)  
**Auth:** `Authorization: Bearer <access_token>` on protected routes  
**Response header:** `X-Request-ID` on all responses

## Global Conventions

### Success envelope (JSON)

```json
{
  "success": true,
  "data": { },
  "meta": { }
}
```

`meta` is optional (used for pagination on list endpoints).

### Error envelope (JSON)

```json
{
  "success": false,
  "error": {
    "code": "ERROR_CODE",
    "message": "Human-readable message",
    "details": [{ "field": "fieldName", "message": "..." }]
  }
}
```

### Shared enums

| Enum | Values |
|------|--------|
| `user_role` | `admin`, `agent`, `user` |
| `ticket_priority` | `low`, `medium`, `high`, `critical` |
| `ticket_status` | `open`, `in_progress`, `resolved`, `closed`, `cancelled` |

---

## Health

### Endpoint: Liveness check

| | |
|---|---|
| **Method** | `GET` |
| **Path** | `/api/v1/health` |
| **Purpose** | Verify API process is running |
| **Auth** | None |

#### Request

No body or query parameters.

#### Response

```json
{
  "success": true,
  "data": { "status": "ok" }
}
```

#### Validation Rules

None.

#### Error Responses

| Status | Code | When |
|--------|------|------|
| 500 | `INTERNAL_ERROR` | Unhandled server error |

---

### Endpoint: Readiness check

| | |
|---|---|
| **Method** | `GET` |
| **Path** | `/api/v1/health/ready` |
| **Purpose** | Verify API can reach PostgreSQL |
| **Auth** | None |

#### Request

No body or query parameters.

#### Response

```json
{
  "success": true,
  "data": { "status": "ok", "db": "connected" }
}
```

`db` may be `"disconnected"` if Postgres is unavailable.

#### Validation Rules

None.

#### Error Responses

| Status | Code | When |
|--------|------|------|
| 500 | `INTERNAL_ERROR` | Unhandled server error |

---

## Authentication

### Endpoint: Register

| | |
|---|---|
| **Method** | `POST` |
| **Path** | `/api/v1/auth/register` |
| **Purpose** | Create account and return tokens |
| **Auth** | None |

#### Request

```json
{
  "name": "Jane Doe",
  "email": "jane@example.com",
  "password": "Password1"
}
```

#### Response `201`

```json
{
  "success": true,
  "data": {
    "user": {
      "id": "uuid",
      "name": "Jane Doe",
      "email": "jane@example.com",
      "role": "user",
      "createdAt": "2026-07-18T10:00:00Z",
      "updatedAt": "2026-07-18T10:00:00Z"
    },
    "accessToken": "eyJ...",
    "refreshToken": "eyJ..."
  }
}
```

#### Validation Rules

| Field | Rules |
|-------|-------|
| `name` | 2–100 chars; trimmed |
| `email` | Valid email format |
| `password` | 8–128 chars; at least 1 letter and 1 digit |

#### Error Responses

| Status | Code | When |
|--------|------|------|
| 409 | `CONFLICT` | Email already registered |
| 422 | `VALIDATION_ERROR` | Invalid field values |
| 500 | `INTERNAL_ERROR` | Unhandled server error |

---

### Endpoint: Login

| | |
|---|---|
| **Method** | `POST` |
| **Path** | `/api/v1/auth/login` |
| **Purpose** | Authenticate and return tokens |
| **Auth** | None |

#### Request

```json
{
  "email": "jane@example.com",
  "password": "Password1"
}
```

#### Response `200`

Same shape as register `data` (user + `accessToken` + `refreshToken`).

#### Validation Rules

| Field | Rules |
|-------|-------|
| `email` | Valid email format |
| `password` | Required string |

#### Error Responses

| Status | Code | When |
|--------|------|------|
| 401 | `UNAUTHORIZED` | Invalid email or password |
| 422 | `VALIDATION_ERROR` | Invalid field values |
| 500 | `INTERNAL_ERROR` | Unhandled server error |

---

### Endpoint: Refresh tokens

| | |
|---|---|
| **Method** | `POST` |
| **Path** | `/api/v1/auth/refresh` |
| **Purpose** | Issue new access token (and optionally rotated refresh token) |
| **Auth** | None |

#### Request

```json
{
  "refreshToken": "eyJ..."
}
```

#### Response `200`

```json
{
  "success": true,
  "data": {
    "accessToken": "eyJ...",
    "refreshToken": "eyJ..."
  }
}
```

`refreshToken` may be omitted when rotation is not performed.

#### Validation Rules

| Field | Rules |
|-------|-------|
| `refreshToken` | Required, min length 1 |

#### Error Responses

| Status | Code | When |
|--------|------|------|
| 401 | `UNAUTHORIZED` | Invalid or expired refresh token |
| 422 | `VALIDATION_ERROR` | Missing refresh token |
| 500 | `INTERNAL_ERROR` | Unhandled server error |

---

### Endpoint: Logout

| | |
|---|---|
| **Method** | `POST` |
| **Path** | `/api/v1/auth/logout` |
| **Purpose** | Revoke refresh session |
| **Auth** | Bearer required |

#### Request

```json
{
  "refreshToken": "eyJ..."
}
```

`refreshToken` is optional.

#### Response `204`

No body.

#### Validation Rules

None beyond valid Bearer token.

#### Error Responses

| Status | Code | When |
|--------|------|------|
| 401 | `UNAUTHORIZED` | Missing or invalid access token |
| 500 | `INTERNAL_ERROR` | Unhandled server error |

---

### Endpoint: Current user profile

| | |
|---|---|
| **Method** | `GET` |
| **Path** | `/api/v1/auth/me` |
| **Purpose** | Return authenticated user profile |
| **Auth** | Bearer required |

#### Request

No body.

#### Response `200`

```json
{
  "success": true,
  "data": {
    "id": "uuid",
    "name": "Jane Doe",
    "email": "jane@example.com",
    "role": "user",
    "createdAt": "2026-07-18T10:00:00Z",
    "updatedAt": "2026-07-18T10:00:00Z"
  }
}
```

#### Validation Rules

None.

#### Error Responses

| Status | Code | When |
|--------|------|------|
| 401 | `UNAUTHORIZED` | Missing or invalid access token |
| 500 | `INTERNAL_ERROR` | Unhandled server error |

---

## Tickets

### Endpoint: Create ticket

| | |
|---|---|
| **Method** | `POST` |
| **Path** | `/api/v1/tickets` |
| **Purpose** | Create a new support ticket |
| **Auth** | Bearer required |

#### Request

```json
{
  "title": "VPN issue",
  "description": "Cannot connect to office VPN from home.",
  "priority": "high"
}
```

`priority` defaults to `medium` if omitted.

#### Response `201`

```json
{
  "success": true,
  "data": {
    "id": "uuid",
    "title": "VPN issue",
    "description": "Cannot connect to office VPN from home.",
    "priority": "high",
    "status": "open",
    "assignedToId": null,
    "createdById": "uuid",
    "createdAt": "2026-07-18T10:00:00Z",
    "updatedAt": "2026-07-18T10:00:00Z",
    "commentCount": 0
  }
}
```

#### Validation Rules

| Field | Rules |
|-------|-------|
| `title` | 3–200 chars; trimmed |
| `description` | 10–5000 chars; trimmed |
| `priority` | One of `low`, `medium`, `high`, `critical` |

#### Error Responses

| Status | Code | When |
|--------|------|------|
| 401 | `UNAUTHORIZED` | Not authenticated |
| 422 | `VALIDATION_ERROR` | Invalid field values |
| 500 | `INTERNAL_ERROR` | Unhandled server error |

---

### Endpoint: List tickets

| | |
|---|---|
| **Method** | `GET` |
| **Path** | `/api/v1/tickets` |
| **Purpose** | Paginated ticket list with search and filters |
| **Auth** | Bearer required |

#### Request

Query parameters:

| Param | Type | Default | Rules |
|-------|------|---------|-------|
| `page` | int | `1` | ≥ 1 |
| `pageSize` | int | `50` | 1–100 |
| `search` | string | — | Max 200 chars |
| `status` | enum | — | `ticket_status` value |
| `priority` | enum | — | `ticket_priority` value |

Example: `GET /api/v1/tickets?status=open&priority=high&page=1&pageSize=20&search=vpn`

#### Response `200`

```json
{
  "success": true,
  "data": [
    {
      "id": "uuid",
      "title": "VPN issue",
      "description": "...",
      "priority": "high",
      "status": "open",
      "assignedToId": null,
      "createdById": "uuid",
      "createdAt": "2026-07-18T10:00:00Z",
      "updatedAt": "2026-07-18T10:00:00Z",
      "commentCount": 2
    }
  ],
  "meta": {
    "page": 1,
    "pageSize": 20,
    "total": 42,
    "totalPages": 3
  }
}
```

**Visibility:** users see tickets they created or are assigned to; agents/admins see all.

#### Validation Rules

See query parameter table above.

#### Error Responses

| Status | Code | When |
|--------|------|------|
| 401 | `UNAUTHORIZED` | Not authenticated |
| 422 | `VALIDATION_ERROR` | Invalid query params |
| 500 | `INTERNAL_ERROR` | Unhandled server error |

---

### Endpoint: Ticket statistics

| | |
|---|---|
| **Method** | `GET` |
| **Path** | `/api/v1/tickets/stats` |
| **Purpose** | Dashboard counts by status and priority |
| **Auth** | Bearer required |

#### Request

No body or query parameters.

#### Response `200`

```json
{
  "success": true,
  "data": {
    "total": 42,
    "byStatus": { "open": 10, "in_progress": 5, "resolved": 8, "closed": 17, "cancelled": 2 },
    "byPriority": { "low": 5, "medium": 20, "high": 14, "critical": 3 }
  }
}
```

Scoped to visible tickets for the current user's role.

#### Validation Rules

None.

#### Error Responses

| Status | Code | When |
|--------|------|------|
| 401 | `UNAUTHORIZED` | Not authenticated |
| 500 | `INTERNAL_ERROR` | Unhandled server error |

---

### Endpoint: Export my tickets (CSV)

| | |
|---|---|
| **Method** | `GET` |
| **Path** | `/api/v1/tickets/export` |
| **Purpose** | Download CSV of tickets created by the current user |
| **Auth** | Bearer required |

#### Request

No body or query parameters.

#### Response `200`

- **Content-Type:** `text/csv; charset=utf-8`
- **Header:** `Content-Disposition: attachment; filename="my-tickets.csv"`
- **Body:** CSV (not JSON envelope)

Columns: `id`, `title`, `description`, `status`, `priority`, `assigned_to_id`, `created_at`, `updated_at`, `comment_count`

#### Validation Rules

None.

#### Error Responses

| Status | Code | When |
|--------|------|------|
| 401 | `UNAUTHORIZED` | Not authenticated |
| 500 | `INTERNAL_ERROR` | Unhandled server error |

---

### Endpoint: Get ticket by ID

| | |
|---|---|
| **Method** | `GET` |
| **Path** | `/api/v1/tickets/{ticket_id}` |
| **Purpose** | Fetch single ticket detail |
| **Auth** | Bearer required |

#### Request

Path parameter: `ticket_id` (UUID).

#### Response `200`

```json
{
  "success": true,
  "data": {
    "id": "uuid",
    "title": "VPN issue",
    "description": "...",
    "priority": "high",
    "status": "open",
    "assignedToId": null,
    "createdById": "uuid",
    "createdAt": "2026-07-18T10:00:00Z",
    "updatedAt": "2026-07-18T10:00:00Z",
    "commentCount": 2
  }
}
```

#### Validation Rules

`ticket_id` must be a valid UUID.

#### Error Responses

| Status | Code | When |
|--------|------|------|
| 401 | `UNAUTHORIZED` | Not authenticated |
| 404 | `NOT_FOUND` | Ticket missing or not visible |
| 422 | `VALIDATION_ERROR` | Invalid UUID |
| 500 | `INTERNAL_ERROR` | Unhandled server error |

---

### Endpoint: Update ticket title

| | |
|---|---|
| **Method** | `PATCH` |
| **Path** | `/api/v1/tickets/{ticket_id}/title` |
| **Purpose** | Update ticket title |
| **Auth** | Bearer required |

#### Request

```json
{
  "title": "Updated VPN issue"
}
```

#### Response `200`

Updated `TicketResponse` in `data`.

#### Validation Rules

| Field | Rules |
|-------|-------|
| `title` | 3–200 chars; trimmed |

Caller must have edit permission. Ticket must not be `closed` or `cancelled`.

#### Error Responses

| Status | Code | When |
|--------|------|------|
| 401 | `UNAUTHORIZED` | Not authenticated |
| 403 | `FORBIDDEN` | No edit permission |
| 403 | `TICKET_NOT_EDITABLE` | Terminal status |
| 404 | `NOT_FOUND` | Ticket missing or not visible |
| 422 | `VALIDATION_ERROR` | Invalid title |
| 500 | `INTERNAL_ERROR` | Unhandled server error |

---

### Endpoint: Update ticket description

| | |
|---|---|
| **Method** | `PATCH` |
| **Path** | `/api/v1/tickets/{ticket_id}/description` |
| **Purpose** | Update ticket description |
| **Auth** | Bearer required |

#### Request

```json
{
  "description": "Updated details about the VPN problem."
}
```

#### Response `200`

Updated `TicketResponse` in `data`.

#### Validation Rules

| Field | Rules |
|-------|-------|
| `description` | 10–5000 chars; trimmed |

Same edit permission and terminal-state rules as title update.

#### Error Responses

Same as **Update ticket title**.

---

### Endpoint: Update ticket priority

| | |
|---|---|
| **Method** | `PATCH` |
| **Path** | `/api/v1/tickets/{ticket_id}/priority` |
| **Purpose** | Update ticket priority |
| **Auth** | Bearer required |

#### Request

```json
{
  "priority": "critical"
}
```

#### Response `200`

Updated `TicketResponse` in `data`.

#### Validation Rules

| Field | Rules |
|-------|-------|
| `priority` | One of `low`, `medium`, `high`, `critical` |

Same edit permission and terminal-state rules as title update.

#### Error Responses

Same as **Update ticket title**.

---

### Endpoint: Update ticket status

| | |
|---|---|
| **Method** | `PATCH` |
| **Path** | `/api/v1/tickets/{ticket_id}/status` |
| **Purpose** | Transition ticket through workflow |
| **Auth** | Bearer required (admin or agent only) |

#### Request

```json
{
  "status": "in_progress"
}
```

#### Response `200`

Updated `TicketResponse` in `data`.

#### Validation Rules

| Field | Rules |
|-------|-------|
| `status` | Valid `ticket_status` enum |

**Allowed transitions:**

```
open        → in_progress, cancelled
in_progress → resolved, cancelled
resolved    → closed, cancelled
closed      → (none)
cancelled   → (none)
```

Same-status update is a no-op.

#### Error Responses

| Status | Code | When |
|--------|------|------|
| 400 | `INVALID_STATUS_TRANSITION` | Illegal status change |
| 401 | `UNAUTHORIZED` | Not authenticated |
| 403 | `FORBIDDEN` | User role cannot change status |
| 404 | `NOT_FOUND` | Ticket missing or not visible |
| 422 | `VALIDATION_ERROR` | Invalid status value |
| 500 | `INTERNAL_ERROR` | Unhandled server error |

---

### Endpoint: Assign ticket

| | |
|---|---|
| **Method** | `PATCH` |
| **Path** | `/api/v1/tickets/{ticket_id}/assign` |
| **Purpose** | Assign or unassign ticket to agent/admin |
| **Auth** | Bearer required (admin or agent only) |

#### Request

```json
{
  "assignedToId": "uuid"
}
```

Pass `null` to unassign.

#### Response `200`

Updated `TicketResponse` in `data`.

#### Validation Rules

| Field | Rules |
|-------|-------|
| `assignedToId` | UUID or `null` |

Assignee must exist and have role `admin` or `agent`. Ticket must not be terminal.

#### Error Responses

| Status | Code | When |
|--------|------|------|
| 401 | `UNAUTHORIZED` | Not authenticated |
| 403 | `FORBIDDEN` | User role cannot assign; or assignee not agent/admin |
| 403 | `TICKET_NOT_EDITABLE` | Terminal status |
| 404 | `NOT_FOUND` | Ticket or assignee not found |
| 422 | `VALIDATION_ERROR` | Invalid UUID |
| 500 | `INTERNAL_ERROR` | Unhandled server error |

---

## Comments

### Endpoint: List comments

| | |
|---|---|
| **Method** | `GET` |
| **Path** | `/api/v1/tickets/{ticket_id}/comments` |
| **Purpose** | List comments on a visible ticket |
| **Auth** | Bearer required |

#### Request

Path parameter: `ticket_id` (UUID).

#### Response `200`

```json
{
  "success": true,
  "data": [
    {
      "id": "uuid",
      "ticketId": "uuid",
      "message": "We are looking into this.",
      "createdBy": { "id": "uuid", "name": "Agent Smith" },
      "createdAt": "2026-07-18T11:00:00Z"
    }
  ]
}
```

#### Validation Rules

`ticket_id` must be a valid UUID. Caller must have ticket visibility.

#### Error Responses

| Status | Code | When |
|--------|------|------|
| 401 | `UNAUTHORIZED` | Not authenticated |
| 404 | `NOT_FOUND` | Ticket missing or not visible |
| 422 | `VALIDATION_ERROR` | Invalid UUID |
| 500 | `INTERNAL_ERROR` | Unhandled server error |

---

### Endpoint: Add comment

| | |
|---|---|
| **Method** | `POST` |
| **Path** | `/api/v1/tickets/{ticket_id}/comments` |
| **Purpose** | Add comment to a visible ticket |
| **Auth** | Bearer required |

#### Request

```json
{
  "message": "We are looking into this."
}
```

#### Response `201`

```json
{
  "success": true,
  "data": {
    "id": "uuid",
    "ticketId": "uuid",
    "message": "We are looking into this.",
    "createdBy": { "id": "uuid", "name": "Agent Smith" },
    "createdAt": "2026-07-18T11:00:00Z"
  }
}
```

#### Validation Rules

| Field | Rules |
|-------|-------|
| `message` | 1–2000 chars; trimmed; cannot be empty after trim |

#### Error Responses

| Status | Code | When |
|--------|------|------|
| 401 | `UNAUTHORIZED` | Not authenticated |
| 404 | `NOT_FOUND` | Ticket missing or not visible |
| 422 | `VALIDATION_ERROR` | Empty or invalid message |
| 500 | `INTERNAL_ERROR` | Unhandled server error |

---

## Users

### Endpoint: List users (admin)

| | |
|---|---|
| **Method** | `GET` |
| **Path** | `/api/v1/users` |
| **Purpose** | List all users |
| **Auth** | Bearer required (admin only) |

#### Request

No body or query parameters.

#### Response `200`

```json
{
  "success": true,
  "data": [
    {
      "id": "uuid",
      "name": "Admin User",
      "email": "admin@example.com",
      "role": "admin",
      "createdAt": "2026-07-18T10:00:00Z",
      "updatedAt": "2026-07-18T10:00:00Z"
    }
  ]
}
```

#### Validation Rules

None.

#### Error Responses

| Status | Code | When |
|--------|------|------|
| 401 | `UNAUTHORIZED` | Not authenticated |
| 403 | `FORBIDDEN` | Not admin |
| 500 | `INTERNAL_ERROR` | Unhandled server error |

---

### Endpoint: List team members

| | |
|---|---|
| **Method** | `GET` |
| **Path** | `/api/v1/users/team` |
| **Purpose** | List agents/admins for assignment UI |
| **Auth** | Bearer required |

#### Request

No body or query parameters.

#### Response `200`

```json
{
  "success": true,
  "data": [
    {
      "id": "uuid",
      "name": "Agent Smith",
      "role": "agent",
      "isDefault": false
    }
  ]
}
```

#### Validation Rules

None.

#### Error Responses

| Status | Code | When |
|--------|------|------|
| 401 | `UNAUTHORIZED` | Not authenticated |
| 500 | `INTERNAL_ERROR` | Unhandled server error |

---

### Endpoint: Get user by ID

| | |
|---|---|
| **Method** | `GET` |
| **Path** | `/api/v1/users/{user_id}` |
| **Purpose** | Fetch user profile by ID |
| **Auth** | Bearer required (admin or agent) |

#### Request

Path parameter: `user_id` (UUID).

#### Response `200`

`UserResponse` in `data` (same shape as `/auth/me`).

#### Validation Rules

`user_id` must be a valid UUID.

#### Error Responses

| Status | Code | When |
|--------|------|------|
| 401 | `UNAUTHORIZED` | Not authenticated |
| 403 | `FORBIDDEN` | Not admin or agent |
| 404 | `NOT_FOUND` | User not found |
| 422 | `VALIDATION_ERROR` | Invalid UUID |
| 500 | `INTERNAL_ERROR` | Unhandled server error |

---

### Endpoint: Create user (stub)

| | |
|---|---|
| **Method** | `POST` |
| **Path** | `/api/v1/users` |
| **Purpose** | Reserved for future admin user creation |
| **Auth** | Bearer required (admin only) |

#### Request

No body (stub).

#### Response `501`

```json
{
  "success": false,
  "error": {
    "code": "NOT_IMPLEMENTED",
    "message": "This endpoint is not implemented yet",
    "details": []
  }
}
```

#### Validation Rules

N/A — not implemented.

#### Error Responses

| Status | Code | When |
|--------|------|------|
| 401 | `UNAUTHORIZED` | Not authenticated |
| 403 | `FORBIDDEN` | Not admin |
| 501 | `NOT_IMPLEMENTED` | Stub endpoint |

---

### Endpoint: Update user (stub)

| | |
|---|---|
| **Method** | `PATCH` |
| **Path** | `/api/v1/users/{user_id}` |
| **Purpose** | Reserved for future admin user update |
| **Auth** | Bearer required (admin only) |

#### Request / Response / Validation

Same stub behavior as **Create user** — returns `501 NOT_IMPLEMENTED`.

#### Error Responses

| Status | Code | When |
|--------|------|------|
| 401 | `UNAUTHORIZED` | Not authenticated |
| 403 | `FORBIDDEN` | Not admin |
| 501 | `NOT_IMPLEMENTED` | Stub endpoint |

---

### Endpoint: Delete user (stub)

| | |
|---|---|
| **Method** | `DELETE` |
| **Path** | `/api/v1/users/{user_id}` |
| **Purpose** | Reserved for future admin user deletion |
| **Auth** | Bearer required (admin only) |

#### Request / Response / Validation

Same stub behavior as **Create user** — returns `501 NOT_IMPLEMENTED`.

#### Error Responses

| Status | Code | When |
|--------|------|------|
| 401 | `UNAUTHORIZED` | Not authenticated |
| 403 | `FORBIDDEN` | Not admin |
| 501 | `NOT_IMPLEMENTED` | Stub endpoint |

---

## Protected (sample)

### Endpoint: Protected ping

| | |
|---|---|
| **Method** | `GET` |
| **Path** | `/api/v1/protected/ping` |
| **Purpose** | Smoke test for authenticated routing |
| **Auth** | Bearer required |

#### Request

No body.

#### Response `200`

```json
{
  "success": true,
  "data": {
    "message": "ok",
    "userId": "uuid"
  }
}
```

#### Validation Rules

None.

#### Error Responses

| Status | Code | When |
|--------|------|------|
| 401 | `UNAUTHORIZED` | Not authenticated |
| 500 | `INTERNAL_ERROR` | Unhandled server error |

---

## Error Code Reference

| Code | HTTP | Description |
|------|------|-------------|
| `VALIDATION_ERROR` | 422 | Request body or query failed validation |
| `UNAUTHORIZED` | 401 | Missing or invalid authentication |
| `FORBIDDEN` | 403 | Authenticated but not permitted |
| `NOT_FOUND` | 404 | Resource not found (or hidden) |
| `CONFLICT` | 409 | Duplicate or conflicting resource |
| `INVALID_STATUS_TRANSITION` | 400 | Illegal ticket status change |
| `TICKET_NOT_EDITABLE` | 403 | Ticket in terminal state |
| `NOT_IMPLEMENTED` | 501 | Endpoint stub not yet built |
| `INTERNAL_ERROR` | 500 | Unexpected server error |
| `HTTP_ERROR` | varies | Generic HTTP error from framework |

**Interactive docs:** `GET /api/v1/docs` (Swagger UI) when the backend is running.
