# Deployment Guide (Static & Self-Hosted)

> **Important Note:** In accordance with the pre-registration and submission governance protocol, **no remote deployment is performed automatically**. The instructions below describe how an independent operator may host the static web build or run the unified local server.

---

## 1. Unified Local Server (Recommended for Evaluation)

The simplest and most complete way to run RobustSelect is via the unified server, which serves both the REST API and the built React frontend on a single port:

```bash
# 1. Install dependencies
pip install -r requirements.txt
cd frontend && npm install && cd ..

# 2. Build the production frontend bundle
npm --prefix frontend run build

# 3. Launch unified server
python main.py --serve --port 8000
```
Then visit `http://127.0.0.1:8000` in any modern web browser.

---

## 2. Static Site Hosting (Frontend Only)

If you only wish to host the static documentation and cached visualization client (e.g., via GitHub Pages, Netlify, Vercel, or AWS S3 + CloudFront):

1. **Build the production assets:**
   ```bash
   cd frontend
   npm run build
   ```
   This generates the production bundle in `frontend/dist/`.

2. **Configure SPA Fallback Routing:**
   Because RobustSelect uses client-side routing (`react-router-dom`), any non-asset request should fall back to `index.html`.
   - **Netlify**: Create `frontend/dist/_redirects` containing:
     ```
     /*    /index.html   200
     ```
   - **Nginx**: Add `try_files $uri $uri/ /index.html;` to the server block:
     ```nginx
     server {
         listen 80;
         server_name robustselect.example.com;
         root /var/www/robustselect/dist;
         index index.html;

         location / {
             try_files $uri $uri/ /index.html;
         }

         location /api/ {
             proxy_pass http://127.0.0.1:8000;
             proxy_set_header Host $host;
             proxy_set_header X-Real-IP $remote_addr;
         }
     }
     ```

---

## 3. Containerized / Reverse Proxy Deployment

To run in an isolated Docker container with gunicorn/uvicorn:

```bash
# Example Dockerfile concept (text reference only)
FROM python:3.11-slim
WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY . .
RUN cd frontend && npm install && npm run build
EXPOSE 8000
CMD ["python", "main.py", "--serve", "--host", "0.0.0.0", "--port", "8000"]
```

---

## 4. Environment Flags & Isolation

- Ensure `TEST_INJECT_*` environment variables are unset in production environments to avoid triggering simulated audit test failures.
- All pre-computed results are read directly from `results/` parquets and JSON files without making external network calls.
