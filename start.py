import subprocess
import sys
import os

def run(cmd, **kwargs):
    result = subprocess.run(cmd, **kwargs)
    if result.returncode != 0:
        sys.exit(result.returncode)

frontend_dir = os.path.join(os.path.dirname(__file__), "frontend")

print("Installing Python dependencies...")
run([sys.executable, "-m", "pip", "install", "-r", "requirements.txt"])

print("Installing and building frontend...")
run("npm install", cwd=frontend_dir, shell=True)
run("npm run build", cwd=frontend_dir, shell=True)

print("Starting server at http://localhost:8000 ...")
run([sys.executable, "-m", "uvicorn", "server:app"], cwd=os.path.dirname(__file__))
