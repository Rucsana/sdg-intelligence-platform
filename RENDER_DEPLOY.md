# Deploying SDG Intelligence Platform on Render (Phone & Web Access)

## 1. Push your latest code to GitHub
Make sure your changes are committed and pushed to `https://github.com/Rucsana/sdg-intelligence-platform`.

## 2. Create a Web Service on Render
1. Go to [render.com](https://render.com) and sign in with GitHub.
2. Click **New + → Blueprint** (recommended — uses `render.yaml` automatically) OR **New + → Web Service**.
3. Select your repository: `Rucsana/sdg-intelligence-platform`.
4. If creating manually:
   - **Runtime:** Python 3
   - **Build Command:** `pip install -r requirements.txt`
   - **Start Command:** `python bootstrap_db.py && gunicorn app:app --bind 0.0.0.0:$PORT --workers 2 --threads 4 --timeout 120`
   - **Instance Type:** Free

## 3. Set Environment Variables on Render
In your Render service → **Environment**, set:

| Variable | Value |
| --- | --- |
| `SECRET_KEY` | Any long random string (auto-generated with Blueprint) |
| `APP_BASE_URL` | Your Render URL, e.g. `https://sdg-intelligence-platform.onrender.com` (no trailing slash) |
| `MODERATOR_USERNAME` | `Moderator` |
| `MODERATOR_EMAIL` | Your real email address (used for Forgot Password) |
| `MODERATOR_PASSWORD` | A strong password only you know |

### Email Setup for "Forgot Password" (pick ONE)
**Option A — Resend HTTP API (Recommended on Render Free Tier)**
Render free instances often block outbound SMTP ports, so an HTTPS email API is the most reliable choice:
1. Create a free account at [resend.com](https://resend.com) and create an API key.
2. Add these env vars on Render:
   - `RESEND_API_KEY` = `re_...`
   - `RESEND_FROM` = `SDG Intelligence <onboarding@resend.dev>` *(note: without a verified custom domain, Resend sends only to your own Resend account email; verify a domain to email all users).*

**Option B — Gmail SMTP (App Password)**
1. Enable 2-Step Verification on your Google account.
2. Create a 16-character **App Password** under Google Account → Security → App Passwords.
3. Add these env vars on Render:
   - `MAIL_USERNAME` = `your-email@gmail.com`
   - `MAIL_PASSWORD` = `your-16-char-app-password`
   - `MAIL_FROM` = `your-email@gmail.com`
   - `SMTP_HOST` = `smtp.gmail.com`
   - `SMTP_PORT` = `587`

## 4. Open on Your Phone
Once Render finishes deploying (takes ~2–4 minutes), open your `https://....onrender.com` URL on your phone!
- On Android Chrome: tap **⋮ → Add to Home screen** to use it like an app.
- On iPhone Safari: tap **Share → Add to Home Screen**.

## 5. Important Note About Render Free Tier & SQLite
Render's free tier uses an **ephemeral filesystem**: when the service restarts or redeploys, SQLite resets and `bootstrap_db.py` automatically restores the demo community and Moderator account.
- To keep **new user posts, comments, and reports permanently**, upgrade to a paid plan with a **Persistent Disk** mounted at `/var/data` and set:
  - `DATABASE_PATH=/var/data/sdg_platform.db`
