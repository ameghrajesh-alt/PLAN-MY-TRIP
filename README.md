# Deployment Guide: Plan My Trip on Hostinger

Follow these steps to deploy your Flask application on Hostinger's Python hosting.

## 1. Prepare Your Files
Ensure you have the following files in your project root:
- `app.py` (Main entry point)
- `ai_service.py`
- `requirements.txt`
- `dotenv` (Environment variables)
- `static/` and `templates/` folders
- `travel.db` (The database file, or let it be created automatically)

## 2. Setting Up Python on Hostinger
1. Log in to your Hostinger hPanel.
2. Search for **Python App** under the Advanced section.
3. Create a new application:
   - **Application Name**: `voyage-ai`
   - **Application URL**: Select your domain.
   - **Application Startup File**: `app.py`
   - **Python Version**: Choose 3.10 or later.

## 3. Upload Files
Use File Manager to upload your project files to the application directory.

## 4. Install Dependencies
In the Python App manager:
1. Find the **pip install** section or enter the terminal.
2. Run: `pip install -r requirements.txt`

## 5. Configure Environment Variables
You can either upload your `dotenv` file or set them in the Hostinger panel:
- `GEMINI_API_KEY`: Your Google AI key.
- `UNSPLASH_ACCESS_KEY`: Your Unsplash key.
- `FLASK_SECRET_KEY`: A random secure string.
- `PORT`: 5000 (usually handled by the web server proxy).

## 6. Restart the App
Click the **Restart** button in the Python App manager. Your site should now be live!

> [!TIP]
> Make sure to check the logs in the Hostinger panel if you encounter any "500 Internal Server Error".
