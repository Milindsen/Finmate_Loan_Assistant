import json
import os
import time
import unittest
import uuid
from unittest.mock import Mock, patch

from agents.document_verification_agent import compute_emi
from agents.gemini_conversation_agent import GeminiConversationAgent
from agents.risk_assessment_agent import evaluate
from analytics import metrics, report
from api_server import create_app
from demo_data import BY_ID
from utils.database import MemoryStore


class WorkflowTests(unittest.TestCase):
    def setUp(self):
        self.store = MemoryStore()
        self.agent = GeminiConversationAgent()
        self.agent.api_key = None
        self.api = create_app(self.store,self.agent).test_client()

    def begin(self, profile="mira", key=None):
        response = self.api.post("/api/applications",json={"profile_id":profile},
                                 headers={"Idempotency-Key":key} if key else {})
        self.assertEqual(response.status_code,201)
        return response.json["id"]

    def step(self,key,stage,**extra):
        return self.api.post(f"/api/applications/{key}/advance",json=dict(stage=stage,**extra))

    def test_end_to_end_for_both_decisions(self):
        for profile,status in [("mira","approved"),("tara","declined")]:
            key = self.begin(profile)
            terms = self.step(key,"terms",amount=100000,tenure=24)
            self.assertEqual(terms.json["emi"],4660)
            self.assertEqual(self.step(key,"verification").json["stage"],"verification")
            decision = self.step(key,"decision").json
            self.assertEqual(decision["status"],status)
            self.assertEqual(self.api.get("/api/applications/"+key).json["history"],decision["history"])
            self.assertEqual(self.step(key,"decision").json,decision)
        stats = self.api.get("/api/analytics?days=1").json
        self.assertEqual(stats["applications"],2)
        self.assertEqual(stats["completed"],2)
        self.assertEqual(stats["completion_rate"],100)

    def test_input_and_stage_order(self):
        self.assertEqual(self.api.post("/api/applications",json={"profile_id":"not-listed"}).status_code,400)
        key = self.begin()
        self.assertEqual(self.step(key,"decision").status_code,409)
        for amount, months in [(True,24),(5,18),(10000,100),(10000,24.5)]:
            self.assertEqual(self.step(key,"terms",amount=amount,tenure=months).status_code,400)
        self.assertEqual(self.step(key,"something").status_code,400)
        self.assertEqual(self.api.get("/api/applications/unknown").status_code,404)
        self.assertEqual(self.api.get("/api/analytics?days=nan").status_code,400)
        self.assertEqual(self.api.post("/api/chat",json={"message":" "}).status_code,400)

    def test_letter_eligibility_and_pdf(self):
        for profile in ("mira","tara"):
            key = self.begin(profile)
            route = f"/api/applications/{key}/letter"
            self.assertEqual(self.api.get(route).status_code,409)
            self.step(key,"terms",amount=100000,tenure=24)
            self.step(key,"verification")
            self.step(key,"decision")
            response = self.api.get(route)
            if profile=="tara":
                self.assertEqual(response.status_code,409)
            else:
                self.assertEqual(response.status_code,200)
                self.assertEqual(response.mimetype,"application/pdf")
                self.assertIn("attachment",response.headers["Content-Disposition"])
                self.assertTrue(response.data.startswith(b"%PDF-"))

    def test_create_and_terms_retry(self):
        request_key = str(uuid.uuid4())
        key = self.begin(key=request_key)
        self.assertEqual(key,self.begin(key=request_key))
        self.assertEqual(len(self.store.apps),1)
        self.assertEqual(self.api.post("/api/applications",json={"profile_id":"tara"},
                                      headers={"Idempotency-Key":request_key}).status_code,409)
        response = self.step(key,"terms",amount=100000,tenure=24)
        self.assertEqual(self.step(key,"terms",amount=100000,tenure=24).json,response.json)
        self.assertEqual(self.step(key,"terms",amount=100000,tenure=12).status_code,409)

    def test_local_chat_and_insights(self):
        key = self.begin()
        self.step(key,"terms",amount=100000,tenure=24)
        response = self.api.post("/api/chat",json={"message":"What is my EMI?","application_id":key})
        self.assertEqual(response.json["mode"],"local")
        self.assertIn("4,660",response.json["reply"])
        self.assertGreaterEqual(response.json["latency_ms"],0)
        stats = self.api.get("/api/analytics?days=1").json
        self.assertEqual(stats["interactive_chats"],1)
        self.assertEqual(stats["interactive_local_messages"],1)
        self.assertEqual(stats["chat_messages"],1)
        self.assertEqual(stats["abandoned"],0)
        self.assertNotIn("message",self.store.chats[0])
        insights = self.api.post("/api/insights",json={"days":1}).json
        self.assertEqual(insights["insights"],stats["insights"])

    def test_public_profile_data(self):
        profiles = self.api.get("/api/profiles").json
        self.assertTrue(profiles["synthetic"])
        self.assertEqual(len(profiles["profiles"]),3)
        self.assertEqual(self.api.get("/api/health").json["storage"],"memory-demo")
        for profile in profiles["profiles"]:
            self.assertFalse({"email","phone","pan","aadhaar"} & set(profile))


