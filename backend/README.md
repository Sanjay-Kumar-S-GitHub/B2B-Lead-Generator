# Product Analysis Service

The Product Analysis Service transforms an unstructured B2B product description into a structured Product Analysis JSON that will later be used for ICP generation.

## Prerequisites
- Python 3.12+

## Installation

1. Create a virtual environment and activate it:
   ```bash
   python -m venv venv
   source venv/bin/activate  # On Windows use: venv\Scripts\activate
   ```

2. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```

## Environment Setup

1. Copy `.env.example` to `.env`:
   ```bash
   cp .env.example .env
   ```
2. Update `.env` with your Google Gemini API Key.

## Running Locally

Start the development server using `fastapi`:
```bash
fastapi dev app/main.py
```
Or using `uvicorn` directly:
```bash
uvicorn app.main:app --reload
```

The API will be available at `http://127.0.0.1:8000`.

## Sample API Request

```bash
curl -X POST "http://127.0.0.1:8000/analyze-product" \
     -H "Content-Type: application/json" \
     -d '{"product_description": "We provide AI-powered inventory forecasting software for retail chains."}'
```

## Sample API Response

```json
{
  "product_category": "Inventory Forecasting",
  "product_type": "B2B SaaS",
  "core_capabilities": [
    "Demand Forecasting",
    "Sales Trend Analysis"
  ],
  "problems_solved": [
    "Stockouts",
    "Excess Inventory"
  ],
  "business_benefits": [
    "Reduced Inventory Costs",
    "Improved Inventory Efficiency"
  ],
  "primary_users": [
    "Inventory Managers",
    "Supply Chain Teams"
  ],
  "deployment_model": "Cloud",
  "target_use_cases": [
    "Retail Inventory Planning"
  ]
}
```
