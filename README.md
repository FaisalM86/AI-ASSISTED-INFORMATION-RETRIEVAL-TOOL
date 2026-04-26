# Norwegian Educational Regulations RAG System

This project is a full-stack question answering system for Norwegian educational regulations. It includes a `FastAPI` backend, a `React + Vite` frontend, local `SQLite` storage for development, and Azure services for retrieval and answer generation.

## Project Structure

```text
.
├── backend/      # API, database, document processing
├── frontend/     # User interface
├── diagrams/     # Architecture assets
└── presentation/ # Presentation assets
```

## Requirements

Install these before starting:

- `Python 3.10+`
- `Node.js 18+`
- `npm`
- An Azure account with:
  - Azure OpenAI
  - Azure Cognitive Search

## Download the Project

Clone the repository:

```bash
git clone https://github.com/FaisalM86/AI-ASSISTED-INFORMATION-RETRIEVAL-TOOL.git
cd AI-ASSISTED-INFORMATION-RETRIEVAL-TOOL
```

Or download it as a ZIP from GitHub, extract it, and open a terminal in the project folder.

## Backend Setup

Move into the backend folder:

```bash
cd backend
```

Create and activate a virtual environment:

```bash
python -m venv venv
source venv/bin/activate
```

On Windows:

```bash
venv\Scripts\activate
```

Install dependencies:

```bash
pip install -r requirements.txt
```

## Backend Configuration

Create a local environment file:

```bash
cp .env.example .env
```

Then edit `backend/.env` and replace the placeholder values with your own.

For local development, use SQLite:

```env
DATABASE_URL=sqlite+aiosqlite:///./rag_database.db
LOCAL_STORAGE_PATH=./storage/documents
```

Required values:

```env
DATABASE_URL=sqlite+aiosqlite:///./rag_database.db

AZURE_OPENAI_ENDPOINT=your-azure-openai-endpoint
AZURE_OPENAI_API_KEY=your-azure-openai-api-key
AZURE_OPENAI_EMBEDDING_DEPLOYMENT=your-embedding-deployment-name
AZURE_OPENAI_CHAT_DEPLOYMENT=your-chat-deployment-name

AZURE_SEARCH_ENDPOINT=your-azure-search-endpoint
AZURE_SEARCH_API_KEY=your-azure-search-api-key
AZURE_SEARCH_INDEX_NAME=your-index-name

LOCAL_STORAGE_PATH=./storage/documents

JWT_SECRET_KEY=your-own-secret-key
JWT_ALGORITHM=HS256
JWT_EXPIRATION_MINUTES=1440
```

Generate a secret key locally if needed:

```bash
openssl rand -hex 32
```

Important:

- Do not commit `.env` files to GitHub
- Do not place real secrets in this README

## Initialize the Backend

From the `backend` folder, run:

```bash
alembic upgrade head
python init_database.py
```

This creates the database tables and a default admin user.

Default local admin credentials:

- Username: `admin`
- Password: `admin123`

Change that password before using the app outside local testing.

## Start the Backend

From `backend/`:

```bash
uvicorn app.main:app --reload
```

The backend runs at:

```text
http://localhost:8000
```

Health check:

```text
http://localhost:8000/health
```

## Frontend Setup

Open a new terminal and move into the frontend folder:

```bash
cd frontend
```

Install dependencies:

```bash
npm install
```

Create the frontend environment file:

```bash
cp .env.example .env
```

Set the API URL in `frontend/.env`:

```env
VITE_API_BASE_URL=http://localhost:8000
```

## Start the Frontend

From `frontend/`:

```bash
npm run dev
```

The frontend usually runs at:

```text
http://localhost:5173
```

## Start the Application

1. Start the backend from `backend/`
2. Start the frontend from `frontend/`
3. Open `http://localhost:5173` in your browser

Available routes:

- `/` for the main user page
- `/login` for admin login
- `/admin` for the admin dashboard

## Typical Local Usage

1. Log in with the admin account
2. Upload PDF documents from the admin page
3. Preprocess and index the documents
4. Return to the home page and ask questions

## Troubleshooting

If the backend fails to start:

- Confirm `backend/.env` exists
- Confirm your Azure values are filled in
- Confirm the virtual environment is activated
- Re-run `pip install -r requirements.txt`

If the frontend cannot connect to the backend:

- Confirm the backend is running on `http://localhost:8000`
- Confirm `frontend/.env` contains `VITE_API_BASE_URL=http://localhost:8000`
- Restart the frontend server after editing `.env`

If you want a fresh local database:

```bash
cd backend
rm -f rag_database.db
alembic upgrade head
python init_database.py
```

## Security

Before uploading this repository to GitHub:

- Keep real secrets only in local `.env` files
- Never commit API keys, tokens, or connection strings
- Replace the default admin credentials for any real deployment
