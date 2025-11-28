from pydantic import BaseModel, Field


class AutocompleteRequest(BaseModel):
    code: str
    cursorPosition: int = Field(ge=0)
    language: str = Field(default="python")


class AutocompleteResponse(BaseModel):
    suggestion: str
    rationale: str


