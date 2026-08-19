import json
import uuid
from datetime import datetime

from fastapi import HTTPException
from fastapi.responses import StreamingResponse
from langchain_core.messages import HumanMessage

from apis.types import TripPlannerRequest
from chatbot.agent.workflow import graph
from chatbot.database.database import (
    create_or_update_conversation,
    validate_thread_exists,
    save_chat_message,
)

# graph.astream()	Async generator of intermediate results
# stream_mode="values"	Full state at each step
# stream_mode="updates"	State update from each node
# stream_mode="messages"	LLM message/token stream
async def plan_trip(request: TripPlannerRequest):

    # =========================================================
    # 1. Validate query
    # =========================================================

    query = request.query.strip()

    if not query:
        raise HTTPException(
            status_code=400,
            detail="Cannot send empty message",
        )

    # =========================================================
    # 2. Create / validate thread
    # =========================================================

    thread_id = request.thread_id
    thread_created = False

    if not thread_id:
        thread_created = True
        thread_id = str(uuid.uuid4())

    else:
        if not validate_thread_exists(thread_id):
            raise HTTPException(
                status_code=404,
                detail="Thread not found",
            )

    # =========================================================
    # 3. Create / update conversation
    # =========================================================

    try:
        create_or_update_conversation(
            thread_id=thread_id,
            first_message=query,
        )

        save_chat_message(
            thread_id=thread_id,
            role="user",
            content=query,
        )

    except Exception:
        raise HTTPException(
            status_code=500,
            detail="Failed to save conversation",
        )

    # =========================================================
    # 4. Streaming generator
    # =========================================================

    async def generate():

        yield json.dumps({
            "type": "thread",
            "created": thread_created,
            "thread_id": thread_id,
        }) + "\n"

        final_response = None

        try:

            # -------------------------------------------------
            # Run LangGraph
            # -------------------------------------------------

            chat_response = None
            summarizer_response = None

            for chunk in graph.stream(
                {
                    "messages": [HumanMessage(content=query)],
                    "query": query,
                },
                config={
                    "configurable": {
                        "thread_id": thread_id,
                    }
                },
                stream_mode="updates",
                version="v2",
            ):

                update = chunk["data"]

                # -------------------------------------------------
                # Chat node response
                # -------------------------------------------------

                if "chat_node" in update:

                    node_update = update["chat_node"]
                    messages = node_update.get("messages")

                    if messages:
                        last_message = messages[-1]

                        if hasattr(last_message, "content"):
                            chat_response = last_message.content
                        else:
                            chat_response = str(last_message)

                # -------------------------------------------------
                # Summarizer node response
                # -------------------------------------------------

                if "summarizer_node" in update:

                    node_update = update["summarizer_node"]
                    messages = node_update.get("messages")

                    if messages:
                        last_message = messages[-1]

                        if hasattr(last_message, "content"):
                            summarizer_response = last_message.content
                        else:
                            summarizer_response = str(last_message)

            # =====================================================
            # Select final response
            # =====================================================

            final_response = (
                summarizer_response
                if summarizer_response
                else chat_response
            )

            print(
                "final_response:--------------->",
                final_response
            )
    
            # =====================================================
            # Save assistant response
            # =====================================================

            if final_response:

                try:
                    save_chat_message(
                        thread_id=thread_id,
                        role="assistant",
                        content=final_response,
                    )

                except Exception:

                    yield json.dumps({
                        "type": "error",
                        "message": (
                            "Response generated but failed "
                            "to save conversation"
                        ),
                    }) + "\n"

                    return

            # =====================================================
            # Tell frontend we're finished
            # =====================================================

            yield json.dumps({
                "type": "done",
            }) + "\n"

        except Exception:

            import traceback
            traceback.print_exc()

            yield json.dumps({
                "type": "error",
                "message": "Failed to process trip request",
            }) + "\n"

    return StreamingResponse(
        generate(),
        media_type="application/x-ndjson",
    )