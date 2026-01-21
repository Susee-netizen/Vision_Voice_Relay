from fastapi import FastAPI, WebSocket, WebSocketDisconnect
import uuid
import json

app = FastAPI()

clients = {}   # client_id -> websocket
pairs = {}     # client_id -> paired_client_id


@app.websocket("/ws")
async def websocket_endpoint(websocket: WebSocket):
    await websocket.accept()

    client_id = str(uuid.uuid4())[:8]
    clients[client_id] = websocket

    # Send assigned client ID
    await websocket.send_json({
        "type": "client_id",
        "client_id": client_id
    })

    print(f"🆔 Client connected: {client_id}")

    try:
        while True:
            data = await websocket.receive_text()
            msg = json.loads(data)
            msg_type = msg.get("type")

            # ---------- Pair request ----------
            if msg_type == "pair":
                target = msg.get("target_id")

                if target in clients:
                    pairs[client_id] = target
                    pairs[target] = client_id

                    await websocket.send_json({
                        "type": "paired",
                        "with": target
                    })

                    await clients[target].send_json({
                        "type": "paired",
                        "with": client_id
                    })

                    print(f"🔗 Paired {client_id} ↔ {target}")

                else:
                    await websocket.send_json({
                        "type": "error",
                        "message": "Target client not found"
                    })

            # ---------- Relay everything else ----------
            else:
                target = pairs.get(client_id)
                if target and target in clients:
                    await clients[target].send_json(msg)

    except WebSocketDisconnect:
        print(f"❌ Client disconnected: {client_id}")
        clients.pop(client_id, None)

        paired = pairs.pop(client_id, None)
        if paired:
            pairs.pop(paired, None)

if __name__ == "__main__":
    import os
    import uvicorn

    uvicorn.run(
        "main:app",
        host="0.0.0.0",
        port=int(os.environ.get("PORT", 8080))
    )
