"""Optional FastAPI surface for the consent-aware analytics store."""

from __future__ import annotations

from faceanalytics_api.analytics import AnalyticsStore, FaceEvent

def create_app(store: AnalyticsStore | None = None):
    """Build the app lazily so the core package works without FastAPI."""
    try:
        from fastapi import FastAPI, HTTPException
        from pydantic import BaseModel, Field
    except ImportError as exc:
        raise RuntimeError("install fastapi and pydantic to use the HTTP app") from exc

    store = store or AnalyticsStore()
    app = FastAPI(title="FaceAnalytics API", docs_url="/docs")

    class EventIn(BaseModel):
        subject_id: str
        label: str
        confidence: float = Field(ge=0, le=1)

    @app.get("/health")
    def health():
        return {"status": "ok", "local_only": True}

    @app.get("/summary")
    def summary():
        return store.summary()

    @app.post("/consent/{subject_id}")
    def grant(subject_id: str):
        store.grant(subject_id)
        return {"consented": True}

    @app.delete("/consent/{subject_id}")
    def revoke(subject_id: str):
        store.revoke(subject_id)
        return {"consented": False}

    @app.post("/events")
    def record(event: EventIn):
        try:
            store.record(FaceEvent(**event.model_dump()))
        except ValueError as exc:
            raise HTTPException(status_code=400, detail=str(exc)) from exc
        return store.summary()

    return app

app = create_app()
