# Frontend
React + Vite + Tailwind CSS web app (installable PWA). Contains all screens of LeafGuard AI.

## First-time setup (Windows, VS Code terminal)

Run this from the `frontend` folder:

```
npm install
```

## Run the frontend

Start the backend first (see `backend/README.md`), then in a second terminal:

```
npm run dev
```

Open http://localhost:5173 in the browser. The start page shows "Backend connected" when both are running.

If PowerShell says "running scripts is disabled on this system", use `npm.cmd` instead of `npm`, for example `npm.cmd install` and `npm.cmd run dev`.

## Folder layout

- `src/index.css` – design base: brand colours, font and shadows
- `src/components/` – shared parts: `Logo`, `AuthLayout`, `Button`, `TextInput`
- `src/pages/` – one file per screen
- `src/lib/api.js` – helper for calling the backend
- `public/images/` – images (farmer photo)
