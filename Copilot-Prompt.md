Web Application (FastAPI + React)

You are a senior full-stack engineer. Build a production-ready web application that allows users to upload large CSV files (GB-scale), process them efficiently in the backend using chunk processing, and display processing status in the frontend.

Use the following tech stack:

Backend:

FastAPI

Python 3.11+

Pandas (chunk processing)

Aiofiles (stream upload)

Uvicorn

Redis (optional, for production-ready job tracking)

Celery (optional background worker support)

UUID-based file tracking

REST API architecture

Frontend:

React 18+

Vite

TypeScript

Tailwind CSS

Axios

Modern responsive UI

Progress indicator and status polling

Architecture requirements:

Backend requirements:

Create FastAPI project structure:

backend/
├── app/
│ ├── main.py
│ ├── processor.py
│ ├── config.py
│ ├── models.py
│ ├── routes/
│ │ └── upload.py
│ └── services/
│ └── file_service.py
├── uploads/
├── processed/

Implement CSV upload endpoint:

POST /api/upload

Requirements:

Accept CSV file

Stream file upload in chunks (do NOT load entire file in memory)

Save file to uploads directory

Generate UUID file_id

Start background processing task

Return:

{
"file_id": "...",
"status": "uploaded"
}

Implement CSV processing service:

Requirements:

Use pandas.read_csv(chunksize=10000)

Process chunk-by-chunk

Example processing:

Filter rows

Validate data

Save processed output

Save output to processed folder

Update processing status

Implement status endpoint:

GET /api/status/{file_id}

Return:

{
"file_id": "...",
"status": "uploaded | processing | completed | failed",
"progress": percentage
}

Implement proper:

Error handling

Logging

Clean architecture (routes, services separation)

Async support where applicable

Add CORS middleware.

Add requirements.txt

Frontend requirements:

Create React app with structure:

frontend/
├── src/
│ ├── components/
│ │ ├── FileUpload.tsx
│ │ ├── ProgressBar.tsx
│ │ └── StatusViewer.tsx
│ ├── pages/
│ │ └── Dashboard.tsx
│ ├── services/
│ │ └── api.ts
│ ├── App.tsx
│ └── main.tsx

Frontend features:

File upload component:

Drag and drop support

Upload CSV to backend

Show upload progress

Status tracking:

Poll backend every 2 seconds

Show status:

Uploaded

Processing

Completed

Failed

Progress bar component

Display processed file download link when completed

in the CSV Processor ui ,display the start CSV Processor time and end time and time interval

Use Axios for API calls

Use Tailwind CSS for styling

API service example:

POST /api/upload
GET /api/status/{file_id}

Production requirements:

Environment variables support

Config file

Docker support

Proper folder structure

Clean and maintainable code

Modular components

Optional advanced features:

Redis for status storage

Celery worker for background processing

WebSocket progress updates

Multiple file uploads

Deliverables:

Complete FastAPI backend code

Complete React frontend code

requirements.txt

package.json

Dockerfile for backend and frontend

README.md with setup instructions

Ensure code is production-ready, clean, and scalable.