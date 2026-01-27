# applications/model/response/assess_response/resource_usage.py
from pydantic import BaseModel

class ResourceUsage(BaseModel):
    DB_NAME: str
    HOST_NAME: str
    METRIC: str
    CURRENT_VALUE: str
    STATUS: str
    RECOMMEND: str
    DESCRIPTION: str