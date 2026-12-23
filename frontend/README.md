# PharmaDMS Frontend

React + Vite frontend integrated with the FastAPI backend in the parent folder.

## Run

1. Start the FastAPI backend from the project root:
   `uvicorn app.main:app --reload`
2. In this folder, install dependencies:
   `npm install`
3. Copy `.env.example` to `.env` and set `VITE_API_URL` if your API is not on `http://127.0.0.1:8000`.
4. Start the frontend:
   `npm run dev`

Open the URL printed by Vite (usually http://localhost:5173).

## Connected API areas

- Authentication: `/auth/login`, `/auth/me`
- Users: `/admin/users`
- Departments: `/admin/departments`
- Documents: `/documents`
- Workflow: `/documents/{id}/submit`, `/hod-review`, `/qa-review`, `/workflow`
- Attachments, comments and audit logs: `/documents/{id}/attachments`, `/comments`, `/audit-logs`
- Downloads: `/attachments/{id}/download`, `/documents/{id}/sop-pdf`

Role IDs in the create-user form follow the seeded order in `app/seeds/seed.py` (Admin, Initiator, HOD, QA). If roles are recreated with different IDs, update the `roleOptions` constant in `src/App.jsx`.
