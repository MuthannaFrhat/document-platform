from pydantic import BaseModel,Field
from typing import Literal
from datetime import datetime


class JobCreate(BaseModel):
    filename: str = Field(min_length=1)
    operation: str = Field(min_length=1)

class JobResponse(BaseModel):
    id: str
    filename: str
    operation: str
    status: str
    created_at: datetime  
    model_config = {
        "from_attributes": True
    }

class JobUpdate(BaseModel):
    status: Literal[
        "Pending",
        "Processing",
        "Completed",
        "Failed"
    ]      