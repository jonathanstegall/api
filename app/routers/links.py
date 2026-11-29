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
    
    query_params = request.query_params
    # create IngestionRequest (normalization will be done by model validator)
    query_params = {}
    for key, value in request.query_params.items():
        query_params[key] = value

    query_sources = query_params.get("sources", "")
    query_params["sources"] = [s.strip() for s in query_sources.split(",")]

    params = IngestionParameters(params=query_params)

    service = LinkService(session)
    try:
        result = service.ingest(params)
        return result
    except AppError as e:
        raise HTTPExceptionFromAppError(e) from e
