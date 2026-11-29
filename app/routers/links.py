import uuid
from typing import Any

from fastapi import (APIRouter, Depends, Request)
from sqlalchemy.orm import Session

from app.backend.database.session import create_session
from app.dependencies.parameters import RequestParameters, IngestionParameters
from app.schemas.response import Response
from app.schemas.links import LinkSchema
from app.services.links import LinkService

from app.exceptions import AppError, HTTPExceptionFromAppError

router = APIRouter()

@router.get("/links/")
async def get_links(params: RequestParameters = Depends(), session: Session = Depends(create_session)):
    """Get multiple links."""
    service = LinkService(session)
    try:
        result = service.get_links(params)
        return result
    except AppError as e:
        raise HTTPExceptionFromAppError(e) from e


@router.get("/link/", response_model=Response[LinkSchema])
async def get_link(
    id: uuid.UUID | None = None,
    url: str | None = None,
    params: RequestParameters = Depends(),
    session: Session = Depends(create_session),
):
    """Get a single link."""
    service = LinkService(session)
    try:
        result = service.get_link(id, url, params)
        return result
    except AppError as e:
        raise HTTPExceptionFromAppError(e) from e


@router.post("/links/ingest")
async def ingest(request: Request, session: Session = Depends(create_session)):
    """Ingest links from an API."""
    raw_params = dict(request.query_params)
    
    # Split the sources (a comma separated string) into a list
    sources_raw = raw_params.get("sources", "")
    raw_params["sources"] = [s.strip() for s in sources_raw.split(",")]
    
    params = IngestionParameters(params=raw_params)

    service = LinkService(session)
    try:
        result = service.ingest(params)
        return result
    except AppError as e:
        raise HTTPExceptionFromAppError(e) from e
