import time, json, logging
from pathlib import Path

import anthropic
from anthropic import Anthropic
from fastapi import APIRouter, Depends

from app.core.config import settings
from app.core.log import log_llm_call
from app.core.security import require_api_key
from app.core.errors import provider_error_to_status
from app.core.prompting import wrap_user_input
from app.core.pricing import cost_usd
from app.core.tools import RUNNERS, TOOLS

from app.schemas import ChatRequest, ChatResponse, StructuredAnswer, StructuredChatResponse

from collections.abc import Iterator
from fastapi.responses import StreamingResponse

router = APIRouter(tags=["chat"], dependencies=[Depends(require_api_key)])
logger = logging.getLogger(__name__)

client = Anthropic(
    api_key = settings.anthropic_api_key,
    timeout = settings.request_timeout_seconds,
    max_retries = settings.max_retries,
    base_url = settings.provider_base_url
)
SYSTEM_PROMPT = Path(settings.system_prompt_path).read_text(encoding="utf-8")
logger.info(json.dumps({"event": "system_prompt_loaded", "path": settings.system_prompt_path, "chars": len(SYSTEM_PROMPT)}))

MAX_TOOL_ROUNDS = 3


@router.post("/chat", response_model=ChatResponse)
def chat(request: ChatRequest) -> ChatResponse:
    start = time.perf_counter()
    messages: list[dict[str, object]] = [{"role": "user", "content": wrap_user_input(request.prompt)}]
    input_tokens = output_tokens = 0
    tools_used: list[str] = []

    for _ in range(MAX_TOOL_ROUNDS + 1):                  # tool loop (Day 32), capped
        message = client.messages.create(
            model=settings.model_name,
            max_tokens=request.max_tokens,
            system=SYSTEM_PROMPT,
            tools=TOOLS,
            messages=messages,
        )
        input_tokens += message.usage.input_tokens
        output_tokens += message.usage.output_tokens
        if getattr(message, "stop_reason", "end_turn") != "tool_use":
            break
        results = []
        for block in message.content:
            if block.type == "tool_use" and block.name in RUNNERS:
                tools_used.append(block.name)
                output = RUNNERS[block.name](**block.input)            # OUR code runs the tool
                results.append({"type": "tool_result", "tool_use_id": block.id, "content": json.dumps(output)})
        messages += [{"role": "assistant", "content": message.content}, {"role": "user", "content": results}]

    answer = "".join(block.text for block in message.content if block.type == "text")
    latency_ms = int((time.perf_counter() - start) * 1000)
    cost = cost_usd(message.model, input_tokens, output_tokens)

    log_llm_call(
        logger,
        endpoint="/chat",
        model=message.model,
        prompt_chars=len(request.prompt),
        input_tokens=input_tokens,
        output_tokens=output_tokens,
        cost_usd=cost,
        tools_used=tools_used,
        latency_ms=latency_ms,
    )

    return ChatResponse(
        answer=answer,
        model=message.model,
        input_tokens=input_tokens,
        output_tokens=output_tokens,
        cost_usd=cost,
        latency_ms=latency_ms,
        tools_used=tools_used,
    )


@router.post("/chat/structured", response_model=StructuredChatResponse)
def chat_structured(request: ChatRequest) -> StructuredChatResponse:
    """Same assistant, but the reply is JSON matching StructuredAnswer (structured outputs, Day 32)."""
    start = time.perf_counter()
    message = client.messages.parse(
        model=settings.model_name,
        max_tokens=request.max_tokens,
        system=SYSTEM_PROMPT + "\n\nOn this endpoint, put the ANSWER text in `answer` and the DETAILS text in `details`.",
        output_format=StructuredAnswer,
        messages=[{"role": "user", "content": wrap_user_input(request.prompt)}],
    )
    latency_ms = int((time.perf_counter() - start) * 1000)
    cost = cost_usd(message.model, message.usage.input_tokens, message.usage.output_tokens)
    log_llm_call(
        logger,
        endpoint="/chat/structured",
        model=message.model,
        prompt_chars=len(request.prompt),
        input_tokens=message.usage.input_tokens,
        output_tokens=message.usage.output_tokens,
        cost_usd=cost,
        latency_ms=latency_ms,
    )
    return StructuredChatResponse(
        result=message.parsed_output,
        model=message.model,
        input_tokens=message.usage.input_tokens,
        output_tokens=message.usage.output_tokens,
        cost_usd=cost,
        latency_ms=latency_ms,
    )

def sse(event:str, data:dict[str,object]) -> str:
    return f"event: {event}\ndata: {json.dumps(data)}\n\n"

@router.post("/chat/stream")
def chat_stream(request: ChatRequest) -> StreamingResponse:
    def event_generator() -> Iterator[str]:                       # plain generator: FastAPI runs it in a threadpool
        start = time.perf_counter()
        try:
            with client.messages.stream(
                model=settings.model_name,
                max_tokens=request.max_tokens,
                system=SYSTEM_PROMPT,
                messages=[{"role": "user", "content": wrap_user_input(request.prompt)}],
            ) as stream:
                for text in stream.text_stream:                       # each small piece of text as it is generated
                    yield sse("token", {"text": text})
                final = stream.get_final_message()                    # full message, incl. real token usage
        except anthropic.APIError as exc:
            status_code, code, message = provider_error_to_status(exc)
            logger.warning(json.dumps({"event":"provider_error","endpoint":"/chat/stream","code":code}))
            yield sse("error",{"code":code,"message":message,"status":status_code})
            return

        latency_ms = int((time.perf_counter() - start) * 1000)
        cost = cost_usd(final.model, final.usage.input_tokens, final.usage.output_tokens)
        log_llm_call(
            logger,
            endpoint="/chat/stream",
            model=final.model,
            prompt_chars=len(request.prompt),
            input_tokens=final.usage.input_tokens,
            output_tokens=final.usage.output_tokens,
            cost_usd=cost,
            latency_ms=latency_ms
        )


        yield sse("done", {
            "model": final.model,
            "input_tokens": final.usage.input_tokens,
            "output_tokens": final.usage.output_tokens,
            "cost_usd": cost,
            "latency_ms": latency_ms,
        })

    return StreamingResponse(event_generator(), media_type="text/event-stream")