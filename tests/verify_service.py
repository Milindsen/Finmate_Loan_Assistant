"""Run against an isolated pair of running Flask and MongoDB services.

Creates fictional test applications. The API must use FINMATE_TEST_MONGODB_URI.
"""
import os
from uuid import uuid4

import requests
from pymongo import MongoClient


def verify():
    origin = os.environ["FINMATE_TEST_API"].rstrip("/")
    client = MongoClient(os.environ["FINMATE_TEST_MONGODB_URI"], serverSelectionTimeoutMS=5000)
    collection = client.get_default_database().finmate2_demo_applications

    def request(method, path, status=200, **kwargs):
        response = requests.request(method, origin + "/api" + path, timeout=20, **kwargs)
        assert response.status_code == status, (method, path, response.status_code)
        return response

    try:
        health = request("GET", "/health").json()
        assert health["storage"] == "mongodb"
        assert not health["gemini_configured"], "Run this integration test on a local key-free service."
        before = request("GET", "/analytics?days=1").json()
        for profile, decision in [("mira", "approved"), ("tara", "declined")]:
            key = str(uuid4())
            headers = {"Idempotency-Key": key}
            profile_body = {"profile_id": profile}
            for _ in range(2):
                created = request("POST", "/applications", 201, headers=headers, json=profile_body).json()
                assert created["id"] == key
            route = "/applications/" + key
            request("POST", route + "/advance", 409, json={"stage": "decision"})
            stages = [
                {"stage": "terms", "amount": 100000, "tenure": 12},
                {"stage": "verification"},
                {"stage": "decision"},
            ]
            for data in stages:
                application = request("POST", route + "/advance", json=data).json()
                assert application["stage"] == data["stage"]
            stored = collection.find_one({"_id": key})
            assert stored and stored["status"] == decision
            assert request("GET", route).json() == application
            assert request("POST", route + "/advance", json=stages[-1]).json() == application
            if decision == "approved":
                pdf = request("GET", route + "/letter")
                assert pdf.headers["Content-Type"].startswith("application/pdf")
                assert pdf.content.startswith(b"%PDF-") and b"%%EOF" in pdf.content
            else:
                request("GET", route + "/letter", 409)
            chat = request("POST", "/chat", json={"message": "What is my EMI?", "application_id": key}).json()
            assert chat["reply"] and chat["latency_ms"] >= 0
        after = request("GET", "/analytics?days=1").json()
        for field in ["interactive_applications", "completed", "interactive_chats"]:
            assert after[field] - before[field] == 2, field
        counts = [row["count"] for row in after["funnel"]]
        assert counts == sorted(counts, reverse=True)
        assert request("POST", "/insights", json={"days": 1}).json()["insights"]
        print("Verified both synthetic decisions, PDF access, retry behavior, MongoDB writes, chat and aggregate counts.")
    finally:
        client.close()


if __name__ == "__main__":
    verify()

