
from pydantic import BaseModel


class SegmentBase(BaseModel):
    segment_name: str
    description: str | None = None

class SegmentCreate(SegmentBase):
    pass

class SegmentUpdate(BaseModel):
    segment_name: str | None = None
    description: str | None = None

class Segment(SegmentBase):
    id: int

    model_config = {"from_attributes": True}
