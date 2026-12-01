import asyncio
import json
import logging
import os
from pathlib import Path
from typing import Any

from .tools import execute_tool


MAX_TOOL_ROUNDS = 4


def _history_to_input(history: list[dict[str, Any]]) -> list[dict[str, Any]]:
    items: list[dict[str, Any]] = []
    for item in history:
        for content in item.get("content") or []:
            text = content.get("text")
            if not text:
                continue
            if content.get("type") == "output_text":
                items.append({"role": "assistant", "content": text})
            elif content.get("type") == "input_text":
                items.append({"role": "user", "content": text})
    return items


def _response_tools(tool_definitions: list[dict[str, Any]]) -> list[dict[str, Any]]:
    normalized: list[dict[str, Any]] = []
    for definition in tool_definitions:
        function = definition.get("function", definition)
        normalized.append(
            {
                "type": "function",
                "name": function["name"],
                "description": function.get("description", ""),
                "parameters": function.get("parameters", {}),
            }
        )
    return normalized


def _run_tool_calls(response: Any, input_items: list[dict[str, Any]]) -> bool:
    calls = [
        item
        for item in response.output
        if getattr(item, "type", None) == "function_call"
    ]
    if not calls:
        return False
    for call in calls:
        tool_result = execute_tool(call.name, call.arguments)
        input_items.append(
            {
                "type": "function_call",
                "call_id": call.call_id,
                "name": call.name,
                "arguments": call.arguments,
            }
        )
        input_items.append(
            {
                "type": "function_call_output",
                "call_id": call.call_id,
                "output": json.dumps(tool_result),
            }
        )
    return True


def run() -> None:
    from azure.ai.agentserver.optimization import (
        OptimizationConfig,
        load_config,
        load_skills_from_dir,
    )
    from azure.ai.agentserver.responses import (
        CreateResponse,
        ResponseContext,
        ResponseEventStream,
        ResponsesAgentServerHost,
        ResponsesServerOptions,
    )
    from azure.ai.agentserver.responses.models import (
        ResponseUsage,
        ResponseUsageInputTokensDetails,
        ResponseUsageOutputTokensDetails,
    )
    from azure.ai.projects import AIProjectClient
    from azure.identity import DefaultAzureCredential

    logging.basicConfig(level=logging.INFO)
    logger = logging.getLogger("enterprise-optimizer-agent")

    config = load_config()
    if config is None:
        config = OptimizationConfig(
            instructions="You are a helpful operations copilot for enterprise operations.",
            model=os.getenv(
                "MODEL_DEPLOYMENT_NAME",
                os.getenv("AZURE_AI_MODEL_DEPLOYMENT_NAME", "gpt-5.4-mini"),
            ),
            source="defaults",
        )
    if not config.skills and config.skills_dir:
        config.skills.extend(load_skills_from_dir(Path(config.skills_dir)))

    endpoint = os.getenv("FOUNDRY_PROJECT_ENDPOINT") or os.getenv(
        "AZURE_AI_PROJECT_ENDPOINT"
    )
    if not endpoint:
        raise EnvironmentError(
            "FOUNDRY_PROJECT_ENDPOINT or AZURE_AI_PROJECT_ENDPOINT must be set."
        )

    model = config.model or os.getenv(
        "MODEL_DEPLOYMENT_NAME",
        os.getenv("AZURE_AI_MODEL_DEPLOYMENT_NAME", "gpt-5.4-mini"),
    )
    instructions = config.compose_instructions()
    tools = _response_tools(config.tool_definitions)
    logger.info(
        "Config source=%s model=%s instructions=%d tools=%d skills=%d",
        config.source,
        model,
        len(instructions),
        len(tools),
        len(config.skills),
    )

    project_client = AIProjectClient(
        endpoint=endpoint,
        credential=DefaultAzureCredential(),
    )
    responses_client = project_client.get_openai_client().responses
    app = ResponsesAgentServerHost(
        options=ResponsesServerOptions(default_fetch_history_count=20)
    )

    @app.response_handler
    async def handler(
        request: CreateResponse,
        context: ResponseContext,
        _cancellation_signal: asyncio.Event,
    ):
        user_input = await context.get_input_text() or "Start an operations review."
        input_items = _history_to_input(await context.get_history())
        input_items.append({"role": "user", "content": user_input})

        response = await asyncio.get_running_loop().run_in_executor(
            None,
            lambda: responses_client.create(
                model=model,
                instructions=instructions,
                input=input_items,
                tools=tools,
                store=False,
            ),
        )
        for _ in range(MAX_TOOL_ROUNDS):
            if not _run_tool_calls(response, input_items):
                break
            response = await asyncio.get_running_loop().run_in_executor(
                None,
                lambda: responses_client.create(
                    model=model,
                    instructions=instructions,
                    input=input_items,
                    tools=tools,
                    store=False,
                ),
            )

        usage = None
        if response.usage:
            usage = ResponseUsage(
                input_tokens=response.usage.input_tokens or 0,
                output_tokens=response.usage.output_tokens or 0,
                total_tokens=response.usage.total_tokens or 0,
                input_tokens_details=ResponseUsageInputTokensDetails(cached_tokens=0),
                output_tokens_details=ResponseUsageOutputTokensDetails(
                    reasoning_tokens=0
                ),
            )

        stream = ResponseEventStream(response_id=context.response_id, request=request)

        async def events():
            yield stream.emit_created()
            yield stream.emit_in_progress()
            message = stream.add_output_item_message()
            yield message.emit_added()
            text = message.add_text_content()
            yield text.emit_added()
            final_text = response.output_text or ""
            yield text.emit_delta(final_text)
            yield text.emit_text_done(final_text)
            yield text.emit_done()
            yield message.emit_done()
            yield stream.emit_completed(usage=usage)

        return events()

    app.run()
