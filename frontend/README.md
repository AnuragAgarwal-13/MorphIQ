# MorphIQ dashboard

Start both servers from the parent folder with `python start.py`. For separate development terminals, see [the main README](../README.md). The app expects a running backend and uses `VITE_API_BASE_URL` if set.

- `npm ci` installs from the supplied lockfile.
- `npm run dev -- --host 127.0.0.1 --strictPort` starts Vite.
- `npm test` checks display formatting on Node 22.13 or later.
- `npm run lint` checks React and TypeScript source.
- `npm run build` type-checks the app and generates a production build.
