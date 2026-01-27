# apps/model/response/assess_response/assess_detail_data.py
from pydantic import BaseModel
from typing import List, Literal

class AssessDetailData(BaseModel):
    INSTANCE_NAME: str
    METRIC: str
    VALUE: int
    GRAPH: Literal["YES", "NO"]
    PERCENTAGE: float
    INSTANCE_NUMBER: int
    HOST_NAME: str
    VERSION: str
    PARALLEL: Literal["YES", "NO"]
    STATUS: str
    DATABASE_STATUS: str
    ARCHIVER: str

class AssessDetail(BaseModel):
    findings: List[str]
    data: List[AssessDetailData]