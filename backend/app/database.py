"""MongoDB persistence for the application's model fields and query predicates.

SQLAlchemy supplies model metadata and predicate objects only. All reads and
writes go through PyMongo; no SQL engine or SQL server is used.
"""
import os
import re
from functools import lru_cache
from types import SimpleNamespace

from bson.codec_options import CodecOptions
from dotenv import load_dotenv
from pymongo import MongoClient, ReturnDocument
from pymongo.write_concern import WriteConcern
from sqlalchemy.orm import declarative_base
from sqlalchemy.sql import operators as op
from sqlalchemy.sql.elements import BinaryExpression, BooleanClauseList, Grouping, Null, True_, False_

from .config import MSK

load_dotenv()
Base = declarative_base()


class ConcurrentWrite(RuntimeError):
    pass


@lru_cache
def mongo_db():
    uri = os.getenv("MONGODB_URI")
    if not uri:
        raise RuntimeError("MONGODB_URI is required")
    return MongoClient(uri, serverSelectionTimeoutMS=8000).get_database(
        os.getenv("MONGODB_DB", "more_stars"),
        codec_options=CodecOptions(tz_aware=True, tzinfo=MSK),
        write_concern=WriteConcern("majority"),
    )


def filter_document(expression):
    if isinstance(expression, Grouping):
        return filter_document(expression.element)
    if isinstance(expression, BooleanClauseList):
        return {"$and" if expression.operator is op.and_ else "$or":
                [filter_document(part) for part in expression.clauses]}
    if not isinstance(expression, BinaryExpression):
        raise TypeError(f"Unsupported predicate: {type(expression).__name__}")
    field, rhs, operator = expression.left.key, expression.right, expression.operator
    if isinstance(rhs, Null):
        value = None
    elif isinstance(rhs, (True_, False_)):
        value = isinstance(rhs, True_)
    else:
        value = rhs.value
    if operator in (op.eq, op.is_):
        return {field: value}
    if operator in (op.ne, op.is_not):
        if value is None:
            return {field: {"$ne": None}}
        return {field: {"$nin": [value, None]}}
    if operator is op.ilike_op:
        pattern = "".join(".*" if c == "%" else "." if c == "_" else re.escape(c) for c in value)
        return {field: {"$regex": "^" + pattern + "$", "$options": "is"}}
    if operator is op.not_in_op:
        if not value:
            return {}
        if None in value:
            return {field: {"$in": []}}
        # Unlike SQL NOT IN, MongoDB $nin alone also matches missing fields.
        return {field: {"$nin": [*value, None]}}
    comparisons = {op.lt: "$lt", op.le: "$lte", op.gt: "$gt", op.ge: "$gte", op.in_op: "$in"}
    return {field: {comparisons[operator]: value}}


def key_field(model):
    return next(iter(model.__table__.primary_key.columns)).key


