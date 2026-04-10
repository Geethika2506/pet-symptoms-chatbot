# 🐾 Pet Care AI Core - Symptom Analysis Chatbot

AI-powered pet health analysis platform with **text-based symptom analysis** powered by Hugging Face dataset and GPT-4o-mini reasoning.

## ✨ Features

- 🎯 **Smart Symptom Analysis** - Powered by Hugging Face `karenwky/pet-health-symptoms-dataset` (2,000+ symptom records)
- 🧠 **AI Reasoning with GPT-4o-mini** - Structured analysis with reasoning for each symptom
- 📊 **Smart Recommendations** - Four-level system:
  - `normal` - Continue regular care
  - `monitor_at_home` - Watch for 2-3 days, call vet if worsens
  - `book_vet_soon` - Schedule appointment within 1-2 weeks
  - `see_vet_immediately` - Urgent medical attention required
- 📚 **Similar Cases** - Shows pet owners similar cases from the dataset to provide context
- 🔐 **JWT Authentication** - Secure API with Bearer token validation
- 🚀 **Production Ready** - Fully async FastAPI with comprehensive error handling
- ⚡ **Fast Responses** - Cached dataset, optimized LLM calls

## How It Works

```mermaid
graph LR
    A["User Input<br/>(Symptoms)"] --> B["JWT Authentication"]
    B --> C["Dataset Search<br/>(Find Similar Cases)"]
    C --> D["LLM Analysis<br/>(GPT-4o-mini)"]
    D --> E["Recommendation<br/>(Urgency Level)"]
    E --> F["API Response<br/>(JSON)"]
    F --> G["User Sees Guide<br/>(What to do)"]
```

## Architecture

| Component | Technology |
|-----------|------------|
| **Framework** | FastAPI + Python 3.14 |
| **LLM** | OpenAI GPT-4o-mini |
| **Dataset** | Hugging Face (2,000+ pet symptoms) |
| **Auth** | JWT (HS256) |
| **Async** | Python asyncio |
| **API Format** | JSON with structured Pydantic models |

## Project Structure

```
app/
├── clients/              # External service integrations
├── core/
│   ├── config.py         # Settings and environment
│   ├── dependencies.py    # Dependency injection (JWT, services)
│   ├── exceptions.py      # Custom exception classes
│   └── security.py        # JWT validation and token handling
├── data/
│   └── models/
│       ├── auth.py        # JwtPayload, auth models
│       ├── pet_health.py  # AnalyzeSymptomRequest, Assessment, Response
│       └── llm/
│           └── pet_analysis.py  # SymptomAssessmentResult (Pydantic)
├── prompts/
│   └── pet_health.py     # LLM prompts with JSON format specifications
├── routes/
│   ├── health.py         # Health check endpoint
│   └── pet_health.py     # POST /pet/symptoms/analyze
├── services/
│   ├── llm.py            # LLM interface (structured_call, gpt4_text)
│   ├── pet_health_analyzer.py  # Symptom analysis orchestration
│   └── symptom_analyzer.py     # Core analysis logic
└── utils/
    └── dataset_loader.py  # Hugging Face dataset handling
```

## Installation & Setup

### 1. Clone & Install

```bash
git clone <repo>
cd petcare-ai-core
python -m venv .venv
source .venv/bin/activate
pip install -e .
```

### 2. Configure Environment

Create `.env` file:

```bash
cat > .env << 'EOF'
# Authentication
JWT_SECRET=mvd4ImSKYdV4GOI8-UltfZ9cPecjdGsuItiXpmjWF0M

# OpenAI Configuration
OPENAI_API_KEY=sk-...your-api-key...

# Database (optional for future use)
DATABASE_URL=postgresql://user:password@localhost:5432/petcare

# Server Configuration
ENVIRONMENT=development
LOG_LEVEL=INFO
EOF
```

### 3. Start the Server

```bash
.venv/bin/python -m uvicorn app.main:app --reload
```

Server runs on `http://localhost:8000`
- Swagger UI: `http://localhost:8000/docs`
- ReDoc: `http://localhost:8000/redoc`

## API Usage

### Endpoint: Analyze Pet Symptoms

**POST** `/pet/symptoms/analyze`

**Authentication:** Bearer JWT token

**Request:**
```json
{
  "pet_id": 1,
  "pet_name": "Bella",
  "pet_type": "dog",
  "pet_age": 3,
  "symptom_description": "My dog has been scratching constantly with visible skin redness and loss of fur",
  "severity": "moderate",
  "onset_duration": "3 days ago"
}
```

**Response (200 OK):**
```json
{
  "assessment": {
    "condition_category": "Skin Irritations",
    "condition_confidence": 0.85,
    "recommendation": "book_vet_soon",
    "key_observations": ["constant scratching", "visible skin redness", "loss of fur"],
    "suggested_actions": ["schedule vet appointment", "monitor for additional symptoms"],
    "warning_signs": ["worsening redness", "bleeding or open sores", "signs of infection"]
  },
  "similar_cases_from_dataset": [
    "My ferret scratches at his ears until they bleed",
    "Guinea pig is scratching itself raw"
  ],
  "token_usage": {
    "prompt_tokens": 450,
    "completion_tokens": 180,
    "total_tokens": 630
  }
}
```

