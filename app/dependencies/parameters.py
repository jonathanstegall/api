from datetime import datetime
from typing import Any, List, Dict

from fastapi import FastAPI
from pydantic import BaseModel, model_validator

from app.config import config

app = FastAPI()


class RequestParameters(BaseModel):
    page: int | None = 1
    page_size: int | None = config.page_size
    order_by: str | None = None
    search: str | None = ""
    saved_date_start: datetime | None = None
    saved_date_end: datetime | None = None


class IngestionParameters(BaseModel):
    params: Dict[str, Any]
    numeric_params: List = ["page", "page_size", "limit", "offset", "perpage", "since", "collectionId"]

    @model_validator(mode="after")
    def normalize_numeric_params(self):
        for key in self.numeric_params:
            if key in self.params:
                val = self.params[key]
                if val is not None and isinstance(val, str):
                    try:
                        self.params[key] = int(val)
                    except ValueError:
                        pass  # keep as string if conversion fails
        return self

    @model_validator(mode="after")
    def unique_sources(self):
        seen = set()
        unique_sources = []
        self.params["sources"] = [s.strip() for s in self.params["sources"].split(",")]
        for s in self.params["sources"]:
            if s not in seen:
                seen.add(s)
                unique_sources.append(s)
        self.params["sources"] = unique_sources
        return self
