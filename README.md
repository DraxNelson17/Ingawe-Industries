# Ingawe Enterprise Website

Flask website with Home, About, Services and Contact pages, plus a password-protected admin page for contact submissions.

## Run locally

1. Install Python 3.12.8 or later.
2. Create and activate a virtual environment.
3. Install dependencies with `pip install -r requirements.txt`.
4. Copy `.env.example` to `.env` and set strong unique values for `FLASK_SECRET_KEY` and `INGAWE_ADMIN_PASSWORD`.
5. Run `python app.py` and open http://127.0.0.1:5000.

## Deploy on Render

The included `render.yaml` defines a Python web service using Gunicorn. Connect this GitHub repository to Render and deploy using the Blueprint configuration. Set a strong `INGAWE_ADMIN_PASSWORD`; Render generates `FLASK_SECRET_KEY` from the blueprint. Keep debug disabled and secure cookies enabled on HTTPS.

The default filesystem on free hosting may be ephemeral. Configure persistent storage or an external database before relying on long-term storage of contact submissions.

Never commit your real `.env` file or production secrets.
