# FinMate 2.0

[Open the live FinMate prototype](https://finmate-loan-workspace.vercel.app/) to try a fictional loan application and explore the operations dashboard.

FinMate is a fictional personal-loan workspace based on Team Destiny's original FinMate project. A visitor can select a sample applicant, compare loan terms, complete a simulated verification, receive an explained decision and download a demonstration letter after approval. An assistant explains the journey. The operations dashboard measures how applications move through it.

## Local setup

Use Python 3.12 and a supported Node.js LTS release (22.12 or later in the 22.x line). Extract the source ZIP before running commands. Use two terminals in the extracted FinMate-2.0 directory.

**Terminal 1 — Flask**

~~~powershell
cd backend
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
Copy-Item .env.example .env
.\.venv\Scripts\python.exe api_server.py
~~~

The backend listens on http://127.0.0.1:5000. With an empty MONGODB_URI the single-process demo stores interactive records in memory until restart. To retain applications, put a dedicated MongoDB URI in backend/.env, set REQUIRE_MONGODB=true and restart Flask. Visit /api/health to check the storage mode. A configured MongoDB connection must succeed. The default ENABLE_LIVE_GEMINI=false runs chat and analytics insights locally, even with a saved key. Optional live use requires a model eligible on your verified Google Free Tier project, GEMINI_API_KEY and ENABLE_LIVE_GEMINI=true. The checkout and ZIP contain templates only.

**Terminal 2 — Next.js**

~~~powershell
cd frontend
npm ci
Copy-Item .env.example .env.local
npm run dev
~~~

Open http://localhost:3000. For a production build run npm run build and npm start from frontend. On macOS or Linux use python3.12, .venv/bin/python and cp in place of their PowerShell equivalents.

## Walk through a demo

1. Select Mira Shah, request INR 100,000 over 12 months, review the estimate and finish the fictional verification. Read the decision reason and download the demo letter.
2. Repeat with Tara Sen using the same terms to see the simulator's score rule produce a different outcome.
3. Ask the assistant how verification works. Inspect the answer source when comparing Gemini with the local guide.
4. Open Analytics, change the reporting window and inspect each handoff. A newly started application can contribute to current funnel loss while still being too recent to count as abandoned.

## Tests, architecture and deployment

~~~powershell
cd backend
.\.venv\Scripts\python.exe -m unittest discover -s tests -v
~~~

| Area | Location |
|---|---|
| Next.js interface and Flask connection | frontend/ |
| Flask routes and stage transitions | backend/api_server.py |
| EMI calculation, eligibility, Gemini and letters | backend/agents/ |
| MongoDB and single-process demonstration storage | backend/utils/database.py |
| Fictional profiles, generated history and analytics | backend/demo_data.py and backend/analytics.py |
| Original architecture and presentation review | [Source audit](docs/AUDIT.md) |
| Calculation definitions | [Metrics](docs/METRICS.md) |
| Functional verification | [QA report](docs/QA.md) |
| Desktop and mobile captures | [Screenshots](docs/screenshots/) |
| Service configuration and release checklist | [Render and Vercel deployment](docs/DEPLOYMENT.md) |
| Optional authenticated provider test | scripts/check_live_gemini.py |

Origin: [Milindsen/Finmate_Loan_Assistant](https://github.com/Milindsen/Finmate_Loan_Assistant), commit 03b2d1e. Design context: Team Destiny, NIT Raipur, EY Techathon 6.0, December 2025. All applicant details and decision outcomes in the demo are fictional.

