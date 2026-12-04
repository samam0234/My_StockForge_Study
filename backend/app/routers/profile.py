from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.constants import SECTORS
from app.database import get_db
from app.deps import get_current_user
from app.models import User
from app.schemas import ProfileOut, ProfileUpdate

router = APIRouter(prefix="/profile", tags=["profile"])


def _payload(user: User) -> dict:
    profile = user.profile
    return {
        "risk_tolerance": profile.risk_tolerance,
        "investment_horizon": profile.investment_horizon,
        "preferred_sectors": list(profile.preferred_sectors or []),
        "sectors": list(SECTORS),
    }


@router.get("", response_model=ProfileOut)
def read_profile(user: Annotated[User, Depends(get_current_user)]) -> dict:
    return _payload(user)


@router.put("", response_model=ProfileOut)
def update_profile(
    body: ProfileUpdate,
    db: Annotated[Session, Depends(get_db)],
    user: Annotated[User, Depends(get_current_user)],
) -> dict:
    unknown = sorted({sector for sector in body.preferred_sectors if sector not in SECTORS})
    if unknown:
        raise HTTPException(status_code=422, detail="알 수 없는 관심 섹터입니다.")
    profile = user.profile
    profile.risk_tolerance = body.risk_tolerance
    profile.investment_horizon = body.investment_horizon
    profile.preferred_sectors = list(dict.fromkeys(body.preferred_sectors))
    db.commit()
    db.refresh(profile)
    return _payload(user)
