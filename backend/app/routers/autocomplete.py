from fastapi import APIRouter, status

from schemas.autocomplete import AutocompleteRequest, AutocompleteResponse
from services.autocomplete_service import generate_mock_suggestion

router = APIRouter(tags=["Autocomplete"])


@router.post(
    "/autocomplete",
    response_model=AutocompleteResponse,
    status_code=status.HTTP_200_OK,
)
async def autocomplete_handler(payload: AutocompleteRequest) -> AutocompleteResponse:
    return generate_mock_suggestion(payload)


