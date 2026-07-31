from datetime import datetime
from typing import Literal

from pydantic import BaseModel


class JobCreate(BaseModel):
    filename: str
    operation: str


class JobUpdate(BaseModel):
    status: Literal[
        "Pending",
        "Processing",
        "Completed",
        "Failed"
    ]


class JobResponse(BaseModel):
    id: str
    filename: str
    operation: str
    status: str
    created_at: datetime
    summary: str | None = None

    model_config = {
        "from_attributes": True
    }