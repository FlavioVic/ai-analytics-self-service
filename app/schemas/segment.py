from pydantic import BaseModel
from typing import Optional

class SegmentBase(BaseModel):
    segment_name: str
    description: Optional[str] = None

class SegmentCreate(SegmentBase):
    pass

class SegmentUpdate(BaseModel):
    segment_name: Optional[str] = None
    description: Optional[str] = None

class Segment(SegmentBase):
    id: int

    model_config = {"from_attributes": True}
