# apps/model/response/assess_growth.py
from pydantic import BaseModel
from typing import Dict, List, Union, Optional

class GrowthPredictionResponse(BaseModel):
    predictions: Optional[Dict[str, List[Union[str, float]]]] = None
    db_current_size: Optional[float] = None
    avg_incremental: Optional[float] = None
    findings: Optional[List[str]] = None

    def get_predictions_list(self):
        """Trả về predictions dưới dạng list"""
        if not self.predictions:
            return []
        return [
            {
                'period': period,
                'date': data[0],
                'size': data[1]
            }
            for period, data in self.predictions.items()
        ]