class MetricsTests(unittest.TestCase):
    def test_known_cohort(self):
        end = 300000
        apps = [{"created":100000,"history":{"started":100000,"terms":100060,"verification":100120,"decision":100180}},
                {"created":200000,"history":{"started":200000}},
                {"created":299990,"history":{"started":299990,"terms":299995}}]
        chats = [{"latency_ms":100},{"latency_ms":300}]
        stats = metrics(apps,chats,3,0,end)
        self.assertEqual([x["count"] for x in stats["funnel"]],[3,2,1,1])
        self.assertEqual([x["dropoff"] for x in stats["funnel"]],[0,1,1,0])
        self.assertEqual(stats["funnel"][1]["conversion"],66.7)
        self.assertEqual(stats["abandoned"],1)
        self.assertEqual(stats["median_processing_minutes"],3)
        self.assertEqual(stats["avg_latency_ms"],200)
        self.assertEqual(stats["abandonment_rate"],33.3)

    def test_seeded_history_is_repeatable(self):
        now = 1786457340
        a = report(MemoryStore(),30,now)
        self.assertEqual(a,report(MemoryStore(),30,now))
        self.assertEqual(len(a["daily"]),30)
        self.assertEqual(a["applications"],sum(d["count"] for d in a["daily"]))
        self.assertEqual(a["applications"],a["seeded_applications"])

    def test_empty_windows(self):
        stats = metrics([],[],1,0,60)
        for key in ("avg_latency_ms","completion_rate","median_processing_minutes"):
            self.assertIsNone(stats[key])

    def test_original_affordability_rules(self):
        self.assertEqual(compute_emi(120000,0,12),10000)
        self.assertEqual(evaluate(BY_ID["arjun"],250000,20000)[0],"approved")
        self.assertEqual(evaluate(BY_ID["arjun"],250000,25000)[0],"declined")
        self.assertEqual(evaluate(BY_ID["arjun"],400000,20000)[0],"declined")


class GeminiTests(unittest.TestCase):
    def setUp(self):
        self.agent = GeminiConversationAgent()
        self.agent.api_key = "synthetic-test-key"
        self.data = {"days":7,"funnel":[],"insights":["Exactly three applications reached a decision."]}

    @patch("agents.gemini_conversation_agent.requests.post")
    def test_provider_request_and_grounded_response(self,post):
        reply = {"findings":[{"index":0,"question":"Could verification timing affect completion?"}]}
        post.return_value.json.return_value = {"candidates":[{"content":{"parts":[{"text":json.dumps(reply)}]}}]}
        mode, answers = self.agent.explain(self.data)
        self.assertEqual(mode,"gemini")
        self.assertTrue(answers[0].startswith(self.data["insights"][0]))
        self.assertIn("Exactly three applications",str(post.call_args.kwargs["json"]))
        self.assertNotIn(self.agent.api_key,post.call_args.args[0])
        self.assertEqual(post.call_args.kwargs["headers"]["x-goog-api-key"],self.agent.api_key)

    def test_invalid_model_numbers_and_indices_fall_back(self):
        for item in [{"index":0,"question":"Why were 19 apps lost?"},{"index":100,"question":"Why?"}]:
            with patch.object(self.agent,"generate",return_value={"findings":[item]}):
                self.assertEqual(self.agent.explain(self.data),("local",self.data["insights"]))

    def test_provider_error(self):
        import requests
        with patch("agents.gemini_conversation_agent.requests.post",side_effect=requests.Timeout):
            self.assertEqual(self.agent.reply("How do I apply?",None)[0],"local")



class FreeDemoTests(unittest.TestCase):
    @patch.dict(os.environ, {"ENABLE_LIVE_GEMINI": "false", "GEMINI_API_KEY": "unused-test-key"})
    @patch("agents.gemini_conversation_agent.requests.post")
    def test_saved_key_keeps_free_demo_offline(self, post):
        agent = GeminiConversationAgent()
        self.assertEqual(agent.reply("How do I verify?", None)[0], "local")
        self.assertEqual(agent.explain({"insights": ["Observed applications."], "days": 7, "funnel": []})[0], "local")
        post.assert_not_called()


if __name__ == "__main__":
    unittest.main()
