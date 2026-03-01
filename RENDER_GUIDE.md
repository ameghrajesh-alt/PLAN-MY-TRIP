# 🚀 Free Deployment Guide (No Credit Card Required)

Since Firebase requires a credit card for its "Blaze" plan, we will use **Render.com**. It allows you to host Python Flask apps for **FREE** without any credit card.

## 1. Create a Render Account
1.  Go to [Render.com](https://render.com/).
2.  Sign up using your **GitHub** account (best for automatic updates).

## 2. Prepare Your Code
I have already created the necessary files in your `aitrip` folder:
- `requirements.txt`: Includes `gunicorn` for the web server.
- `app.py`: Your main Flask application.

## 3. Deploy to Render
1.  **Push your code to GitHub**: Create a repository and upload all files from your `aitrip` folder.
2.  **Create a New Web Service**: In the Render Dashboard, click **New +** -> **Web Service**.
3.  **Connect GitHub**: Select your `aitrip` repository.
4.  **Settings**:
    - **Name**: `voyage-ai-trip`
    - **Environment**: `Python 3`
    - **Build Command**: `pip install -r requirements.txt`
    - **Start Command**: `gunicorn app:app`
    - **Plan**: Select **Free** ($0/month).

## 4. Add Your API Keys (Crucial)
In the Render dashboard, go to the **Environment** tab and add these secrets:
- `GEMINI_API_KEY`: (Your Gemini Key)
- `UNSPLASH_ACCESS_KEY`: (Your Unsplash Key)
- `FLASK_SECRET_KEY`: (Any random text)

## Done!
Render will give you a link like `https://voyage-ai-trip.onrender.com`. Your app is now live forever for free!

> [!NOTE]
> On the free plan, the app might take a few seconds to "wake up" the first time you visit it after some inactivity.
