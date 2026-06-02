# Troubleshooting Notes

## Frappe HR returned 404 in n8n

Cause: n8n was running inside Docker and could not access Frappe through localhost.

Fix:
- Connected n8n to the Frappe Docker network.
- Used `http://frappe:8000` instead of `http://localhost:8000`.

## Mock Acorn API returned 500

Cause: `verify_token()` was missing from `main.py`.

Fix:
- Added token validation helper function.
- Restarted uvicorn.