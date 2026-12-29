import httpx


def test_responses_are_not_cached(anonymous: httpx.Client) -> None:
    response = anonymous.get("/api/health")

    assert response.json() == {"ok": True}
    assert response.headers["Cache-Control"] == "no-store"
    assert response.headers["X-Content-Type-Options"] == "nosniff"


def test_browser_may_call_api_only_from_allowed_addresses(
    anonymous: httpx.Client,
) -> None:
    allowed = anonymous.get("/api/health", headers={"Origin": "http://localhost:5173"})
    other = anonymous.get(
        "/api/health", headers={"Origin": "https://evil.example.test"}
    )

    assert allowed.headers["Access-Control-Allow-Origin"] == "http://localhost:5173"
    assert allowed.headers["Access-Control-Allow-Credentials"] == "true"
    assert "Access-Control-Allow-Origin" not in other.headers
