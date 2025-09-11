
#THIS IS STILL A WORK IN PROGRESS 
# SUNY Bridge MVP  
End-to-end transcript transfer evaluation system for SUNY schools.

---

## Overview
SUNY Bridge helps students understand how their courses transfer between SUNY institutions by:
- Parsing transcript text into structured course data  
- Mapping courses between source and target schools  
- Identifying unmet program requirements  
- Suggesting next-semester course plans  

---

## Tech Stack
- **Backend**: FastAPI, SQLModel, PostgreSQL, Alembic  
- **Frontend**: Next.js (App Router), TypeScript, TailwindCSS, shadcn/ui  
- **Infrastructure**: Docker Compose  
- **Testing**: Pytest  
- **Other**: Regex-based transcript parsing, seed data for equivalencies  

---

## Data Model
```
Schools (6 seed schools)
├── Programs (CS, Business per school)
│   ├── Program Requirements (exact, bucket, credit_total rules)
│   └── Courses (150-200 seed courses)
└── Equivalencies (source → target mappings)

Transcripts
├── Parsed Courses (code, title, credits, grade, confidence)
└── Transfer Plan Results
```

---

## Quick Start

1. **Setup Environment**
   ```bash
   cp env.example .env
   cp api/env.example api/.env
   cp web/env.example web/.env
   ```

2. **Run Demo**
   ```bash
   bash scripts/demo.sh
   ```

3. **Access Application**
   - Web UI: [http://localhost:3000](http://localhost:3000)  
   - API Docs: [http://localhost:8000/docs](http://localhost:8000/docs)

---

## API Endpoints
- `GET /health` → Health check  
- `POST /api/transcripts/parse` → Parse transcript text  
- `POST /api/plan` → Generate transfer plan  
- `GET /api/programs?school=KEY` → List programs for school  

---

## Acceptance Criteria
✅ Docker Compose brings up all services  
✅ Parse FSC transcript with ≥90% accuracy  
✅ Generate SBU CS transfer plan with:  
- Mapped course equivalencies  
- Unmet requirements (exact, bucket, credit_total)  
- GPA and residency evaluation  
- 12–16 credit next-term suggestions  
✅ All tests pass (pytest)  
✅ Demo script runs end-to-end  

---

## Limitations & Next Steps
- **Data Source**: Seed data is curated for demo purposes  
- **Verification**: Always verify with official registrar equivalency guides  
- **Citation URLs**: Placeholder URLs provided; link to official sources  
- **OCR**: Not included in MVP (paste text only)  
- **Auth**: No authentication in MVP  

---

## Legal Note
This system uses seed/curated data for demonstration.  
Always verify transfer equivalencies with official registrar sources before making academic decisions.  

---

## Development
```bash
# Run tests
cd api && python -m pytest

# View logs
docker compose logs -f

# Reset database
docker compose down -v && docker compose up
```

---

# SUNYBRIDGE
