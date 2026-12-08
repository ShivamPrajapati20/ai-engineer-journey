from pydantic import BaseModel, Field, field_validator

class ChatRequest(BaseModel):
    prompt: str = Field(min_length=1, max_length=8000)
    max_tokens: int = Field(default=512, ge=1, le=4096)
    temperature: float = Field(default=0.7, ge=0.0, le=2.0)

    @field_validator("prompt")
    @classmethod
    def strip_and_check(cls, v: str) -> str:
        v = v.strip()
        if not v:
            raise ValueError("prompt must not be empty or only spaces")
        return v

class ChatResponse(BaseModel):
    answer: str
    model: str
    input_tokens: int
    output_tokens: int
    cost_usd: float
    latency_ms: int
    tools_used: list[str] = []


class StructuredAnswer(BaseModel):
    """The JSON shape the model must fill on /chat/structured (enforced by structured outputs)."""
    answer: str = Field(description="The direct answer in one or two sentences, or \"I don't know.\" plus what is missing")
    details: str = Field(description="Only what is needed to act on the answer, or \"None\"")
    knows: bool = Field(description="False when the answer is \"I don't know.\"")


class StructuredChatResponse(BaseModel):
    result: StructuredAnswer
    model: str
    input_tokens: int
    output_tokens: int
    cost_usd: float
    latency_ms: int

