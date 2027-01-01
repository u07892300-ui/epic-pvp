from . import models  # Register model metadata.
from .database import Base, mongo_db


def init_schema():
    db = mongo_db()
    hello = db.client.admin.command("hello")
    if not hello.get("setName") and hello.get("msg") != "isdbgrid":
        raise RuntimeError("MongoDB must support transactions (Atlas or a replica set)")
    for table in Base.metadata.sorted_tables:
        collection = db[table.name]
        for index in table.indexes:
            collection.create_index([(column.key, 1) for column in index.columns], unique=index.unique)
    db.orders.create_index([("status", 1), ("timestamp", -1)])
    db.orders.create_index("payment_invoice_id")
    db.orders.create_index([("user_id", 1), ("timestamp", -1)])
    db.app_events.create_index([("event_type", 1), ("created_at", 1)])
    db.mmk_entries.create_index([("user_id", 1), ("created_at", -1)])
    db.mmk_entries.create_index([("kind", 1), ("status", 1), ("created_at", 1)])
    db.mmk_entries.create_index("sender", name="one_submitted_per_owner_wallet", unique=True,
                                partialFilterExpression={"kind": "purchase", "status": "submitted"})
    db.mmk_entries.create_index("transfer_ref", unique=True, sparse=True)
