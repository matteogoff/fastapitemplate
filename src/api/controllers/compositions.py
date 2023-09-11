from fastapi import APIRouter
from pydantic import BaseModel
from typing import Dict
from src.api.models.error import Error


# Create the APIRouter instance for compositions
router = APIRouter(
    prefix="/LinuxWebApp",
    tags=["LinuxWebApp", "Composition"],
    responses={
        '501': {'model': Error},
    },
)

# Define a Pydantic model for the request body of the /composition/[Post] endpoint
class CompositionRequest(BaseModel):
    data: str

# Mock function to generate jobId, workspaceId, and plan output
def generate_mock_results():
    return {
        "jobId": "some_job_id",
        "workspaceId": "some_workspace_id",
        "planOutput": "some_plan_output"
    }

# Mock function to generate JobId
def generate_job_id():
    return {"JobId": "some_job_id"}


@router.post("/", response_model=Dict[str, str])
def create_composition(composition_request: CompositionRequest):
    # You can use composition_request.data here to process the request data if needed
    mock_results = generate_mock_results()
    return mock_results


@router.post("/{workspaceId}/Apply", response_model=Dict[str, str])
def apply_composition(workspaceId: str):
    # You can use workspaceId here to process the request if needed
    mock_job_id = generate_job_id()
    return mock_job_id


@router.get("/{workspaceId}", response_model=Dict[str, str])
def get_composition(workspaceId: str):
    # You can use workspaceId here to fetch the relevant data if needed
    mock_job_id = generate_job_id()
    return mock_job_id


@router.delete("/{workspaceId}", response_model=Dict[str, str])
def delete_composition(workspaceId: str):
    # You can use workspaceId here to delete the relevant data if needed
    mock_job_id = generate_job_id()
    return mock_job_id