class Query:
    def __init__(self, session, entity):
        self.session = session
        self.field = None if isinstance(entity, type) else entity.key
        self.model = entity if self.field is None else entity.class_
        self.filters = []
        self.sort = []
        self.nulls_last = []
        self.maximum = None

    @property
    def collection(self):
        return self.session.database[self.model.__tablename__]

    @property
    def match(self):
        return {"$and": self.filters} if self.filters else {}

    def filter(self, *expressions):
        self.filters.extend(filter_document(part) for part in expressions)
        return self

    def filter_by(self, **values):
        self.filters.append(values)
        return self

    def order_by(self, *fields):
        for field in fields:
            if getattr(field, "modifier", None) in (op.nulls_first_op, op.nulls_last_op):
                if field.modifier is op.nulls_last_op:
                    self.nulls_last.append(field.element.element.key)
                field = field.element
            modifier = getattr(field, "modifier", None)
            self.sort.append((field.element.key if modifier else field.key, -1 if modifier is op.desc_op else 1))
        return self

    def limit(self, number):
        self.maximum = max(0, number)
        return self

    def all(self):
        if self.maximum == 0:
            return []
        if self.nulls_last:
            markers = {f"__null_{name}": {"$eq": [{"$ifNull": [f"${name}", None]}, None]}
                       for name in self.nulls_last}
            sort = {}
            for field, direction in self.sort:
                if field in self.nulls_last:
                    sort[f"__null_{field}"] = 1
                sort[field] = direction
            pipeline = [{"$match": self.match}, {"$set": markers}, {"$sort": sort}]
            if self.maximum is not None:
                pipeline.append({"$limit": self.maximum})
            rows = self.collection.aggregate(pipeline)
        else:
            rows = self.collection.find(self.match, {self.field: 1} if self.field else None)
            if self.sort:
                rows = rows.sort(self.sort)
            if self.maximum is not None:
                rows = rows.limit(self.maximum)
        if self.field:
            return [SimpleNamespace(**{self.field: row.get(self.field)}) for row in rows]
        return [self.session.load(self.model, row) for row in rows]

    def first(self):
        return next(iter(self.limit(1).all()), None)

    def one(self):
        rows = self.limit(2).all()
        if len(rows) != 1:
            raise LookupError("Expected one document")
        return rows[0]

    def count(self):
        return self.collection.count_documents(self.match) if self.maximum is None else (
            self.collection.count_documents(self.match, limit=self.maximum) if self.maximum else 0
        )

    def update(self, values):
        if not self.filters:
            raise ValueError("Bulk update requires filters")
        collection, match = self.collection, self.match
        self.session.operations.append(lambda s: collection.update_many(match, {"$set": values}, session=s))

    def delete(self):
        if not self.filters:
            raise ValueError("Bulk delete requires filters")
        collection, match = self.collection, self.match
        self.session.operations.append(lambda s: collection.delete_many(match, session=s))

    def grouped(self, field, *, sum_field=None, limit=None):
        pipeline = [
            {"$match": self.match},
            {"$group": {"_id": f"${field}", "total": {"$sum": f"${sum_field}" if sum_field else 1}}},
            {"$sort": {"total": -1, "_id": 1}},
        ]
        if limit is not None:
            pipeline.append({"$limit": limit})
        return [(row["_id"], row["total"]) for row in self.collection.aggregate(pipeline)]


