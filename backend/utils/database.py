"""Persistent MongoDB and explicitly ephemeral local demonstration repositories."""
from copy import deepcopy
from threading import RLock
from pymongo import MongoClient


class MemoryStore:
    mode = "memory-demo"

    def __init__(self):
        self.apps = {}
        self.chats = []
        self.lock = RLock()

    def ping(self):
        return True

    def create(self, doc):
        with self.lock:
            self.apps.setdefault(doc["id"], deepcopy(doc))
            return deepcopy(self.apps[doc["id"]])

    def get(self, key):
        with self.lock:
            return deepcopy(self.apps.get(key))

    def advance(self, doc, previous):
        with self.lock:
            if self.apps[doc["id"]]["stage"] != previous:
                return False
            self.apps[doc["id"]] = deepcopy(doc)
            return True

    def log_chat(self, event):
        with self.lock:
            self.chats.append(event)

    def window(self, start, end):
        with self.lock:
            return ([deepcopy(a) for a in self.apps.values() if start <= a["created"] <= end],
                    [dict(c) for c in self.chats if start <= c["at"] <= end])


class MongoStore:
    mode = "mongodb"

    def __init__(self, uri, db_name):
        self.client = MongoClient(uri, serverSelectionTimeoutMS=5000, socketTimeoutMS=10000)
        self.db = self.client.get_default_database(default=db_name)
        self.apps = self.db["finmate2_demo_applications"]
        self.chats = self.db["finmate2_demo_chat_metrics"]
        self.ping()
        self.apps.create_index("created")
        self.chats.create_index("at")

    def ping(self):
        return self.client.admin.command("ping")["ok"] == 1

    def create(self, doc):
        self.apps.update_one({"_id":doc["id"]}, {"$setOnInsert":doc}, upsert=True)
        return self.get(doc["id"])

    def get(self, key):
        return self.apps.find_one({"_id":key}, {"_id":False})

    def advance(self, doc, previous):
        return self.apps.replace_one({"_id":doc["id"],"stage":previous}, doc).matched_count == 1

    def log_chat(self, event):
        self.chats.insert_one(dict(event))

    def window(self, start, end):
        q = {"$gte":start, "$lte":end}
        return list(self.apps.find({"created":q},{"_id":False})), list(self.chats.find({"at":q},{"_id":False}))
