@echo off
echo Starting CI Agent API...
cd /d "%HOME%\site\wwwroot"
gunicorn --bind=0.0.0.0:%HTTP_PLATFORM_PORT% --timeout 600 ci_system.ci_agent:app
