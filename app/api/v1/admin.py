
from fastapi import APIRouter, Depends

from app.api.permissions import require_role
from app.db.models.user import User

router = APIRouter()


@router.get("/dashboard")
def admin_dashboard(
    current_user: User = Depends(require_role("admin")),
):
    return {
        "message": "Welcome to the NEXUS AI Admin Dashboard",
        "admin": current_user.username,
        "roles": [role.name for role in current_user.roles],
    }
