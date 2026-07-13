# 🚀 BlueprintAI – Deployment Guide

This guide covers local development, production deployment on Ubuntu/Debian, and cloud options.

---

## Local Development (Windows / macOS / Linux)

```bash
cd blueprintai
python -m venv venv

# Activate (Windows)
venv\Scripts\activate
# Activate (macOS/Linux)
source venv/bin/activate

pip install -r requirements.txt
cp .env.example .env          # then fill in IBM credentials
python app.py
```

App available at: **http://localhost:5000**

---

## Production Deployment — Ubuntu 22.04

### 1. Install system dependencies

```bash
sudo apt update && sudo apt install -y python3 python3-pip python3-venv nginx
```

### 2. Set up the application

```bash
git clone <your-repo-url> /opt/blueprintai
cd /opt/blueprintai/blueprintai
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
cp .env.example .env   # fill in credentials
```

### 3. Install Gunicorn

```bash
pip install gunicorn
```

### 4. Create a systemd service

```ini
# /etc/systemd/system/blueprintai.service
[Unit]
Description=BlueprintAI Flask App
After=network.target

[Service]
User=www-data
WorkingDirectory=/opt/blueprintai/blueprintai
ExecStart=/opt/blueprintai/blueprintai/venv/bin/gunicorn \
    --workers 4 \
    --bind 0.0.0.0:5000 \
    --timeout 120 \
    app:app
Restart=always
EnvironmentFile=/opt/blueprintai/blueprintai/.env

[Install]
WantedBy=multi-user.target
```

```bash
sudo systemctl daemon-reload
sudo systemctl enable blueprintai
sudo systemctl start blueprintai
```

### 5. Configure Nginx reverse proxy

```nginx
# /etc/nginx/sites-available/blueprintai
server {
    listen 80;
    server_name your-domain.com;

    location / {
        proxy_pass         http://127.0.0.1:5000;
        proxy_set_header   Host $host;
        proxy_set_header   X-Real-IP $remote_addr;
        proxy_set_header   X-Forwarded-For $proxy_add_x_forwarded_for;

        # Required for SSE streaming
        proxy_buffering    off;
        proxy_cache        off;
        proxy_read_timeout 300s;
        chunked_transfer_encoding on;
    }
}
```

```bash
sudo ln -s /etc/nginx/sites-available/blueprintai /etc/nginx/sites-enabled/
sudo nginx -t && sudo systemctl reload nginx
```

> ⚠️ The `proxy_buffering off` directive is **essential** for Server-Sent Events (streaming responses) to work correctly.

---

## Render.com (Free Cloud Hosting)

1. Connect your GitHub repo on [render.com](https://render.com)
2. **Build Command**: `pip install -r requirements.txt`
3. **Start Command**: `gunicorn --workers 2 --bind 0.0.0.0:$PORT --timeout 120 app:app`
4. **Root Directory**: `blueprintai`
5. Add all `.env` keys as **Environment Variables** in the Render dashboard

---

## Railway / Heroku

Create a `Procfile` in `blueprintai/`:

```
web: gunicorn --workers 2 --bind 0.0.0.0:$PORT --timeout 120 app:app
```

Set all environment variables in the platform dashboard (never use `.env` in production cloud deployments — use the platform's secrets manager).

---

## Environment Variables Checklist for Production

```
IBM_API_KEY=...
IBM_PROJECT_ID=...
IBM_WATSONX_URL=https://us-south.ml.cloud.ibm.com
GRANITE_MODEL_ID=ibm/granite-3-3-8b-instruct
FLASK_SECRET_KEY=<generate a strong random key>
FLASK_DEBUG=False
MAX_NEW_TOKENS=4096
TEMPERATURE=0.7
```

Generate a strong secret key:
```bash
python3 -c "import secrets; print(secrets.token_hex(32))"
```

---

## Health Check

Once deployed, verify:

```bash
curl https://your-domain.com/api/status
```

Expected response:
```json
{
  "status": "ok",
  "watsonx_connected": true,
  "model_info": { "model_id": "ibm/granite-3-3-8b-instruct", ... }
}
```

If `watsonx_connected` is `false`, check that `IBM_API_KEY` and `IBM_PROJECT_ID` are set correctly.
