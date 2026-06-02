from fastapi import FastAPI, HTTPException, Header
from typing import Dict, Any
from datetime import datetime, timezone
from typing import List, Optional
from pydantic import BaseModel

app = FastAPI(title="Mock Acorn API")
ACORN_TOKEN = "demo-acorn-token"

learners = []
integration_logs = []
# In-memory mock database
# key = external_user_id
# value = learner/user profile
MOCK_ACORN_USERS: Dict[str, Dict[str, Any]] = {}

def verify_token(authorization: Optional[str]):
    if authorization != f"Bearer {ACORN_TOKEN}":
        raise HTTPException(status_code=401, detail="Invalid or missing token")

class IntegrationLog(BaseModel):
    source_system: str
    external_user_id: Optional[str] = None
    full_name: Optional[str] = None
    sync_status: str
    reason: Optional[str] = None
    validation_errors: Optional[List[str]] = None

@app.get("/")
def health_check():
    return {
        "status": "ok",
        "message": "Mock Acorn API is running"
    }


@app.post("/acorn/users")
def create_or_update_acorn_user(user: Dict[str, Any]):
    external_user_id = user.get("external_user_id")

    if not external_user_id:
        raise HTTPException(
            status_code=400,
            detail="external_user_id is required"
        )

    now = datetime.now(timezone.utc).isoformat()

    existing_user = MOCK_ACORN_USERS.get(external_user_id)

    if existing_user:
        # Update existing user
        previous_user = existing_user.copy()

        MOCK_ACORN_USERS[external_user_id].update(user)
        MOCK_ACORN_USERS[external_user_id]["updated_at"] = now

        return {
            "status": "success",
            "action": "updated",
            "learner": MOCK_ACORN_USERS[external_user_id],
            "log": {
                "timestamp": now,
                "source_system": user.get("source_system", "unknown"),
                "external_user_id": external_user_id,
                "message": "Existing Acorn user found and updated successfully",
                "previous_record": previous_user
            }
        }

    # Create new user
    new_user = user.copy()
    new_user["created_at"] = now
    new_user["updated_at"] = now

    MOCK_ACORN_USERS[external_user_id] = new_user

    return {
        "status": "success",
        "action": "created",
        "learner": MOCK_ACORN_USERS[external_user_id],
        "log": {
            "timestamp": now,
            "source_system": user.get("source_system", "unknown"),
            "external_user_id": external_user_id,
            "message": "New Acorn user created successfully"
        }
    }


@app.get("/acorn/users")
def list_acorn_users():
    return {
        "status": "success",
        "total_users": len(MOCK_ACORN_USERS),
        "users": list(MOCK_ACORN_USERS.values())
    }


@app.get("/acorn/users/{external_user_id}")
def get_acorn_user(external_user_id: str):
    user = MOCK_ACORN_USERS.get(external_user_id)

    if not user:
        raise HTTPException(
            status_code=404,
            detail="User not found"
        )

    return {
        "status": "success",
        "learner": user
    }
    
@app.post("/integration-logs")
def create_integration_log(
    log: IntegrationLog,
    authorization: Optional[str] = Header(None)
):
    verify_token(authorization)

    log_record = {
        "timestamp": datetime.utcnow().isoformat(),
        "source_system": log.source_system,
        "external_user_id": log.external_user_id,
        "full_name": log.full_name,
        "sync_status": log.sync_status,
        "reason": log.reason,
        "validation_errors": log.validation_errors,
        "status": "logged"
    }

    integration_logs.append(log_record)

    return {
        "status": "success",
        "message": "Integration log recorded",
        "log": log_record
    }