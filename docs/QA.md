# FinMate 2.0 verification

## Database-backed API

Tested on Windows using Flask and a dedicated loopback MongoDB Community Server 8.0.5. Every application in these checks used a fictional fixture. The health endpoint reported MongoDB storage and synthetic data.

| Check | Observed outcome |
|---|---|
| Start, preview terms, verify, issue decision | The higher-score profile received an approval and the lower-score profile received a decline for the same INR 100,000, 12-month simulation. |
| Repeat the creation request and decision request | The stored application ID and decision stayed the same. |
| Jump directly from start to decision | The API returned HTTP 409. |
| Read results from a fresh client after restarting Flask | Both decisions and their stage histories persisted in MongoDB. |
| Download a sample sanction letter | The approved application returned a complete PDF. The declined application returned HTTP 409. |
| Ask an application-aware question | Both applications produced a local assistant response and recorded response timing. |
| Reconcile analytics against two controlled applications | Interactive applications, decisions and chat messages each increased by exactly two. Ordered stage counts were non-increasing. |
| Generate operations insights | The API returned findings calculated from the selected observation window. |

Gemini was disabled for these functional tests. The local fallback was exercised end to end. MongoDB Atlas, a hosted Render service and a production Vercel deployment require deployment credentials and were not part of these tests.

## Reproduce the API integration check

With a dedicated local MongoDB database and Flask service running, install backend/requirements.txt. The test adds two fictional applications and two chat timing records. Run it on an isolated database so simultaneous activity does not affect count reconciliation.

~~~powershell
$env:FINMATE_TEST_API = "http://127.0.0.1:5000"
$env:FINMATE_TEST_MONGODB_URI = "mongodb://127.0.0.1:27017/finmate_demo"
python tests/verify_service.py
~~~

## Browser verification

Playwright drove Chromium against Next.js, Flask and MongoDB over HTTP. The home, application, assistant and analytics screens each rendered at 1440 × 1000 desktop and 390 × 844 mobile viewports. Each page had one primary heading, and its document fit the viewport without horizontal scrolling.

- Completed a fictional approval and decline from the application form. The saved review step survived a browser reload. The verification button became available after selecting the fictional-record consent checkbox.
- Downloaded the approved PDF from the interface and confirmed its PDF signature. The declined application offered no download.
- Opened the assistant from the approved application, asked for its EMI, verified the application-specific answer and local-provider label, then reset the conversation.
- Selected 7-, 90- and 30-day reporting windows. Visible application totals matched the corresponding API responses and daily chart bars matched the selected day count. The daily table displayed 30 rows for the 30-day window.
- Generated a key-free operations briefing and matched its first visible finding to the response from the analytics API.

On a touch-enabled mobile viewport, the navigation opened each destination, and the home calculator matched an independent amortization calculation after changing the amount and tenure.

Screenshots are real browser captures in [screenshots](screenshots/). The interactive counts include test applications and can change with another run.


To repeat the browser checks, install the optional test-only Playwright package in the Python environment and install its Chromium browser. Start the frontend against the isolated, key-free API and run:

~~~powershell
python -m pip install playwright
python -m playwright install chromium
$env:FINMATE_TEST_WEB = "http://127.0.0.1:3000"
python tests/verify_browser.py
~~~

## Build and automated tests

Python unittest discovery ran 14 successful cases, including a check that a saved key with live Gemini disabled makes zero provider requests. Frontend lint passed. A clean, offline install from package-lock.json resolved the frontend dependencies. The release build completed compilation, TypeScript checks and static page generation. Windows initially returned a directory-creation permission error during prerendering. Verification used a short-lived build directory, precreated output folders and a single build worker. The checked application source and styles match the release ZIP.

The same browser regression suite also passed against the optimized Next.js release build served with next start on port 3104. The release proxy reached the real Flask/MongoDB backend and reported Gemini disabled. Both decisions, the PDF download, contextual chat, dashboard controls and mobile calculator passed in that build.
