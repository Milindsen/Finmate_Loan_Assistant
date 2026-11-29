"""Server-side Gemini REST agent, with an explicit local response on provider failure."""
import json
import os
import re
import requests


class GeminiConversationAgent:
    def __init__(self):
        self.api_key = os.getenv("GEMINI_API_KEY") if os.getenv("ENABLE_LIVE_GEMINI", "false").lower() == "true" else None
        self.model = os.getenv("GEMINI_MODEL", "gemini-3.5-flash-lite")

    def generate(self, instruction, data):
        if not self.api_key or not re.fullmatch(r"[A-Za-z0-9._-]+",self.model):
            return None
        url = f"https://generativelanguage.googleapis.com/v1beta/models/{self.model}:generateContent"
        body = {"systemInstruction":{"parts":[{"text":instruction}]},
                "contents":[{"role":"user","parts":[{"text":json.dumps(data)}]}],
                "generationConfig":{"responseMimeType":"application/json","maxOutputTokens":800}}
        try:
            response = requests.post(url,json=body,headers={"x-goog-api-key":self.api_key},timeout=(3,12))
            response.raise_for_status()
            parts = response.json()["candidates"][0]["content"]["parts"]
            return json.loads(next(p["text"] for p in reversed(parts) if "text" in p and not p.get("thought")))
        except (requests.RequestException,ValueError,KeyError,TypeError,IndexError,StopIteration):
            return None

    def explain(self, report):
        facts = report["insights"]
        if not facts:
            return "local", ["There are no observations in this window."]
        # The model pairs a verified observation with a qualitative follow-up question.
        # All reported measurements are inserted by the application.
        result = self.generate(
            "Write a short operations briefing using the supplied findings. For each observation choose its "
            "integer index and generate a short investigative question about that observation. "
            "Ask a question rather than asserting a cause or result. Use no numbers in your question. "
            'Return JSON {"findings":[{"index":0,"question":"Could ...?"}]}. '
            "Use distinct indices. All numbers and claims must come from the supplied findings.",
            {"window_days":report["days"],"funnel":report["funnel"],"findings":dict(enumerate(facts))})
        items = result.get("findings") if isinstance(result,dict) else None
        if isinstance(items,list) and 0 < len(items) <= len(facts):
            selected = {}
            for item in items:
                if not isinstance(item,dict):
                    break
                index, question = item.get("index"), item.get("question")
                if type(index) is not int or not 0 <= index < len(facts) or index in selected:
                    break
                if not isinstance(question,str) or not re.fullmatch(r"[A-Za-z][A-Za-z ,'-]{4,165}\?",question):
                    break
                selected[index] = facts[index] + " Investigate: " + question
            else:
                return "gemini", list(selected.values())
        return "local",facts

    def reply(self, message, application):
        context = {key:application.get(key) for key in ("stage","amount","tenure","emi","status","reason")} if application else {}
        guide = {
            "emi":"EMI is the monthly instalment. The demo uses a fixed annual rate of 10.99%. In the application, choose an amount and term to calculate the payment.",
            "verification":"Verification uses the selected fictional profile and its simulated income record. No documents or identity numbers are needed.",
            "start":"Open Apply, choose a fictional applicant, set the amount and term, verify the sample profile, then view the simulated decision.",
            "limit":"The demo checks the fictional credit score and pre-approved limit. Extended requests can trigger a simulated income check.",
            "status":f"Your demo application is at {context.get('stage','the profile selection step')}. "+(context.get("reason") or ""),
        }
        text = message.lower()
        hinglish = bool(re.search(r"\b(kya|kaise|kaisa|kyu|kyun|kitni|kitna|mera|meri|mujhe|hoga|hogi|karu|karun|hai|hain|chahiye)\b", text))
        if any(w in text for w in ("emi","rate","instal","install","repay","tenure","month","interest","payment","kist","byaaj")):
            intent = "emi"
        elif any(w in text for w in ("verify","verification","document","salary","kyc")):
            intent = "verification"
        elif any(w in text for w in ("eligib","limit","credit","approv")):
            intent = "limit"
        elif any(w in text for w in ("status","stage","my application","mera application","meri application","decision","declin","reject")):
            intent = "status"
        else:
            intent = "start"
        start_question = re.search(r"\b(start|begin|apply|application|loan|shuru|apply karna)\b", text)
        fallback = guide[intent]
        if hinglish:
            fallback = {
                "emi": "EMI har mahine ki kist hai. Is demo mein saalana dar 10.99% hai. Amount aur tenure select karoge toh EMI calculate ho jayegi.",
                "verification": "Verification selected fictional profile aur uske simulated income record se hoti hai. Koi asli document ya ID upload karne ki zaroorat nahi hai.",
                "start": "Apply kholo, ek fictional profile chuno, phir amount aur tenure select karo. Sample documents verify karne ke baad demo decision dikhega.",
                "limit": "Demo fictional credit score aur pre-approved limit check karta hai. Limit se zyada request par simulated income bhi check hoti hai.",
                "status": "Abhi aapka stage: " + (context.get("stage") or "profile select karna") + ". " + (context.get("reason") or ""),
            }[intent]
        if re.search(r"\b(letter|sanction|pdf|download)\b", text):
            fallback = ("Approval ke baad Decision screen par Download demo sanction letter dabao."
                        if hinglish else "After an approval, open the Decision screen and select Download demo sanction letter. Declined applications do not have a letter.")
        elif re.search(r"\b(principal|principal amount)\b", text):
            fallback = ("Principal loan ki mool rakam hai, interest jodne se pehle."
                        if hinglish else "Principal is the amount borrowed before interest. In FinMate it is the loan amount you choose on the terms screen.")
        elif intent == "start" and not start_question:
            fallback = ("Main FinMate ka local loan guide hoon. Aap EMI, documents, eligibility, application status ya sanction letter ke baare mein apne shabdon mein poochh sakte ho."
                        if hinglish else "I'm FinMate's local loan guide. I don't have a general-knowledge answer for that question. You can ask me in your own words about repayments, eligibility, documents, application status or the demo letter.")
        elif context.get("emi") and intent == "emi":
            fallback += f" Your simulated monthly EMI is INR {context['emi']:,} for {context['tenure']} months."
        result = self.generate(
            'You explain a fictional loan application. Return JSON {"reply":"short plain-text answer"}. '
            "Use only the supplied demo facts and context. No real underwriting, guarantees, requests for personal data, or individual financial advice. "
            "If outside scope, explain how to explore the demo. Never alter the application.", 
            {"question":message,"context":context,"demo_facts":guide})
        reply = result.get("reply") if isinstance(result,dict) else None
        if isinstance(reply,str) and 0<len(reply.strip())<=1200:
            return "gemini",reply.strip()
        return "local",fallback

