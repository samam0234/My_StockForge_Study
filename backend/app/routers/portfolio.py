from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.database import get_db
from app.deps import get_current_user
from app.models import User
from app.schemas import AnalysisResponse, HoldingBody, HoldingOut, HoldingUpdate, PortfolioOut, QuestionBody
from app.services.assistant import ask_about_portfolio
from app.services.llm import LocalModelError
from app.services.market import MarketDataError
from app.services.portfolio import PortfolioError, add_holding, build_portfolio, delete_holding, update_holding

router = APIRouter(prefix="/portfolio", tags=["portfolio"])


def _translate(exc: Exception) -> HTTPException:
    if isinstance(exc, PortfolioError):
        return HTTPException(status_code=exc.status_code, detail=str(exc))
    if isinstance(exc, MarketDataError):
        return HTTPException(status_code=exc.status_code, detail=str(exc))
    raise exc


@router.get("", response_model=PortfolioOut)
def read_portfolio(
    db: Annotated[Session, Depends(get_db)],
    user: Annotated[User, Depends(get_current_user)],
) -> dict:
    return build_portfolio(db, user)


@router.post("/ask", response_model=AnalysisResponse)
def ask_portfolio(
    body: QuestionBody,
    db: Annotated[Session, Depends(get_db)],
    user: Annotated[User, Depends(get_current_user)],
) -> dict:
    try:
        return ask_about_portfolio(db, user, body.question)
    except LocalModelError as exc:
        raise HTTPException(status_code=exc.status_code, detail=str(exc)) from exc


@router.post("/holdings", response_model=HoldingOut, status_code=201)
def create_holding(
    body: HoldingBody,
    db: Annotated[Session, Depends(get_db)],
    user: Annotated[User, Depends(get_current_user)],
) -> dict:
    try:
        return add_holding(db, user, body.symbol, body.quantity, body.avg_price)
    except (PortfolioError, MarketDataError) as exc:
        raise _translate(exc) from exc


@router.put("/holdings/{holding_id}", response_model=HoldingOut)
def edit_holding(
    holding_id: int,
    body: HoldingUpdate,
    db: Annotated[Session, Depends(get_db)],
    user: Annotated[User, Depends(get_current_user)],
) -> dict:
    try:
        return update_holding(db, user, holding_id, body.quantity, body.avg_price)
    except (PortfolioError, MarketDataError) as exc:
        raise _translate(exc) from exc


@router.delete("/holdings/{holding_id}", status_code=204)
def remove_holding(
    holding_id: int,
    db: Annotated[Session, Depends(get_db)],
    user: Annotated[User, Depends(get_current_user)],
) -> None:
    try:
        delete_holding(db, user, holding_id)
    except PortfolioError as exc:
        raise _translate(exc) from exc
