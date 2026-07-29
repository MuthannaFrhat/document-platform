from pydantic import BaseModel,Field

class JobCreate(BaseModel):
    filename: str = Field(min_length=1)
    operation: str = Field(min_length=1)

class JobResponse(BaseModel):
    id: str
    filename: str
    operation: str
    status: str    