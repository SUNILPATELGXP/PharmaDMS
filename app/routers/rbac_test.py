from fastapi import APIRouter, Depends

from app.core.permissions import require_roles
from app.models import User

router = APIRouter(prefix="/rbac", tags=["RBAC Testing"])


@router.get("/admin-only")
def admin_only(
    current_user: User = Depends(require_roles("Admin"))
):
    return {
        "message": "Welcome Admin!",
        "user": current_user.name
    }


@router.get("/initiator-only")
def initiator_only(
    current_user: User = Depends(require_roles("Initiator"))
):
    return {
        "message": "Welcome Initiator!",
        "user": current_user.name
    }


@router.get("/hod-only")
def hod_only(
    current_user: User = Depends(require_roles("HOD"))
    ):
    return {
        "message": "Welcome HOD!",
        "user": current_user.name
    }


@router.get("/qa-only")
def qa_only(
    current_user: User = Depends(require_roles("QA"))
):
    return {
        "message": "Welcome QA!",
        "user": current_user.name
    }


@router.get("/admin-or-qa")
def admin_or_qa(
    current_user: User = Depends(
        require_roles("Admin", "QA")
    )
):
    return {
        "message": "Access granted",
        "user": current_user.name,
        "roles": current_user.role.name
    }