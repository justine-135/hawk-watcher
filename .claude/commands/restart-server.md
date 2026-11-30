# restart-server

Kill all running server processes (node, python, uvicorn) and start the project server fresh on port 8000.

## Steps

1. Find and kill all running server processes:
```powershell
Get-Process | Where-Object { $_.Name -match "node|python|uvicorn" } | Stop-Process -Force -Confirm:$false
```

2. Start the server:
```bash
cd "C:/Code/Next/ServiceCo/test" && python start.py
```

## Instructions for Claude

When this skill is invoked:

1. Run the PowerShell command to stop all matching processes (node, python, uvicorn). Do not prompt — just stop them.
2. Report how many processes were killed.
3. Start the server with: `python start.py` using `run_in_background: true` from the project root `C:\Code\Next\ServiceCo\test`.
4. Confirm the server is starting and report the URL: http://localhost:8000
