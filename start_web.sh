#!/bin/bash
# Start script for the new Web App

echo "==========================================="
echo " Starting CMS FastAPI Backend (Port 8000) "
echo "==========================================="
cd backend
source ../.venv/bin/activate
# Start FastAPI backend in the background
uvicorn main:app --reload --port 8001 &
BACKEND_PID=$!

echo "==========================================="
echo " Starting CMS React Frontend (Port 5173)  "
echo "==========================================="
cd ../frontend
# Start Vite frontend in the background
npm run dev &
FRONTEND_PID=$!

echo "Web App is now running!"
echo "• Frontend: http://localhost:5173"
echo "• Backend API Docs: http://localhost:8000/docs"
echo ""
echo "Press [CTRL+C] to stop both servers."

# Trap SIGINT (Ctrl+C) to kill background processes
trap "kill $BACKEND_PID $FRONTEND_PID; exit" SIGINT

# Keep script running
wait