class SessionLocal:
    """Tracks changes until commit, with transactions for cross-document writes."""

    def __init__(self):
        self.database = mongo_db()
        self.loaded = {}
        self.pending = []
        self.operations = []

    def __enter__(self):
        return self

    def __exit__(self, *_):
        self.close()

    def event_counts(self, event_type, start, end):
        match = {"event_type": event_type, "created_at": {"$gte": start, "$lt": end}}
        groups = self.database.app_events.aggregate([
            {"$match": match},
            {"$group": {"_id": "$user_id", "count": {"$sum": 1}}},
            {"$group": {"_id": None, "count": {"$sum": "$count"},
                        "unique": {"$sum": {"$cond": [{"$ne": ["$_id", None]}, 1, 0]}}}},
        ])
        totals = next(groups, {"count": 0, "unique": 0})
        return totals["count"], totals["unique"]

    def query(self, entity):
        return Query(self, entity)

    def load(self, model, row):
        fields = {column.key: row.get(column.key) for column in model.__table__.columns}
        instance = model(**fields)
        self.loaded[instance] = fields
        return instance

    def add(self, obj):
        self.pending.append(obj)

    def _apply_row(self, obj, row):
        fields = {column.key: row.get(column.key) for column in obj.__table__.columns}
        for key, value in fields.items():
            setattr(obj, key, value)
        self.loaded[obj] = fields

    def refresh(self, obj):
        field = key_field(type(obj))
        row = self.database[obj.__tablename__].find_one({"_id": getattr(obj, field)})
        if row is None:
            raise LookupError("Document no longer exists")
        self._apply_row(obj, row)

    def _new_document(self, obj):
        result = {}
        for column in obj.__table__.columns:
            name = column.key
            value = getattr(obj, name)
            if name == "id" and column.primary_key and value is None:
                value = self.database["_sequences"].find_one_and_update(
                    {"_id": obj.__tablename__}, {"$inc": {"value": 1}}, upsert=True,
                    return_document=ReturnDocument.AFTER,
                )["value"]
            if value is None and column.default is not None:
                default = column.default
                value = default.arg(None) if default.is_callable else default.arg
            result[name] = value
        return result

    def commit(self):
        operations = list(self.operations)
        inserted = []
        for obj in self.pending:
            values = self._new_document(obj)
            identity = values[key_field(type(obj))]
            if identity is None:
                raise ValueError("Document primary key is required")
            document = {"_id": identity, **values}
            collection = self.database[obj.__tablename__]
            operations.append(lambda s, c=collection, d=document: c.insert_one(d, session=s))
            inserted.append((obj, values))

        changed = []
        for obj, previous in self.loaded.items():
            delta = {key: getattr(obj, key) for key in previous if getattr(obj, key) != previous[key]}
            if not delta:
                continue
            collection = self.database[obj.__tablename__]
            match = {"_id": previous[key_field(type(obj))], **{key: previous[key] for key in delta}}

            def update(session, c=collection, m=match, d=delta):
                if c.update_one(m, {"$set": d}, session=session).matched_count != 1:
                    raise ConcurrentWrite("Stored document changed before commit")

            operations.append(update)
            changed.append((obj, delta))

        if len(operations) == 1:
            operations[0](None)
        elif operations:
            with self.database.client.start_session() as session:
                def apply(transaction):
                    for operation in operations:
                        operation(transaction)

                session.with_transaction(apply, write_concern=WriteConcern("majority"))
        for obj, values in inserted:
            for key, value in values.items():
                setattr(obj, key, value)
            self.loaded[obj] = values
        for obj, delta in changed:
            self.loaded[obj].update(delta)
        self.pending.clear()
        self.operations.clear()

    def rollback(self):
        self.pending.clear()
        self.operations.clear()
        for obj, fields in self.loaded.items():
            for key, value in fields.items():
                setattr(obj, key, value)

    def expire_all(self):
        for obj in list(self.loaded):
            self.refresh(obj)

    def close(self):
        self.pending.clear()
        self.operations.clear()
        self.loaded.clear()

    def guard_promo_reservation(self, code):
        # Capture the revision before counting slots, then check it in the
        # same transaction as the insertion to prevent two users taking one slot.
        collection = self.database.promo_codes
        row = collection.find_one({"_id": code}, {"reservation_revision": 1})
        if row is None:
            raise ConcurrentWrite("Promotion disappeared")

        def claim(session):
            match = {"_id": code, "reservation_revision": row.get("reservation_revision")}
            if collection.update_one(match, {"$inc": {"reservation_revision": 1}}, session=session).matched_count != 1:
                raise ConcurrentWrite("Promotion reservations changed")

        self.operations.append(claim)

    def claim_delivery(self, order, prefix, *, wallet_prepare_at=None):
        progress, status, attempts = (f"{prefix}_{name}" for name in ("in_progress", "status", "attempts"))
        set_fields = {progress: True, attempts: {"$add": [{"$ifNull": [f"${attempts}", 0]}, 1]}}
        if wallet_prepare_at is not None:
            set_fields.update(fragment_status="preparing", fragment_payment_started_at=wallet_prepare_at)
        row = self.database.orders.find_one_and_update(
            {"_id": order.order_id, "status": "paid", progress: {"$in": [False, None]},
             status: {"$nin": ["success", "preparing", "submitted", "review"]}},
            [{"$set": set_fields}],
            return_document=ReturnDocument.AFTER,
        )
        if row is None:
            return False
        self._apply_row(order, row)
        return True
