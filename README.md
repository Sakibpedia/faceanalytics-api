# FaceAnalytics API

Local, consent-gated face analytics service with a FastAPI interface and an in-memory event store.

Part of the **Vision Labs** collection: small, auditable, local-first computer-vision tools.

## Consent, privacy and scope

This project is **local-first** and designed for images you are allowed to process.
It does not scrape the web, identify strangers, or upload data anywhere.

- Use only with informed, revocable consent from every subject.
- Keep embeddings and metadata on hardware you control.
- Run `face-bias-audit` before using any threshold on real people.
- Do not use this project for covert surveillance, law-enforcement targeting,
  or decisions that affect a person's rights, safety, or access to services.

## Install

```bash
pip install -e ".[test]"
```

## Quick start

```python
from faceanalytics_api.analytics import AnalyticsStore, FaceEvent

store = AnalyticsStore(consented=["alice"])
store.record(FaceEvent("alice", "entrance", 0.94))
print(store.summary())
```

### HTTP service

`faceanalytics_api/app.py` exposes `create_app(store)`, which builds a FastAPI
application with `GET /health`, `GET /summary`, `POST /consent/{subject_id}`,
`DELETE /consent/{subject_id}` and `POST /events`.

```bash
uvicorn faceanalytics_api.app:app --host 127.0.0.1 --port 8000
```

The HTTP layer never performs recognition itself; it only records events
produced by your own local pipeline, and refuses unconsented subjects.

## Test

```bash
pytest -q
```

## License

MIT — see [LICENSE](LICENSE).
