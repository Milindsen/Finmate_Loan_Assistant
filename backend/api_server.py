"""FinMate 2.0 synthetic loan workflow API. Start with python api_server.py."""
from pathlib import Path
import os
import time
import uuid

from dotenv import load_dotenv
from flask import Flask, jsonify, request, send_file
from pymongo.errors import PyMongoError
from werkzeug.exceptions import HTTPException

from agents.document_verification_agent import compute_emi
from agents.gemini_conversation_agent import GeminiConversationAgent
from agents.risk_assessment_agent import evaluate
from analytics import report
from demo_data import BY_ID, PROFILES, RATE, STAGES
from utils.database import MemoryStore, MongoStore

load_dotenv(Path(__file__).with_name(".env"))


def payload():
    value = request.get_json(silent=True)
    if not isinstance(value,dict):
        raise ValueError("Send a JSON object.")
    return value


def days_in(value):
    try:
        days = int(str(value))
    except ValueError:
        raise ValueError("Choose a window from 1 to 90 days.") from None
    if not 1 <= days <= 90:
        raise ValueError("Choose a window from 1 to 90 days.")
    return days


def create_app(store=None, agent=None):
    app = Flask(__name__)
    app.config["MAX_CONTENT_LENGTH"] = 8192
    if store is None:
        uri = os.getenv("MONGODB_URI")
        if not uri and os.getenv("REQUIRE_MONGODB","").lower() == "true":
            raise RuntimeError("MONGODB_URI must be configured when REQUIRE_MONGODB=true.")
        store = MongoStore(uri,os.getenv("MONGODB_DB_NAME","finmate_demo")) if uri else MemoryStore()
    agent = agent or GeminiConversationAgent()

    @app.errorhandler(ValueError)
    def bad_input(err):
        return jsonify(error=str(err)),400

    @app.errorhandler(HTTPException)
    def http_error(err):
        return jsonify(error=err.description),err.code

    @app.errorhandler(PyMongoError)
    def unavailable(_):
        return jsonify(error="The demonstration database is temporarily unavailable."),503

    def find(key):
        from flask import abort
        doc = store.get(key)
        if doc is None:
            abort(404,description="Demo application was not found.")
        return doc

    @app.get("/api/health")
    def health():
        store.ping()
        return jsonify(status="ok",storage=store.mode,synthetic=True,gemini_configured=bool(agent.api_key))

    @app.get("/api/profiles")
    def profiles():
        return jsonify(profiles=PROFILES,annual_rate=RATE,synthetic=True)

    @app.post("/api/applications")
    def create():
        body = payload()
        profile_id = body.get("profile_id")
        if not isinstance(profile_id,str) or profile_id not in BY_ID:
            raise ValueError("Select a listed fictional profile.")
        key = request.headers.get("Idempotency-Key")
        if key:
            try:
                key = str(uuid.UUID(key))
            except ValueError:
                raise ValueError("Use a UUID as the idempotency key.") from None
        else:
            key = str(uuid.uuid4())
        now = time.time()
        doc = store.create(dict(id=key,profile_id=profile_id,stage="started",amount=None,tenure=None,
                                annual_rate=RATE,emi=None,status="in_progress",reason=None,created=now,history={"started":now}))
        if doc["profile_id"] != profile_id:
            return jsonify(error="This request key already belongs to a different profile."),409
        return jsonify(doc),201

    @app.get("/api/applications/<key>")
    def get_app(key):
        return jsonify(find(key))

    @app.get("/api/applications/<key>/letter")
    def letter(key):
        from agents.sanction_letter_generator import SanctionLetterGenerator
        doc = find(key)
        if doc["stage"] != "decision" or doc["status"] != "approved":
            return jsonify(error="A letter is available after a simulated approval."),409
        buffer = SanctionLetterGenerator().generate_letter(BY_ID[doc["profile_id"]],doc)
        return send_file(buffer,mimetype="application/pdf",as_attachment=True,
                         download_name=f"FinMate-demo-{doc['id']}.pdf",max_age=0)

    @app.post("/api/applications/<key>/advance")
    def advance(key):
        body = payload()
        target = body.get("stage")
        if target not in STAGES[1:]:
            raise ValueError("Choose a valid next stage.")
        doc = find(key)
        previous = doc["stage"]
        if target in doc["history"]:
            if target=="terms" and (doc["amount"]!=body.get("amount") or doc["tenure"]!=body.get("tenure")):
                return jsonify(error="Terms have already been confirmed with different values."),409
            return jsonify(doc)
        if STAGES.index(target) != STAGES.index(previous)+1:
            return jsonify(error="Complete the preceding stage first."),409
        if target == "terms":
            amount,tenure = body.get("amount"),body.get("tenure")
            if type(amount) is not int or not 10000 <= amount <= 2000000:
                raise ValueError("Choose a whole-rupee amount between 10,000 and 2,000,000.")
            if type(tenure) is not int or not 6 <= tenure <= 72:
                raise ValueError("Choose a whole-month tenure between 6 and 72.")
            doc.update(amount=amount,tenure=tenure,emi=compute_emi(amount,RATE,tenure))
        if target == "decision":
            doc["status"],doc["reason"] = evaluate(BY_ID[doc["profile_id"]],doc["amount"],doc["emi"])
        doc["stage"] = target
        doc["history"][target] = time.time()
        if not store.advance(doc,previous):
            current = find(key)
            if target in current["history"] and (target != "terms" or (current["amount"],current["tenure"]) == (doc["amount"],doc["tenure"])):
                return jsonify(current)
            return jsonify(error="Another request updated this application. Refresh before continuing."),409
        return jsonify(doc)

    @app.get("/api/analytics")
    def analytics():
        return jsonify(report(store,days_in(request.args.get("days",30)),time.time()))

    @app.post("/api/insights")
    def insights():
        aggregate = report(store,days_in(payload().get("days",30)),time.time())
        mode, findings = agent.explain(aggregate)
        return jsonify(mode=mode,insights=findings)

    @app.post("/api/chat")
    def chat():
        body = payload()
        message = body.get("message")
        if not isinstance(message,str) or not 1 <= len(message.strip()) <= 600:
            raise ValueError("Enter a question of 1 to 600 characters.")
        key = body.get("application_id")
        if key is not None and not isinstance(key,str):
            raise ValueError("Invalid application reference.")
        application = find(key) if key else None
        start = time.perf_counter()
        mode, reply = agent.reply(message.strip(),application)
        elapsed = round((time.perf_counter()-start)*1000,2)
        store.log_chat(dict(at=time.time(),latency_ms=elapsed,mode=mode))
        return jsonify(reply=reply,mode=mode,latency_ms=elapsed)

    return app


app = create_app()

if __name__ == "__main__":
    app.run(host="127.0.0.1",port=int(os.getenv("PORT","5000")),debug=False)
