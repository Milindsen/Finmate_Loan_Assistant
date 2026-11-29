# Deployment on Render and Vercel

Start from a Git branch containing the extracted project, with frontend/ and backend/ directly below the repository root. A source ZIP can also be extracted into a new repository. Deploy a preview before assigning the existing production domain.

## 1. Prepare a demonstration database

1. Create a MongoDB Atlas database user with read/write access to a dedicated database, for example finmate_demo. Copy the driver connection string and replace its password placeholder. Percent-encode special characters in the username or password.
2. Include the database name in the URI path before the query string. For example, mongodb+srv://USER:PASSWORD@CLUSTER/finmate_demo?retryWrites=true&w=majority. Use a demo database for the public site.
3. In Atlas Network Access, allow the outbound addresses listed for your Render service. For local testing, separately allow the development computer's public IP. Review the [Atlas network access instructions](https://www.mongodb.com/docs/atlas/security/ip-access-list/).

## 2. Create the Flask service on Render

In Render choose **New → Web Service**, connect the repository and select the release branch. Set:

| Setting | Value |
|---|---|
| Root Directory | backend |
| Language | Python 3 |
| Build Command | pip install -r requirements.txt |
| Start Command | gunicorn --bind 0.0.0.0:$PORT --timeout 60 api_server:app |
| Health Check Path | /api/health |

Set the following environment variables in the Render service:

| Variable | Value |
|---|---|
| MONGODB_URI | Atlas connection string with the dedicated demo database |
| MONGODB_DB_NAME | finmate_demo (used when the URI omits a database) |
| REQUIRE_MONGODB | true |
| GEMINI_API_KEY | Your server-side Google AI Studio key for live AI responses |
| GEMINI_MODEL | A generateContent model enabled for that key; see backend/.env.example for the default |

Render supplies PORT. Deploy the service, then visit its generated HTTPS origin followed by /api/health. Check that status is **ok** and storage is **mongodb**. A true gemini_configured value checks key presence only. Verify an actual response in step 4. [Render's Flask guide](https://render.com/docs/deploy-flask) · [Google AI Studio key configuration](https://ai.google.dev/gemini-api/docs/api-key)

Keep ENABLE_LIVE_GEMINI=false for a zero-provider-usage demo, including on Render. A saved key alone does not enable network calls. To use Google's free quota, first verify that the key's project is Free and that the configured model has a free tier. Only then explicitly enable live calls in that deployment. FinMate cannot verify the billing tier of a Google account.

## 3. Deploy Next.js on Vercel

1. In Vercel select **Add New → Project**, import the release repository, then choose the branch containing 2.0. For an existing Vercel project use a preview branch first.
2. Set the root directory to frontend, framework preset to Next.js, install command to npm ci and build command to npm run build. Leave the output directory at the framework default.
3. Add FINMATE_API_URL to the environment you are deploying (Preview and/or Production). Its value must be the HTTPS origin of the successful Render deployment, with no /api suffix. Keep the MongoDB and Gemini credentials in Render.
4. Deploy and open the Vercel URL. Next.js forwards same-origin /api requests to Flask. Redeploy the frontend after changing FINMATE_API_URL because Next.js compiles the rewrite during the build. [Vercel monorepo configuration](https://vercel.com/docs/monorepos)

## 4. Verify the hosted journey

- Open the Vercel origin followed by /api/health. It should return the same storage mode as the direct Render URL.
- Complete the Mira Shah example from the README. Reload and follow the approval letter link; repeat with Tara Sen to check the declined path.
- Ask the assistant about EMI and open the analytics dashboard. Select a reporting window, then generate insights. With live Gemini disabled these actions should report local mode.
- Optional provider test, only on a verified free-tier Google project and eligible model with live calls deliberately enabled: run python scripts/check_live_gemini.py https://YOUR-RENDER-ORIGIN from the repository root. This makes one chat call and one insights call and requires both to report Gemini mode.
- If Flask cannot start, check its MongoDB access list and database user. If direct Render health succeeds while Vercel /api/health fails, check the frontend origin variable and redeploy.

Hosting plans and quotas are controlled in the provider accounts. Local verification requires no hosted service. This project does not create paid cloud resources or enable billing.

For a zero-cost handoff, select only a free option explicitly offered by each provider for your account. If a service requests a paid plan, keep the local setup. The release ZIP contains no keys.
