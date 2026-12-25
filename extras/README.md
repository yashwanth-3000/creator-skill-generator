# Extras

Nothing here is needed to use the skill or to run the web app.

- [`testsprite/`](testsprite/): API tests and reports made with [TestSprite](https://www.testsprite.com/) for the web backend. They are a record of past runs.
- [`legacy/`](legacy/): the first two versions of the backend, kept for reference. Both were merged into [`backend/`](../backend/).

## Running TestSprite again

This is optional. The backend has its own tests that need no account:

```bash
cd backend && uv run --extra dev pytest
```

To use TestSprite, start the backend on port 8000, connect the TestSprite MCP server to your agent with your own key, and ask it to test `backend/`. It writes a `tmp/config.json` that contains your API key, so that file is ignored by git. Do not commit it.
