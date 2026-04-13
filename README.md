# MediFlix

Educational medication information API and a simple web UI.

## Run locally (website + API together)

```bash
pip install -r requirements.txt
python run.py
```

Open **http://127.0.0.1:8000/** for the website, **http://127.0.0.1:8000/docs** for the API explorer, **http://127.0.0.1:8000/api** for JSON endpoint list.

## Publish the website on GitHub Pages

1. Push this repo to GitHub.
2. Repository **Settings → Pages → Build and deployment**: Source **Deploy from a branch**, folder **`/docs`**, branch **main** (or your default branch).
3. The UI will be at `https://<user>.github.io/<repo>/`.

GitHub Pages only hosts the static files in **`docs/`**. It does **not** run the Python API. To make search work from the published site, deploy the API somewhere (Render, Railway, Fly.io, etc.), then edit **`docs/index.html`** and set your API base URL before the `app.js` script:

```html
<script>window.MEDIFLIX_API = "https://your-api.example.com"</script>
```

Your API must allow browser requests from your GitHub Pages origin (CORS). This project’s FastAPI app already allows `*` origins with `allow_credentials=False`.

## Project layout

- **`docs/`** — Static site (`index.html`, `styles.css`, `app.js`) used both by GitHub Pages and served by FastAPI at `/`.
- **`backend/`** — FastAPI application, SQLite database (`mediflix.db`), auth, medications CRUD.
