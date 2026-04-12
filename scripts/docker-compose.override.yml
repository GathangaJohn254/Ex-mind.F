version: '3.8'

services:
  backend:
    volumes:
      - ./backend:/app
    environment:
      FLASK_ENV: development
      FLASK_DEBUG: 1
    command: python run.py

  frontend:
    build:
      context: ./frontend
      dockerfile: Dockerfile.dev
    volumes:
      - ./frontend:/app
      - /app/node_modules
    environment:
      VITE_API_URL: http://localhost:5000/api/v1
      VITE_WS_URL: ws://localhost:5000
    command: npm run dev -- --host 0.0.0.0