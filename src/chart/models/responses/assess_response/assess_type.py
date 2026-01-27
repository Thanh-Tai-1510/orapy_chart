# apps/model/response/assess_response/assess_type.py
from pydantic import BaseModel
from typing import Optional, Union, Literal

class AssessType(BaseModel):
    INSTANCE_NAME: str
    METRIC: str
    VALUE: Union[float, int]
    GRAPH: Literal["YES", "NO"]
    PERCENTAGE: float
    INSTANCE_NUMBER: int
    HOST_NAME: str
    VERSION: str
    PARALLEL: Literal["YES", "NO"]
    STATUS: str
    DATABASE_STATUS: str
    ARCHIVER: str