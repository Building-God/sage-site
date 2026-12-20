import asyncio
import json
from types import SimpleNamespace
from unittest.mock import MagicMock

import board_gateway as gateway


def test_remote_intent_gated_on_current_live_status():
    token = "a" * 32
    for nonce, state, replay, expected in [
        (token, "current", False, token), (None, "current", False, None),
        ("unsafe", "current", False, None), (token, "stale", False, None),
        (token, "current", True, None)
    ]:
        client = MagicMock()
        upstream = client.get.return_value.__aenter__.return_value
        upstream.status = 200
        async def data():
            return {"session_mode":"live", "session_id":"private", "replay_running":replay,
                    "evidence_route":{"state":state}, "remote_intent":nonce}
        upstream.json = data
        req = SimpleNamespace(app={"client":client, "audio":SimpleNamespace(available=True)})
        response = asyncio.run(gateway.status(req))
        result = json.loads(response.body)
        assert result["remote_intent"] == expected
        assert "private" not in response.text
        assert response.headers["Cache-Control"] == "no-store"
