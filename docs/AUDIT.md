# FinMate 2.0 source audit

The starting point is Milindsen/Finmate_Loan_Assistant at commit 03b2d1e. The supplied source archive matches the GitHub checkout after normalizing line endings. A direct request to the original Vercel landing page returned HTTP 200 with the FinMate page title. That establishes homepage availability only.

| Area | Evidence in the original source | 2.0 design decision |
|---|---|---|
| Navigation and access | Clerk middleware, the chat layout and onboarding lookups gate the original journey. The frontend expects authentication and MongoDB settings. | Allow a visitor to select a fictional applicant and complete a guided demo without an identity or document upload. |
| Chat | Next contains both an independent agent implementation and a Flask proxy. The proxy returns a configuration error when its backend URL is missing. | Keep the browser interface in Next.js and the conversation/business logic in Flask. |
| Workflow | Flask stores conversation sessions in process memory. The same EMI-preview helper is defined twice. | Track each application's current stage and stage history in one backend. |
| Database | Python can silently switch from MongoDB to the local JSON adapter on startup errors. The original frontend also queries MongoDB independently. | Give Flask ownership of data access. Use a dedicated demo database when deploying. |
| Dashboard | The old dashboard loads the users collection and presents account and credit-history information. It lacks a timestamped application funnel and chatbot telemetry. | Report aggregated stage progression, abandonment, processing time and chat activity from demo records. |
| Decision rules | The underwriting pipeline checks a score threshold and a pre-approved limit, and routes higher requests to income verification. The original EMI helper uses a reducing-balance payment formula. | Retain the original project semantics in a transparent simulation. Use explicit fictional inputs for each outcome. |

## Original presentation

Team Destiny's EY Techathon 6.0 executive summary (17 December 2025) describes a borrower journey from loan exploration through verification, underwriting and an approval letter. It distinguishes borrowers from operations and management users. FinMate 2.0 translates these roles into the applicant workspace, contextual assistant and operations dashboard. A simulated income review stands in for uploads of financial documents; fixed fictional profiles stand in for external identity and bureau calls. The decision logic is inspectable Python. Completion, drop-off, elapsed processing time and chat activity are measured from demo records. The deck's proposed conversion lift, processing-time savings, model accuracy, ROI and concurrency targets are outside the measured results.
