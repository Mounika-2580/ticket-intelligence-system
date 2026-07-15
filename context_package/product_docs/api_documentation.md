# Product Documentation — API Documentation

Area: API | Product: CloudDesk Platform REST API v1

## Authentication
- All requests use a Bearer token: `Authorization: Bearer <API_KEY>`.
- Generate keys under Settings → Developer → API Keys. Keys are shown once.
- Rate limit: 600 requests/min per key (HTTP 429 when exceeded).

## Key endpoints
- `GET /v1/tickets` — list tickets (filters: status, priority, category).
- `POST /v1/tickets` — create a ticket. Body: `{customer, product, description}`.
- `GET /v1/tickets/{id}` — fetch one ticket.
- `PATCH /v1/tickets/{id}` — update status/priority.
- `POST /v1/predict` — return predicted category for a description.

## Request/Response example
```
POST /v1/tickets
{ "customer": "A. Kumar", "product": "CloudDesk", "description": "Cannot log in, AUTH-401" }

200 OK
{ "id": 84701, "category": "Technical issue", "priority": "High", "status": "Open" }
```

## Error format
```
{ "error": { "code": "RATE_LIMIT", "message": "Too many requests", "http": 429 } }
```

## Common API errors
- **API-401:** Missing/invalid API key.
- **API-429:** Rate limit exceeded — back off and retry.
- **API-400:** Malformed request body.
