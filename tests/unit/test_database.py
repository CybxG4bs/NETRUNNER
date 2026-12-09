from netrunner.storage.database import MIGRATIONS, Database


def test_migrate_is_idempotent(tmp_path):
    with Database(tmp_path / "t.db") as db:
        assert db.schema_version == 0
        db.migrate()
        db.migrate()
        assert db.schema_version == len(MIGRATIONS)

def test_record_and_read_activity(tmp_path):
    with Database(tmp_path / "t.db") as db:
        db.migrate()
        db.record_activity("a", "primeiro")
        db.record_activity("b", "segundo", level="warning")
        rows = db.recent_activity(10)
        assert[r["message"] for r in rows] == ["segundo", "primeiro"]

def test_sql_injection_is_insert(tmp_path):
    with Database(tmp_path / "t.db") as db:
        db.migrate()
        db.record_activity("x", "'); DROP TABLE activity;--")
        assert db.recent_activity()[0]["message"] == "'); DROP TABLE activity;--"