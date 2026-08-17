# 🚀 Mini Phonebook Deployment Guide (Render.com)

Your project has been fully configured with **Gunicorn**, **WhiteNoise static file compression**, **Render Blueprint automation**, and **environment variables**.

Follow these simple steps to deploy your live website on [Render.com](https://render.com) for free:

---

## Step 1: Upload Your Project to GitHub

1. Go to [GitHub.com/new](https://github.com/new) and create a new repository (e.g. `mini-phonebook` or `contact-book`).
2. You can either:
   - **Upload Files Directly**: In GitHub, click **Upload an existing file** and drag the contents of the `contact_book_project` folder.
   - **Use GitHub Desktop / Git**:
     ```bash
     git init
     git add .
     git commit -m "Initial commit - Mini Phonebook with Render deployment setup"
     git branch -M main
     git remote add origin https://github.com/<YOUR_GITHUB_USERNAME>/<YOUR_REPO_NAME>.git
     git push -u origin main
     ```

---

## Step 2: Deploy on Render

1. Go to [dashboard.render.com](https://dashboard.render.com/) and log in (or sign up with GitHub).
2. Click **New +** (top right) $\rightarrow$ select **Web Service**.
3. Select **Build and deploy from a Git repository** $\rightarrow$ choose your `mini-phonebook` repository.
4. Render will prompt you with the service settings. Fill them out as follows:

| Field | Value |
|---|---|
| **Name** | `mini-phonebook` (or your choice) |
| **Region** | Choose closest to you (e.g., Singapore, Frankfurt, Oregon) |
| **Branch** | `main` |
| **Root Directory** | `backend` |
| **Runtime** | `Python 3` |
| **Build Command** | `./build.sh` |
| **Start Command** | `gunicorn contact_book.wsgi:application` |
| **Instance Type** | `Free` |

---

## Step 3: Set Environment Variables on Render

In the **Environment Variables** section on Render, add:

| Key | Value | Notes |
|---|---|---|
| `PYTHON_VERSION` | `3.11.9` | Ensures modern Python runtime compatibility |
| `DEBUG` | `False` | Recommended for production security |
| `SECRET_KEY` | *(Click "Generate" or enter a random string)* | Security key for session encryption |
| `ALLOWED_HOSTS` | `*` | Or `your-app-name.onrender.com` |

*(Optional)*: If you want persistent PostgreSQL database instead of default SQLite, create a free **PostgreSQL Database** on Render, and copy the **Internal Database URL** into an environment variable named `DATABASE_URL`.

---

## Step 4: Click "Deploy Web Service" 🎉

1. Click **Create Web Service**.
2. Render will automatically run `./build.sh` (installing dependencies, running migrations, and compressing static assets).
3. Once the build completes, Render will provide your permanent public URL (e.g., `https://mini-phonebook.onrender.com`).

---

## ⚡ Instant Seed Initial Contacts
Once deployed, open your live URL, and the SPA will be live. You can seed contacts anytime directly in the UI or by clicking **Quick Seed** in the contact list.
