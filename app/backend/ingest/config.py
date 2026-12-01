from typing import Dict, Set
from pydantic import BaseModel

class LinkConfig(BaseModel):
    """
    External API integration parameters. Shared by all.
    """

    valid_sources: Set[str] = {"raindrop", "tumblr", "instapaper"}


class RaindropConfig(LinkConfig):
    """External API integration parameters.

    Attributes:
        client_id: client ID
        client_secret: client secret
        access_token: access token
        limit: limit of results to return
    """

    client_id: str | None = None
    client_secret: str | None = None
    access_token: str | None = None
    limit: int = 50

class TumblrConfig(LinkConfig):
    """External API integration parameters.

    Attributes:
        consumer_key: consumer key
        consumer_secret: consumer secret
        blog_id: blog ID
        limit: limit of results to return
    """

    consumer_key: str | None = None
    consumer_secret: str | None = None
    blog_id: str | None = None
    limit: int = 25


class InstapaperConfig(LinkConfig):
    """External API integration parameters.

    Attributes:
        access token: decrypted access token
        limit: limit of results to return
    """

    access_token: str | None = None
    limit: int = 25

