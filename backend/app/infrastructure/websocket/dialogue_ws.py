"""WebSocket handler for real-time dialogue sessions.

This is registered as a raw ASGI WebSocket endpoint on /ws/dialogue.
"""
import json
import base64

from fastapi import WebSocket, WebSocketDisconnect

from app.core.security import decode_token
from app.domain.services.dialogue_service import dialogue_service


async def dialogue_websocket_handler(websocket: WebSocket):
    """Handle a single WebSocket connection for real-time dialogue.

    Protocol (client → server):
      {"type": "start_session", "payload": {"scenario_id": "..."}}
      {"type": "audio_chunk", "payload": {"data": "<base64>"}}
      {"type": "stop_speaking", "payload": {}}
      {"type": "end_session", "payload": {}}
      {"type": "ping", "payload": {}}

    Protocol (server → client):
      {"type": "session_created", "payload": {...}, "sessionId": "..."}
      {"type": "transcript", "payload": {"text": "..."}, "sessionId": "..."}
      {"type": "ai_response", "payload": {"text": "...", "corrections": [...]}, "sessionId": "..."}
      {"type": "audio_ready", "payload": {"audioUrl": "...", "audioData": "<base64>"}, "sessionId": "..."}
      {"type": "correction", "payload": {"corrections": [...]}, "sessionId": "..."}
      {"type": "session_status", "payload": {"sessionStatus": "..."}, "sessionId": "..."}
      {"type": "error", "payload": {"message": "...", "code": "..."}, "sessionId": "..."}
    """
    await websocket.accept()

    # Extract token from query params
    token = websocket.query_params.get("token")
    user_id = None

    if token:
        try:
            payload = decode_token(token)
            user_id = payload.get("sub")
        except Exception:
            await websocket.send_json({
                "type": "error",
                "payload": {"message": "Invalid token", "code": "AUTH_FAILED"},
                "timestamp": 0,
                "sessionId": "",
            })
            await websocket.close(code=4001)
            return

    session_id = None
    audio_buffer: list[bytes] = []

    try:
        while True:
            raw = await websocket.receive_text()
            try:
                msg = json.loads(raw)
            except json.JSONDecodeError:
                continue

            msg_type = msg.get("type", "")
            msg_payload = msg.get("payload", {})

            if msg_type == "ping":
                await websocket.send_json({
                    "type": "pong",
                    "payload": {},
                    "timestamp": 0,
                    "sessionId": session_id or "",
                })

            elif msg_type == "start_session":
                scenario_id = msg_payload.get("scenario_id")
                scenario = None

                if scenario_id:
                    from app.infrastructure.persistence.models.dialogue import Scenario
                    from app.infrastructure.persistence.database import async_session_factory
                    from sqlalchemy import select
                    from uuid import UUID

                    async with async_session_factory() as db:
                        result = await db.execute(select(Scenario).where(Scenario.id == UUID(scenario_id)))
                        s = result.scalar_one_or_none()
                        if s:
                            scenario = {
                                "id": str(s.id),
                                "title": s.title,
                                "category": s.category,
                                "cefr_level": s.cefr_level,
                                "ai_role_desc": s.ai_role_desc,
                                "user_role_desc": s.user_role_desc,
                                "setting": s.setting_json,
                            }

                import uuid
                session_id = str(uuid.uuid4())

                # Create conversation in DB
                from uuid import UUID as UuidType
                from app.infrastructure.persistence.models.dialogue import Conversation
                from app.infrastructure.persistence.database import async_session_factory

                async with async_session_factory() as db:
                    conv = Conversation(
                        user_id=UuidType(user_id) if user_id else UuidType("00000000-0000-0000-0000-000000000000"),
                        scenario_id=UuidType(scenario_id) if scenario_id else None,
                        title=scenario.get("title", "Free Talk") if scenario else "Free Talk",
                    )
                    db.add(conv)
                    await db.flush()
                    conversation_id = conv.id

                dialogue_service.create_session(
                    session_id=session_id,
                    conversation_id=conversation_id,
                    user_id=UuidType(user_id) if user_id else UuidType("00000000-0000-0000-0000-000000000000"),
                    scenario=scenario,
                    user_profile={"cefr_level": "B1"},
                )

                await websocket.send_json({
                    "type": "session_created",
                    "payload": {
                        "sessionId": session_id,
                        "conversationId": str(conversation_id),
                        "scenario": scenario,
                        "openingLine": scenario.get("opening_line") if scenario else "Hi! How are you today?",
                    },
                    "timestamp": 0,
                    "sessionId": session_id,
                })

            elif msg_type == "audio_chunk":
                data_b64 = msg_payload.get("data", "")
                if data_b64:
                    try:
                        audio_buffer.append(base64.b64decode(data_b64))
                    except Exception:
                        pass

            elif msg_type == "stop_speaking":
                if session_id and audio_buffer:
                    combined_audio = b"".join(audio_buffer)
                    audio_buffer.clear()

                    result = await dialogue_service.process_audio_turn(session_id, combined_audio)

                    if "error" in result:
                        await websocket.send_json({
                            "type": "error",
                            "payload": {"message": result["error"], "code": result.get("code", "")},
                            "timestamp": 0,
                            "sessionId": session_id,
                        })
                    else:
                        # Save messages to DB
                        from app.infrastructure.persistence.database import async_session_factory
                        from app.infrastructure.persistence.repositories.conversation_repo import ConversationRepository

                        async with async_session_factory() as db:
                            repo = ConversationRepository(db)
                            conv_uuid = dialogue_service.get_session(session_id).conversation_id

                            # User message
                            await repo.add_message(
                                conversation_id=conv_uuid,
                                role="user",
                                content=result["transcript"],
                                sequence_num=result["message_count"] - 1,
                            )
                            # AI message
                            await repo.add_message(
                                conversation_id=conv_uuid,
                                role="assistant",
                                content=result["ai_text"],
                                sequence_num=result["message_count"],
                                correction_json=result.get("corrections"),
                            )

                        # Send transcript
                        await websocket.send_json({
                            "type": "transcript",
                            "payload": {"text": result["transcript"]},
                            "timestamp": 0,
                            "sessionId": session_id,
                        })

                        # Send AI response
                        await websocket.send_json({
                            "type": "ai_response",
                            "payload": {
                                "text": result["ai_text"],
                                "corrections": result.get("corrections", []),
                            },
                            "timestamp": 0,
                            "sessionId": session_id,
                        })

                        # Send corrections separately if any
                        if result.get("corrections"):
                            await websocket.send_json({
                                "type": "correction",
                                "payload": {"corrections": result["corrections"]},
                                "timestamp": 0,
                                "sessionId": session_id,
                            })

                        # Send audio
                        if result.get("audio_bytes"):
                            await websocket.send_json({
                                "type": "audio_ready",
                                "payload": {
                                    "audioData": base64.b64encode(result["audio_bytes"]).decode(),
                                    "sessionStatus": "playing",
                                },
                                "timestamp": 0,
                                "sessionId": session_id,
                            })

            elif msg_type == "end_session":
                if session_id:
                    summary = await dialogue_service.end_session_and_assess(session_id)
                    await websocket.send_json({
                        "type": "session_status",
                        "payload": {
                            "sessionStatus": "ended",
                            "summary": summary,
                        },
                        "timestamp": 0,
                        "sessionId": session_id,
                    })
                session_id = None

    except WebSocketDisconnect:
        if session_id:
            dialogue_service.end_session(session_id)
    except Exception:
        if session_id:
            dialogue_service.end_session(session_id)