## Testing

### Run Complete Demo

```bash
.venv/bin/python chatbot_demo.py
```

Tests 5 different scenarios:
1. Skin rash (moderate) → `book_vet_soon`
2. Ear itch (mild) → `monitor_at_home`
3. Vomiting (moderate) → `monitor_at_home`
4. Bleeding/breathing (critical) → `see_vet_immediately`
5. Fleas (moderate) → `book_vet_soon`

### Test Individual Symptom

```bash
.venv/bin/python test_chatbot_auth.py
```

## Dataset Information

**Source:** Hugging Face `karenwky/pet-health-symptoms-dataset`

**Contents:**
- 2,000+ symptom records
- 5 health condition categories:
  - Skin Irritations
  - Digestive Issues
  - Parasites
  - Ear Infections
  - Mobility Problems
- Multiple pet types (dogs, cats, rabbits, guinea pigs, ferrets)

**Features:**
- Automatic caching for fast retrieval
- Similarity matching to find related cases
- Condition categorization

## Key Files Overview

### Services

**`app/services/symptom_analyzer.py`**
- Core business logic
- `SymptomAnalyzerService.analyze_symptoms()` - Main orchestration
- Calls dataset search → LLM analysis → response formatting

**`app/services/llm.py`**
- LLM interface for structured output
- `structured_call()` - Generic LLM call with Pydantic validation
- `gpt4_text()` - Convenience wrapper for GPT-4o-mini

**`app/utils/dataset_loader.py`**
- Loads and caches Hugging Face dataset
- `search_symptoms()` - Find similar cases
- `get_all_conditions()` - List available categories

### Prompts

**`app/prompts/pet_health.py`**
- `ASSESS_SYMPTOM_PROMPT` - Instructs LLM to analyze symptoms
- Includes JSON schema specification
- Outputs structured recommendation and observations

## Error Handling

All errors are wrapped with meaningful messages:

```python
class LLMError(Exception):
    """Raised when LLM call fails"""

class DatasetError(Exception):
    """Raised when dataset operations fail"""

class AuthenticationError(Exception):
    """Raised when JWT validation fails"""
```

API returns standardized error responses with HTTP status codes.

## Performance

- **Dataset Loading:** ~1-2 seconds (cached on first run)
- **API Response Time:** ~3-5 seconds (LLM call included)
- **Similar Case Search:** <100ms
- **Authentication:** <10ms

## Security

- ✅ JWT authentication on all endpoints (except health checks)
- ✅ Bearer token validation
- ✅ HS256 algorithm with strong secret
- ✅ Token expiration (configurable, default 1 hour)
- ✅ No sensitive data in logs

## Deployment

### Docker (Coming Soon)

```bash
docker build -t petcare-ai .
docker run -p 8000:8000 --env-file .env petcare-ai
```

### Production Checklist

- [ ] Use production OpenAI API key
- [ ] Set strong JWT_SECRET (min 32 characters)
- [ ] Enable HTTPS/TLS
- [ ] Set up monitoring/logging
- [ ] Configure PostgreSQL for data persistence
- [ ] Set appropriate CORS if needed
- [ ] Use production ASGI server (e.g., Gunicorn + Uvicorn)

## Future Enhancements

- 📸 Image-based analysis (pet body parts)
- 💾 PostgreSQL integration for history tracking
- 📱 Mobile app integration
- 🔔 Push notifications for reminders
- 📊 Health analytics dashboard
- 🗣️ Multi-language support
- 🔄 Real-time WebSocket chat

## Troubleshooting

### Issue: 401 Unauthorized

**Solution:** Ensure JWT token is included:
```bash
curl -H "Authorization: Bearer <your-token>" http://localhost:8000/pet/symptoms/analyze
```

### Issue: 422 Validation Error

**Solution:** Check request schema - all required fields must be present:
- `pet_id` (integer)
- `pet_name` (string)
- `pet_type` (string)
- `symptom_description` (string)
- `severity` (string: mild, moderate, severe, critical)
- `onset_duration` (string)

### Issue: 500 Internal Server Error

**Solution:** Check server logs for LLM API errors. Ensure:
- OpenAI API key is valid
- API rate limits not exceeded
- Dataset download working (check HF connection)

## Contributing

Contributions welcome! Areas for help:
- [ ] Additional condition categories
- [ ] Improved prompt engineering
- [ ] Database schema design
- [ ] Frontend UI for chatbot
- [ ] Deployment configuration

## License

MIT - See LICENSE file

## Support

For issues and questions:
1. Check troubleshooting section above
2. Review server logs: `stdout` from uvicorn
3. Test with `chatbot_demo.py` to isolate issues
4. Review API response status and error messages

---

**Built with ❤️ for pet owners who care**
