# Firebase Deployment Guide - VoyageAI

You are now ready to deploy your application to Firebase! I have organized the project structure and created all necessary configuration files.

## Project Structure
- `public/`: Contains your frontend files (`index.html`, `style.css`, `script.js`).
- `functions/`: Contains your Python Flask backend, adapted for Firebase Functions.
- `firebase.json`: Configuration for Hosting rewrites and Functions deployment.
- `.firebaserc`: Links the project to your Firebase project ID.

## Prerequisites
1.  **Node.js**: Ensure Node.js is installed on your computer.
2.  **Firebase CLI**: Install it by running:
    ```powershell
    npm install -g firebase-tools
    ```
3.  **Local Terminal**: Run these commands in the terminal on **your computer** (where your project files are), NOT in the Google Cloud Shell browser terminal, unless you upload your files there.

## Deployment Steps

### 1. Login & Initialize
Open your terminal in the `aitrip` directory and run:
```powershell
firebase login
```

### 2. Verify Project ID
Your `.firebaserc` is already set up with your project ID: `planmytrip-project11`.
If you wish to switch projects, you can run:
```powershell
firebase use planmytrip-project11
```

### 3. Deploy
Run the following command to push everything to Firebase:
```powershell
firebase deploy
```

## ⚠️ Important Note on Database
In this Firebase setup, the app uses a temporary SQLite database (`/tmp/travel.db`). 
- **The data will be lost** whenever the Function instance restarts or goes idle.
- For a persistent database, you should migrate the code in `functions/main.py` to use **Firebase Firestore**. 

## Accessing Your App
Once deployed, Firebase will provide you with a URL (e.g., `https://voyageai-app.web.app`). Your API will be accessible at `/api/`.
