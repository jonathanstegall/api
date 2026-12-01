import uuid

from fastapi import APIRouter, Depends, Request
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
    raw_params["sources"] = [source.strip() for source in sources_raw.split(",")]

    # Separate known common params (explicit fields) from dynamic params
    known_common = {
        "page": raw_params.get("page"),
        "page_size": raw_params.get("page_size"),
        "sources": raw_params["sources"],  # already a list after split
        "order_by": raw_params.get("order_by"), # TODO: move into source-specific
        "search": raw_params.get("search", ""), # TODO: move into source-specific
        "since": raw_params.get("since"),  # TODO: move into source-specific – Pydantic will parse string datetime
        #"collection_id": raw_params.get("collection_id"), # TODO: move into source-specific
    }
    # Remove known keys from raw_params to avoid duplicates in both kwargs and params dict
    dynamic_keys = [key for key in raw_params if key not in known_common]
    dynamic_values = {key: raw_params[key] for key in dynamic_keys}
    # Put dynamic keys into params dict
    known_common["params"] = dynamic_values

    params = IngestionParameters(**known_common)

    service = LinkService(session)
    try:
        result = service.ingest(params)
        return result
    except AppError as e:
        raise HTTPExceptionFromAppError(e) from e
