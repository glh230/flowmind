# FlowMind API Documentation

Interactive API docs available at `http://localhost:8000/docs` (Swagger UI) and `http://localhost:8000/redoc`.

## Base URL

```
http://localhost:8000
```

## Authentication

FlowMind uses JWT Bearer tokens.

```bash
# 1. Register
curl -X POST http://localhost:8000/auth/register \
  -H "Content-Type: application/json" \
  -d '{"email":"dev@example.com","username":"devuser","password":"secure123!"}'

# 2. Login
curl -X POST http://localhost:8000/auth/login \
  -H "Content-Type: application/json" \
  -d '{"email":"dev@example.com","password":"secure123!"}'
# Returns: {"access_token": "eyJ...", "token_type": "bearer", "expires_in": 86400}

# 3. Use token in subsequent requests
export TOKEN="eyJ..."
curl http://localhost:8000/auth/me -H "Authorization: Bearer $TOKEN"
```

## Core Endpoints

### Capture a Context

```bash
curl -X POST http://localhost:8000/contexts/ \
  -H "Authorization: Bearer $TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "title": "Fix auth token refresh race condition",
    "project_name": "my-api",
    "branch_name": "fix/auth-token-refresh",
    "open_files": ["src/auth/tokens.py", "tests/test_auth.py", "src/models/user.py"],
    "recent_commands": ["pytest tests/test_auth.py -k refresh", "git diff src/auth/tokens.py"],
    "git_diff_summary": "Modified tokens.py: added mutex lock around refresh logic",
    "linked_issues": [{"id": "247", "title": "Token refresh fails under concurrent load", "url": "https://github.com/org/repo/issues/247"}],
    "notes": "Need to check line 87 — the race window is between read and write of refresh token"
  }'
```

### Resume a Context (Core Feature)

```bash
curl -X POST http://localhost:8000/contexts/{id}/resume \
  -H "Authorization: Bearer $TOKEN"
```

**Response:**
```json
{
  "context_id": "550e8400-e29b-41d4-a716-446655440000",
  "title": "Fix auth token refresh race condition",
  "project_name": "my-api",
  "branch_name": "fix/auth-token-refresh",
  "ai_summary": "You were debugging a race condition in the token refresh endpoint of my-api on the fix/auth-token-refresh branch. The issue (GitHub #247) occurs when two requests simultaneously hit the refresh endpoint — both read the old token before either writes the new one. You've added a mutex lock around the read-write section in tokens.py and were validating it with pytest. The key question was whether the lock scope on line 87 is wide enough to cover the edge case.",
  "ai_next_steps": [
    "Open src/auth/tokens.py and review the mutex lock scope on line 87",
    "Run pytest tests/test_auth.py -k refresh to see current test status",
    "Check git diff to review your pending changes before continuing",
    "Verify the lock handles the expired session edge case (mentioned in issue #247 comments)",
    "Once tests pass, commit with: git commit -m 'fix: add mutex lock for token refresh race condition'"
  ],
  "open_files": ["src/auth/tokens.py", "tests/test_auth.py", "src/models/user.py"],
  "git_diff_summary": "Modified tokens.py: added mutex lock around refresh logic",
  "time_since_capture": "2 hours ago"
}
```

### Flow Analytics

```bash
curl http://localhost:8000/sessions/analytics?period_days=30 \
  -H "Authorization: Bearer $TOKEN"
```

**Response:**
```json
{
  "user_id": "550e8400-e29b-41d4-a716-446655440000",
  "period_days": 30,
  "total_sessions": 47,
  "total_focus_hours": 94.3,
  "avg_session_minutes": 120.4,
  "avg_context_switches_per_session": 2.1,
  "avg_resumption_latency_minutes": 3.2,
  "peak_flow_hour": null,
  "top_projects": [
    {"project": "my-api", "minutes": 2840},
    {"project": "frontend", "minutes": 1200}
  ]
}
```

## Error Responses

| Status | Meaning |
|--------|---------|
| 400 | Bad request / validation error |
| 401 | Not authenticated |
| 403 | Forbidden |
| 404 | Resource not found |
| 409 | Conflict (e.g. duplicate email) |
| 503 | AI service unavailable |

All errors return: `{"detail": "Human-readable message"}`
