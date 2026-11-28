import pytest

from faceanalytics_api.analytics import AnalyticsStore, ConsentError, FaceEvent

def test_consent_is_required():
    store = AnalyticsStore()
    with pytest.raises(ConsentError):
        store.record(FaceEvent("alice", "door", 0.9))

def test_summary_aggregates_events():
    store = AnalyticsStore(["alice"])
    store.record(FaceEvent("alice", "door", 0.8))
    store.record(FaceEvent("alice", "door", 1.0))
    assert store.summary() == {
        "events": 2,
        "labels": {"door": 2},
        "subjects": {"alice": 2},
        "mean_confidence": 0.9,
    }

def test_revoke_drops_events():
    store = AnalyticsStore(["alice"])
    store.record(FaceEvent("alice", "door", 0.5))
    store.revoke("alice")
    assert store.summary()["events"] == 0
