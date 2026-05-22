from pathlib import Path

from db import DB

DB_PATH = "data/simple.db"


def main():
    p = Path(DB_PATH)
    if p.exists():
        p.unlink()

    with DB(DB_PATH) as db:
        db.create_table("users", [("id", "INT"), ("name", "TEXT"), ("active", "BOOL")])
        db.insert("users", {"id": 1, "name": "alice", "active": True})
        db.insert("users", {"id": 2, "name": "bob", "active": False})
        db.insert("users", {"id": 3, "name": "carol", "active": True})

        print("all:", db.select("users"))
        print("active=True:", db.select("users", where={"active": True}))
        print("id=2:", db.select("users", where={"id": 2}))

        db.update("users", {"name": "bobby"}, where={"id": 2})
        print("after update id=2:", db.select("users", where={"id": 2}))

        db.update("users", {"name": "a-much-longer-name"}, where={"id": 1})
        print("after grow update id=1:", db.select("users", where={"id": 1}))

        db.delete("users", where={"id": 3})
        print("after delete id=3:", db.select("users"))
        print("tables:", db.list_tables())

    with DB(DB_PATH) as db2:
        print("reopened:", db2.select("users"))


if __name__ == "__main__":
    main()
