# apps/model/response/assess.py
from pydantic import BaseModel
from typing import Optional, List

from chart.models.responses.assess_response.assess_detail_data import AssessDetail
from chart.models.responses.assess_response.assess_type import AssessType
from chart.models.responses.assess_response.resource_usage import ResourceUsage


class AssessModel(BaseModel):
    resource_usage: Optional[List[ResourceUsage]]
    assess_type: Optional[List[AssessType]]
    assess_detail: Optional[AssessDetail]