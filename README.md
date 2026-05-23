# Pars (Photo Gallery)

Simple Django photo gallery app used for coursework.

## Requirements

- Python 3.11+ (project tested on 3.11/3.14 runtime)
- See `requirements.txt` for full dependency list

## Local setup

1. Create and activate a virtual environment

```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

2. Create `.env` with required environment variables (example):

```
SECRET_KEY=replace-me
DEBUG=True
DATABASE_URL=sqlite:///db.sqlite3
CLOUDINARY_CLOUD_NAME=your_cloud_name
CLOUDINARY_API_KEY=your_api_key
CLOUDINARY_API_SECRET=your_api_secret
```

3. Run migrations and start server

```powershell
python manage.py migrate
python manage.py runserver
```

4. Visit `http://127.0.0.1:8000/`

## Deploying to Render

High-level steps to deploy this Django app to Render (manual steps — require a GitHub repo):

1. Create a public GitHub repository and push this project (commit all files).
2. On Render, create a new **Web Service** and connect your GitHub repo.
3. Use the following settings:
   - Environment: `Python 3`
   - Build Command: `pip install -r requirements.txt && python manage.py collectstatic --noinput`
   - Start Command: `gunicorn recipe_project.wsgi --log-file -`
4. Set environment variables on Render (`SECRET_KEY`, `DATABASE_URL`, `CLOUDINARY_CLOUD_NAME`, `CLOUDINARY_API_KEY`, `CLOUDINARY_API_SECRET`, `DEBUG=False`, etc.).
5. Add a `render.yaml` (optional) or configure service via Render dashboard.

Notes:
- The project uses `django-cloudinary-storage` for image hosting. Configure `CLOUDINARY_URL` on Render.
- For production static files, `whitenoise` is included and `collectstatic` must run during the build.

## Files of interest

- `gallery/` — main app
- `recipe_project/settings.py` — Django settings
- `requirements.txt` — dependencies

## Submission

Fill the `SUBMISSION.md` file with your GitHub repo URL and Render live URL for evaluation.
