# Website

The site at [creator-skill-generator.vercel.app](https://creator-skill-generator.vercel.app), built with Next.js.

```bash
npm install --legacy-peer-deps
npm run dev
```

It needs no keys. The install page and guides are static.

`public/downloads/` and `public/.well-known/` are generated from the skill. After changing the skill, run this from the repository root:

```bash
python3 tools/build_downloads.py
```

## Optional: the hosted generator

`/create-new-skill` and `/skills` need a running [backend](../backend/) and a Supabase project. Without them, those pages show the install command instead.

| Variable | Purpose |
|---|---|
| `NEXT_PUBLIC_BACKEND_URL` | Address of the backend |
| `NEXT_PUBLIC_SUPABASE_URL` | Supabase project address |
| `NEXT_PUBLIC_SUPABASE_ANON_KEY` | Supabase public key |

Before you open a hosted version to the public, add sign-in and row level security. The delete routes have no access check today.
