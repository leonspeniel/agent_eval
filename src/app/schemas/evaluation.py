from typing import Any, Dict, List, Optional
from pydantic import BaseModel, Field


class EvalRequest(BaseModel):
    project_id: Optional[str] = Field(None, description="GCP Project ID. Overrides environment settings.")
    location: Optional[str] = Field(None, description="Vertex AI Location region.")
    bucket_uri: Optional[str] = Field(None, description="GCS Bucket for output log data.")
    experiment_name: Optional[str] = Field(None, description="Vertex AI Experiment name.")


class EvalResponse(BaseModel):
    experiment_name: str = Field(..., description="The name of the Vertex Experiment used.")
    experiment_run_name: str = Field(..., description="The specific tracking run name generated.")
    dataset_size: int = Field(..., description="The size of the evaluation dataset.")
    summary_metrics: Dict[str, Any] = Field(
        default_factory=dict, 
        description="Aggregated summary results (e.g. means) of each metric."
    )
    details: List[Dict[str, Any]] = Field(
        default_factory=list, 
        description="The tabular row-by-row results showing each prompt, trajectory, and computed metric scores."
    )
