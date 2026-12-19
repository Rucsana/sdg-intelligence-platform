# Deploy SDG Intelligence Platform for FREE (Permanent Posts + Phone Access)

Using **Neon PostgreSQL (free forever)** + **Render Web Service (free)** keeps all users, posts, comments, password reset tokens, and moderator reports **permanently saved** even when Render restarts.

## Step 1: Create a Free Neon PostgreSQL Database
1. Go to [neon.tech](https://neon.tech) and sign up (no credit card required).
2. Click **Create Project** (name: `sdg-intelligence`, pick a region close to you — e.g. Singapore).
3. Copy the **Connection string** shown on your dashboard. It looks like:
   `postgresql://neondb_owner:...@ep-....aws.neon.tech/neondb?sslmode=require`

## Step 2: Push Latest Code to GitHub
```powershell
cd C:\Users\rucsa\.gemini\antigravity\scratch\sdg-intelligence-platform
git push origin main
```

## Step 3: Deploy on Render
1. Go to [render.com](https://render.com) and sign in with GitHub.
2. Click **New + → Blueprint** and select `Rucsana/sdg-intelligence-platform` (it reads `render.yaml` automatically).
3. When asked for environment variables, fill in:
   - `DATABASE_URL` = your Neon `postgresql://...` connection string
   - `MODERATOR_EMAIL` = your real email address (used for Forgot Password)
   - `MODERATOR_PASSWORD` = a strong password only you know
   - `APP_BASE_URL` = your Render URL once created, e.g. `https://sdg-intelligence-platform.onrender.com` (no trailing slash)
   - `RESEND_API_KEY` = your free API key from [resend.com](https://resend.com) (optional at first, needed for Forgot Password emails!)
4. Click **Apply** and wait ~2–4 minutes. On first boot, `bootstrap_db.py` automatically creates all PostgreSQL tables, seeds the demo community (18 users, 113 posts, 250+ comments), and creates your `Moderator` account.

## Step 4: Use It on Your Phone
Open your `https://....onrender.com` URL on your phone:
- **Android Chrome:** Tap **⋮ → Add to Home screen**
- **iPhone Safari:** Tap **Share → Add to Home Screen**

## Step 5 (Email for Forgot Password)
- **Option A (Recommended — Resend API):** Create a free key at [resend.com](https://resend.com) and set `RESEND_API_KEY` (and `RESEND_FROM`). Note: without a verified custom domain, Resend sends only to the email address on your Resend account; verify a domain to email all users.
- **Option B (Gmail SMTP):** Turn on 2-Step Verification on Google → create a 16-char App Password → set `MAIL_USERNAME`, `MAIL_PASSWORD`, `MAIL_FROM`, `SMTP_HOST=smtp.gmail.com`, `SMTP_PORT=587`.
