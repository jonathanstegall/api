from datetime import datetime
from typing import List, Optional, Dict, Any

from fastapi import FastAPI
from pydantic import BaseModel, Field, model_validator

from app.config import config

app = FastAPI()


class RequestParameters(BaseModel):
    # these are the parameters that *this* API will support on requests that are made to it
    page: int | None = 1
    page_size: int | None = config.page_size
    order_by: str | None = None
    search: str | None = ""
    saved_date_start: datetime | None = None
    saved_date_end: datetime | None = None


class IngestionParameters(BaseModel):
    # these are the parameters used by the APIs that *this* API is making calls to
    page: Optional[int] = Field(default=1, ge=1) # this is sometimes calculated with offset
    page_size: Optional[int] = None # sometimes this field is called "perpage" or "limit"
    sources: List[str] = Field(default_factory=list)
    params: Dict[str, Any] = Field(default_factory=dict) # holds dynamic source-specific keys

    # TODO: these fields need to be moved to source-specific dicts because they're not shared by all sources
    order_by: Optional[str] = None 
    search: Optional[str] = ""
    since: Optional[datetime] = None

    @model_validator(mode="after")
    def unique_sources(self):
        checked_sources = set()
        unique_sources = []
        for source in self.sources:
            if source not in checked_sources:
                checked_sources.add(source)
                unique_sources.append(source)
        self.sources = unique_sources
        return self
