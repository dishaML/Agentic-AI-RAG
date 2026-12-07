# Render deployment checklist

Create a Render Blueprint from render.yaml in your own Git repository. This selects a paid 1 CPU / 2 GB service; confirm pricing before creating it. No deployment has been created by this script.

The container listens on Render's PORT. Render provides the public HTTPS endpoint. Do not expose the separate FastAPI service: it is a trusted local API, not a multi-tenant backend.

No operator NVIDIA key is required for browser users. Users provide their own credentials, held in session memory. Do not set debug request-body logging. Uploaded excerpts are sent to their selected provider.

Data in this initial blueprint is ephemeral and is lost during redeployment. Do not promise permanent course storage. Persistent user workspaces need authentication, ownership enforcement, database migrations, and retention/deletion jobs before release.

Release gates:
- Build and run Docker in Linux CI.
- Measure cold-start and embedding-model memory; the selected plan may need an upgrade.
- Configure an identity provider; client secrets belong in Render secret environment variables.
- Add authenticated per-user quotas and load-test simultaneous indexing.
- Verify provider terms and model availability.
- Test scanned-document behavior, adversarial documents, citations, and mobile layouts.
- Rotate any credentials previously posted in chat.

