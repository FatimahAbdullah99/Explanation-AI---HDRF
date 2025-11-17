# Job Fit Explainer

A simple, production-ready FastAPI application that uses DeepSeek LLM (via OpenAI-compatible API) to analyze and explain why a job fits a user profile.

## Features

- **JSON API** endpoint for job fit analysis
- **Simple HTML UI** (no React, no npm) for easy interaction
- **Bilingual support**: Arabic (ar) and English (en)
- **Heuristic fallback** mechanism when LLM calls fail
- **Detailed analysis** including:
  - Overall summary
  - Fit reasons with evidence
  - Skill match matrix
  - Identified gaps with upskilling suggestions
  - Confidence score
  - Warnings for incomplete data

## Tech Stack

- **Python 3.10+**
- **FastAPI** - Modern web framework
- **Jinja2** - HTML templating
- **AsyncOpenAI** - LLM client (OpenAI-compatible)
- **DeepSeek API** - LLM provider
- **Uvicorn** - ASGI server
- **Pydantic** - Data validation
- **Tenacity** - Retry logic

## Project Structure

```
job-fit-simple/
├── app/
│   ├── __init__.py
│   ├── main.py           # FastAPI app setup
│   ├── api.py            # API routes
│   ├── schemas.py        # Pydantic models
│   ├── llm_client.py     # LLM client with DeepSeek
│   ├── prompt_templates.py # Prompt templates
│   ├── utils.py          # Utility functions & fallback
│   ├── config.py         # Configuration management
│   ├── templates/
│   │   └── index.html    # Main HTML UI
│   └── static/
│       ├── css/
│       │   └── style.css # Styling
│       └── js/
│           └── app.js    # Frontend JavaScript
├── requirements.txt      # Python dependencies
├── .env.example          # Environment variables example
└── README.md             # This file
```

## Setup Instructions

### 1. Create Virtual Environment

```bash
python3 -m venv .venv
source .venv/bin/activate
```

On Windows:
```bash
python -m venv .venv
.venv\Scripts\activate
```

### 2. Install Dependencies

```bash
pip install -r requirements.txt
```

### 3. Configure Environment Variables

Create a `.env` file from the example:

```bash
cp .env.example .env
```

Edit `.env` and add your DeepSeek API key:

```env
OPENAI_API_KEY=sk-your-actual-api-key-here
OPENAI_BASE_URL=https://api.deepseek.com
OPENAI_MODEL=deepseek-chat
DEBUG=true
```

**Note**: You can get a DeepSeek API key from [DeepSeek's website](https://platform.deepseek.com/).

### 4. Run the Application

```bash
uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload
```

The `--reload` flag enables auto-reload during development.

### 5. Access the Application

- **Web UI**: http://127.0.0.1:8000
- **API Docs**: http://127.0.0.1:8000/docs (Swagger UI)
- **Alternative API Docs**: http://127.0.0.1:8000/redoc (ReDoc)
- **Health Check**: http://127.0.0.1:8000/health

## Docker

Run the application in a container using the included Dockerfile.

### 1. Build the image

```bash
docker build -t job-fit-simple .
```

### 2. Create your `.env`

```bash
cp .env.example .env
# then edit .env and put a real OPENAI_API_KEY
```

### 3. Run the container

```bash
docker run --env-file .env -p 8000:8000 job-fit-simple
```

### 4. Access the UI

- http://localhost:8000

## API Usage

### Endpoint: `POST /v1/explain-fit`

**Request Body:**
```json
{
  "user_text": "User profile text here...",
  "job_text": "Job description text here...",
  "language": "ar"  // Optional: "ar" or "en", default "ar"
}
```

**Response:**
```json
{
  "summary": "Overall summary of the fit",
  "fit_reasons": [
    {
      "reason": "Explanation of fit reason",
      "evidence_from_user": ["Evidence 1", "Evidence 2"],
      "evidence_from_job": ["Evidence 1"]
    }
  ],
  "skill_match_matrix": [
    {
      "job_requirement": "Required skill",
      "matched_user_signals": ["Matching signal"],
      "match_strength": "High|Medium|Low",
      "notes": "Additional notes"
    }
  ],
  "gaps": [
    {
      "gap": "Missing skill/requirement",
      "suggested_upskilling": "Suggestion to address gap"
    }
  ],
  "confidence": 85,
  "warnings": ["Warning messages if any"]
}
```

### Example using cURL:

```bash
curl -X POST "http://127.0.0.1:8000/v1/explain-fit" \
  -H "Content-Type: application/json" \
  -d '{
    "user_text": "Software engineer with 5 years experience in Python and web development...",
    "job_text": "We are looking for a senior Python developer with experience in FastAPI...",
    "language": "en"
  }'
```

## How It Works

1. **User Input**: User provides profile text and job description via the web UI or API
2. **LLM Processing**: The application sends prompts to DeepSeek LLM via OpenAI-compatible API
3. **Response Parsing**: LLM response is parsed and validated against the expected schema
4. **Fallback Mechanism**: If LLM fails, a heuristic keyword-based analysis is used with low confidence
5. **Results Display**: Results are formatted and displayed in the UI or returned as JSON

## Features Details

### LLM Client (`llm_client.py`)
- Uses `AsyncOpenAI` for async API calls
- Implements retry logic with exponential backoff (tenacity)
- JSON response parsing with repair attempts
- Falls back to heuristic analysis on failure

### Prompt Templates (`prompt_templates.py`)
- Bilingual system and user prompts
- Structured instructions for consistent output
- Enforces JSON-only responses

### Heuristic Fallback (`utils.py`)
- Keyword extraction and overlap calculation
- Simple skill matching based on keyword intersection
- Provides basic analysis when LLM is unavailable

## Development

### Running in Development Mode

```bash
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

### Running in Production

For production, use a production ASGI server:

```bash
uvicorn app.main:app --host 0.0.0.0 --port 8000 --workers 4
```

Or use Gunicorn with Uvicorn workers:

```bash
gunicorn app.main:app -w 4 -k uvicorn.workers.UvicornWorker --bind 0.0.0.0:8000
```

## Troubleshooting

### Common Issues

1. **"OPENAI_API_KEY is required"**
   - Make sure you've created a `.env` file with your API key
   - Check that the `.env` file is in the project root

2. **LLM calls failing**
   - Verify your API key is valid
   - Check your internet connection
   - Ensure DeepSeek API is accessible from your network

3. **Port already in use**
   - Change the port: `--port 8001`
   - Or kill the process using port 8000

4. **Import errors**
   - Make sure virtual environment is activated
   - Reinstall dependencies: `pip install -r requirements.txt`

## License

This project is provided as-is for educational and development purposes.

## Contributing

Feel free to submit issues or pull requests for improvements!

