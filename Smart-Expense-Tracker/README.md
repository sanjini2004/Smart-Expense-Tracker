# Smart Expense Tracker

A beginner-friendly expense tracker built with HTML, CSS, JavaScript, Python Flask, and SQLite. It is prepared for Docker and Jenkins deployment on AWS EC2.

## Features
- Dashboard with current-month spending total
- Add expenses with category, date, and optional notes
- View expense history
- Delete an expense
- SQLite database stored persistently in a Docker volume

## Run locally
1. Install Python 3.10 or newer.
2. Open a terminal in this folder.
3. Install dependencies: `pip install -r requirements.txt`
4. Start the app: `python app.py`
5. Open `http://127.0.0.1:5000`.

## Run with Docker
Run `docker compose up --build -d`, then open `http://localhost:5000`.
Stop with `docker compose down`. The named Docker volume preserves the database when the container is recreated.

## Jenkins + AWS EC2 notes
- Push this folder to a GitHub repository.
- Configure a Jenkins Pipeline job to use the repository's `Jenkinsfile`.
- The Jenkins agent must have Docker installed and permission to run Docker commands.
- Allow inbound TCP port 5000 in the EC2 security group if you want to access the app directly. Restrict access as appropriate; for a public production deployment, use a reverse proxy and HTTPS.
- The included Jenkinsfile deploys the container on the same EC2 host/agent where the pipeline runs.
- Replace the example secret with a long random value and store it securely before a real deployment.

## Important
This is a learning/demo project. It does not include user accounts or private multi-user data separation. Do not enter sensitive financial information.
