# Software Architecture & Technical Design Blueprint
## AI-Native B2B Lead Intelligence Platform

**Document Type:** Software Design Document (SDD)  
**Version:** 1.0  
**Classification:** Internal Engineering Reference  
**Status:** Active  

---

## Table of Contents

1. [Project Overview](#1-project-overview)
2. [System Requirements](#2-system-requirements)
3. [System Architecture](#3-system-architecture)
4. [High-Level Architecture Diagram](#4-high-level-architecture-diagram)
5. [Detailed Execution Workflow](#5-detailed-execution-workflow)
6. [Request Flow Sequence Diagram](#6-request-flow-sequence-diagram)
7. [Module Breakdown](#7-module-breakdown)
8. [API Design](#8-api-design)
9. [Data Schema](#9-data-schema)
10. [Database Design](#10-database-design)
11. [Service Directory](#11-service-directory)
12. [Embedding Pipeline](#12-embedding-pipeline)
13. [Hybrid Ranking](#13-hybrid-ranking)
14. [Error Handling](#14-error-handling)
15. [Security](#15-security)
16. [Performance Optimization](#16-performance-optimization)
17. [Scalability](#17-scalability)
18. [System Architecture Diagram](#18-system-architecture-diagram)
19. [User Workflow Diagram](#19-user-workflow-diagram)
20. [Project Directory](#20-project-directory)
21. [Tech Stack Justification](#21-tech-stack-justification)
22. [Design Patterns](#22-design-patterns)
23. [Future Enhancements](#23-future-enhancements)

---

## 1. Project Overview

### 1.1 Business Problem

B2B sales teams and founders spend an enormous amount of time manually identifying, qualifying, and researching potential customers. Traditional CRM tools and lead databases (Apollo, ZoomInfo) require the user to already know who they are targeting, provide stale or incomplete data, and lack the contextual intelligence to understand *why* a company might be a good fit for a specific product. The result is:

- Low-quality, high-volume outbound campaigns
- Wasted sales cycles on poorly-qualified prospects
- Inability to translate product differentiation into targeted discovery

### 1.2 Motivation

The convergence of Large Language Models (LLMs), real-time business data APIs, and modern embedding-based semantic search creates an unprecedented opportunity to build an **intelligent, autonomous lead discovery pipeline** — one that can reason about a product, model the ideal customer, discover real companies, semantically evaluate fit, and rank them by probability of conversion. This represents a fundamental shift from manual research to **AI-native sales intelligence**.

### 1.3 Solution

The platform accepts an unstructured product description from the user and orchestrates a multi-stage AI pipeline to deliver a ranked list of companies most likely to purchase the product. The pipeline combines:

1. **LLM-based reasoning** (via Gemini) to parse and structure product intent and generate an Ideal Customer Profile (ICP)
2. **Real-world data retrieval** (via Google Places API) to discover actual, geographically relevant businesses
3. **Semantic enrichment** via asynchronous website scraping to understand each company's actual business context
4. **Local embedding models** to compute semantic similarity between the ICP and each company
5. **Rule-based heuristics** for deterministic domain-matching signals
6. **A hybrid ranking algorithm** that fuses both signals into a single, interpretable score

### 1.4 Core Features

| Feature | Description |
|---|---|
| **Product Analysis** | Transforms an unstructured product description into a structured analysis JSON via Gemini |
| **ICP Generation** | Derives a detailed Ideal Customer Profile from product analysis, defining target industries, pain points, buyer personas, and decision-makers |
| **Company Discovery** | Queries the Google Places API using AI-generated search terms to retrieve real businesses |
| **Website Enrichment** | Asynchronously scrapes each company's public website to extract business-context text |
| **Semantic Ranking** | Embeds both the ICP and each enriched company into a shared vector space and computes cosine similarity |
| **Rule Scoring** | Applies deterministic heuristics (industry match, category match, keyword match) for interpretable scoring |
| **Hybrid Ranking** | Fuses semantic and rule-based scores to produce a final, sorted lead list |
| **Real-Time UI** | A responsive Next.js dashboard that displays the pipeline's progress and final results in real-time |

---

## 2. System Requirements

### 2.1 Functional Requirements

| ID | Requirement |
|---|---|
| FR-01 | The system shall accept a free-text product description and a target geographic location from the user |
| FR-02 | The system shall produce a structured `ProductAnalysis` object from the product description using an LLM |
| FR-03 | The system shall derive an `ICP` object from the `ProductAnalysis` using an LLM |
| FR-04 | The system shall generate targeted search queries from the ICP |
| FR-05 | The system shall retrieve real companies from Google Places API using those queries |
| FR-06 | The system shall asynchronously scrape public website content for each discovered company |
| FR-07 | The system shall generate text embeddings for both the ICP and each company |
| FR-08 | The system shall compute a cosine similarity score between each company and the ICP |
| FR-09 | The system shall compute a deterministic rule-based score for each company |
| FR-10 | The system shall compute a final hybrid score and return companies in descending rank order |
| FR-11 | The frontend shall display progressive pipeline stages (Analyzing → ICP → Discovering → Scoring → Complete) |
| FR-12 | The system shall handle missing websites gracefully using available metadata |

### 2.2 Non-Functional Requirements

#### Scalability

- The backend must support horizontal scaling via stateless service design
- The embedding model must be loaded once at startup and reused across all requests
- Website scraping must be performed concurrently using async I/O to avoid blocking the event loop

#### Availability

- The system must degrade gracefully when external APIs (Gemini, Google Places) are unavailable
- All external API calls must implement exponential backoff with a maximum retry limit
- Web scraping failures must not halt the pipeline; the system must proceed with available metadata

#### Performance

- End-to-end pipeline latency target: **< 30 seconds** for up to 20 discovered companies
- ICP embedding must be generated once per request and reused for all company comparisons
- Website scraping per URL must have a hard timeout of **5 seconds**

#### Maintainability

- All services must be independently testable with clearly defined input/output contracts
- All prompt templates must be stored as external `.txt` files, not hard-coded in service logic
- All configuration (API keys, model identifiers) must be externalized to environment variables

#### Extensibility

- The connector architecture must support adding new data sources (LinkedIn, Crunchbase) without modifying the discovery pipeline
- The ranking engine must support swapping or weighting algorithms via configuration

---

## 3. System Architecture

The platform follows a **layered microservice-oriented architecture** within a monolithic deployment, designed with seams for future decomposition. The system is composed of seven distinct functional layers:

### 3.1 Presentation Layer (Frontend)

The **Next.js 14** application serves as the client-facing interface. It implements a single-page React application rendered on the server for initial load performance, then hydrated on the client for interactivity. The frontend communicates exclusively with the FastAPI backend via REST.

**Key characteristics:**
- Uses **React Query (`@tanstack/react-query`)** for server state management, mutation tracking, and automatic error handling
- Pipeline state is managed locally via React `useState` hooks, progressing through defined stages: `idle → analyzing → icp → discovering → scoring → complete`
- All API calls are centralised in a single `api.ts` service module using `axios`

### 3.2 API Gateway Layer (FastAPI)

The **FastAPI** application exposes four primary REST endpoints and acts as the orchestration entry point. It is responsible for:

- Request validation via **Pydantic v2** schemas
- Routing requests to the appropriate domain service
- Serializing and deserializing all data contracts
- CORS configuration to accept requests from the Next.js dev server

All route handlers are `async`, ensuring non-blocking I/O throughout.

### 3.3 LLM Integration Layer (Gemini)

**Google Gemini 2.0 Flash** is used exclusively for the two LLM-dependent pipeline stages:

- **Product Analysis:** Parses an unstructured product description into a typed `ProductAnalysis` schema
- **ICP Generation:** Derives an actionable `ICP` schema from the structured product analysis

The Gemini API is called with `response_mime_type: "application/json"` to enforce structured output, eliminating the need for post-processing text extraction. The `google-genai` SDK is used with `aio` (async) methods to maintain non-blocking execution.

### 3.4 Data Acquisition Layer (Google Places API)

The **Google Places API (New)** `places:searchText` endpoint discovers real businesses. A `QueryGenerator` service derives targeted keyword searches from the ICP (e.g., *"industrial automation companies in Chennai"*) which are used as queries. The response yields structured company metadata: name, address, website URI, primary type, and all associated `types` (mapped to `google_categories`).

### 3.5 Enrichment Layer (Website Scraper)

The `CompanyEnrichmentService` performs asynchronous, concurrent web scraping using **`aiohttp`** for non-blocking HTTP requests and **`BeautifulSoup4`** for HTML parsing. It targets the highest-signal pages (`/`, `/about`, `/about-us`, `/services`, `/products`) and strips navigational, cookie, and footer boilerplate to extract clean, relevant text. This enriched text forms the semantic corpus of the company representation.

### 3.6 Intelligence Layer (Embedding Engine)

The `EmbeddingService` is a **singleton** that loads the `sentence-transformers/all-MiniLM-L6-v2` model once at application startup. It exposes methods to:

- Convert an `ICP` object into a natural language paragraph and embed it
- Convert a `Company` object into a natural language paragraph (incorporating scraped text) and embed it

All embeddings are 384-dimensional float32 vectors.

### 3.7 Ranking Layer (Hybrid Ranker)

The `CompanyRanker` orchestrates two complementary scoring mechanisms:

- **`RuleScorer`:** Deterministic heuristic matching against the ICP (industry alignment, Google category overlap, keyword presence in scraped text, website/address legitimacy)
- **Cosine Similarity:** Geometric distance in the shared embedding vector space between the ICP embedding and the company embedding

Both signals are fused via a weighted formula to produce `final_score`, which determines the sort order of the returned lead list.

---

## 4. High-Level Architecture Diagram

```mermaid
graph TB
    subgraph Client["🖥️ Client Layer"]
        A[Next.js Frontend<br/>React + TypeScript + React Query]
    end

    subgraph Gateway["🔀 API Gateway"]
        B[FastAPI<br/>Python + Pydantic v2]
    end

    subgraph LLM["🧠 LLM Layer"]
        C[Gemini 2.0 Flash<br/>Product Analysis]
        D[Gemini 2.0 Flash<br/>ICP Generation]
    end

    subgraph Discovery["🔍 Discovery Layer"]
        E[Query Generator]
        F[Google Places API<br/>Company Discovery]
    end

    subgraph Enrichment["🌐 Enrichment Layer"]
        G[Website Scraper<br/>aiohttp + BeautifulSoup4]
    end

    subgraph Intelligence["📐 Intelligence Layer"]
        H[ICP Text Generator]
        I[Company Text Generator]
        J[Embedding Service<br/>all-MiniLM-L6-v2]
    end

    subgraph Ranking["🏆 Ranking Layer"]
        K[Rule Scorer]
        L[Cosine Similarity]
        M[Hybrid Ranker]
    end

    A -->|"POST /analyze-product"| B
    A -->|"POST /generate-icp"| B
    A -->|"POST /discover-companies"| B
    A -->|"POST /score-companies"| B

    B --> C
    B --> D
    B --> E
    E --> F
    F -->|"Company List"| G
    G -->|"Enriched Companies"| H
    G -->|"Enriched Companies"| I
    H --> J
    I --> J
    J -->|"ICP Vector"| L
    J -->|"Company Vectors"| L
    F -->|"Company List"| K
    K -->|"rule_score"| M
    L -->|"embedding_score"| M
    M -->|"Ranked Companies"| B
    B -->|"JSON Response"| A
```

---

## 5. Detailed Execution Workflow

The pipeline executes as a sequential, multi-stage orchestration. Each stage is a discrete API call from the frontend, allowing the UI to reflect progressive state.

### Stage 1: Product Analysis

**Trigger:** User submits a product description and target location.

**Frontend Action:** Calls `POST /analyze-product` with `{ product_description: string }`.

**Backend Processing:**
1. `ProductDescriptionRequest` is validated by Pydantic — rejects empty strings, enforces type safety
2. `ProductAnalyzer.analyze()` is invoked
3. A prompt template is loaded from `app/prompts/product_analysis_prompt.txt`
4. The user's description is interpolated into the `{{PRODUCT_DESCRIPTION}}` placeholder
5. A structured content generation request is sent to `gemini-2.0-flash` with `response_mime_type: "application/json"` enforcing schema compliance
6. The raw JSON string is parsed and validated against the `ProductAnalysis` Pydantic schema
7. On validation failure, a `422 Unprocessable Entity` is returned. On Gemini API failure, a `502 Bad Gateway` is returned.

**Output:** A `ProductAnalysis` object containing `product_name`, `product_category`, `value_propositions`, `target_use_cases`, `competitive_advantages`, and `deployment_model`.

### Stage 2: ICP Generation

**Trigger:** Successful Product Analysis response.

**Frontend Action:** Calls `POST /generate-icp` with the full `ProductAnalysis` object as the request body.

**Backend Processing:**
1. `ProductAnalysis` is received and validated by Pydantic
2. `ICPGenerator.generate()` serializes the `ProductAnalysis` to JSON and interpolates into the ICP prompt template
3. Gemini is called and the response is validated against the `ICP` Pydantic schema
4. The ICP encapsulates: `industries`, `sub_industries`, `company_size`, `buyer_personas`, `decision_makers`, `pain_points`, `buying_triggers`, `keywords`, and `negative_icp`

**Output:** A structured `ICP` object representing the ideal customer archetype.

### Stage 3: Company Discovery

**Trigger:** Successful ICP generation.

**Frontend Action:** Calls `POST /discover-companies` with `{ location: string, icp: ICP }`.

**Backend Processing:**
1. `CompanySearchRequest` is validated
2. `QueryGenerator.generate()` produces a set of natural language search queries by combining ICP industries, keywords, and sub-industries with the target location (e.g., `"predictive maintenance software companies in Chennai"`)
3. `CompanyDiscoveryService.discover()` fans out these queries to all registered connectors concurrently via `asyncio.gather()`
4. The `GoogleConnector` calls `POST https://places.googleapis.com/v1/places:searchText` with the search query, requesting field mask: `places.id, places.displayName, places.formattedAddress, places.websiteUri, places.primaryType, places.types`
5. Each Place result is mapped to a `Company` schema object, with `types` stored as `google_categories`
6. `Deduplicator.deduplicate()` merges duplicates by company name similarity

**Output:** A deduplicated `List[Company]` with metadata sourced from Google Places.

### Stage 4: Hybrid Scoring & Ranking

**Trigger:** Successful company discovery.

**Frontend Action:** Calls `POST /score-companies` with `{ icp: ICP, companies: List[Company] }`.

**Backend Processing:**

#### 4a. Website Enrichment (Concurrent)
1. `HybridPipelineService.score_batch()` fans out enrichment tasks concurrently
2. For each company with a non-null `website`, `CompanyEnrichmentService.enrich()` issues async HTTP GET requests to 5 URL paths: `/`, `/about`, `/about-us`, `/services`, `/products`
3. Each request has a 5-second timeout. Non-200 responses and network errors are silently swallowed
4. `BeautifulSoup4` parses each HTML response; `<nav>`, `<footer>`, `<header>`, `<script>`, `<style>` elements are decomposed
5. Visible text is extracted and combined across all pages, truncated to 5,000 characters, stored in `company.website_text`

#### 4b. Embedding Generation
1. `ICPEmbeddingService.icp_to_text()` converts the `ICP` object into a single paragraph describing target industries, buyer personas, pain points, and triggers
2. `CompanyEmbeddingService.company_to_text()` constructs a company description from name, industry, `google_categories`, and `website_text`
3. `EmbeddingService.generate_embedding()` invokes `SentenceTransformer.encode()` for both the ICP text and each company text, returning 384-dimensional float32 vectors

#### 4c. Scoring
1. `RuleScorer.score()` evaluates each company against the ICP across four dimensions: industry match (25 pts), Google category match (25 pts), keyword presence in website text (30 pts), and website/address legitimacy (20 pts). Returns `rule_score` in [0, 100].
2. `cosine_similarity([icp_embedding], [company_embedding])` returns a scalar in [-1, 1]. This is multiplied by 100 to produce `embedding_score` in [0, 100], floored at 0.
3. `final_score = 0.5 × rule_score + 0.5 × embedding_score` is computed and rounded

#### 4d. Sorting
1. Companies are sorted in descending order by `final_score`
2. The enriched, scored, sorted `List[Company]` is returned as the API response

---

## 6. Request Flow Sequence Diagram

```mermaid
sequenceDiagram
    actor User
    participant Browser as Browser (Next.js)
    participant FastAPI as FastAPI Backend
    participant Gemini as Gemini 2.0 Flash
    participant GPlaces as Google Places API
    participant Scraper as Website Scraper
    participant Embedding as Embedding Engine
    participant Ranker as Hybrid Ranker

    User->>Browser: Enter product description + location
    Browser->>FastAPI: POST /analyze-product
    FastAPI->>Gemini: Generate structured ProductAnalysis JSON
    Gemini-->>FastAPI: ProductAnalysis JSON
    FastAPI-->>Browser: ProductAnalysis object
    Browser-->>User: Display Product Analysis card

    Browser->>FastAPI: POST /generate-icp (with ProductAnalysis)
    FastAPI->>Gemini: Generate structured ICP JSON
    Gemini-->>FastAPI: ICP JSON
    FastAPI-->>Browser: ICP object
    Browser-->>User: Display ICP card

    Browser->>FastAPI: POST /discover-companies (location + ICP)
    FastAPI->>GPlaces: searchText (Query 1)
    FastAPI->>GPlaces: searchText (Query 2)
    FastAPI->>GPlaces: searchText (Query N)
    GPlaces-->>FastAPI: Company metadata (name, address, website, types)
    FastAPI-->>Browser: List of Company objects

    Browser->>FastAPI: POST /score-companies (ICP + Companies)
    FastAPI->>Scraper: Enrich company websites (concurrent)
    Scraper-->>FastAPI: Companies with website_text

    FastAPI->>Embedding: Generate ICP embedding
    FastAPI->>Embedding: Generate Company embeddings (all companies)
    Embedding-->>FastAPI: ICP vector + Company vectors

    FastAPI->>Ranker: Compute rule scores (RuleScorer)
    FastAPI->>Ranker: Compute cosine similarities
    FastAPI->>Ranker: Compute final hybrid scores
    Ranker-->>FastAPI: Sorted List[Company] by final_score

    FastAPI-->>Browser: Ranked company list
    Browser-->>User: Display ranked leads
```

---

## 7. Module Breakdown

### 7.1 Product Analysis Service (`services/product_analyzer.py`)

**Responsibility:** Transforms an unstructured, free-text product description into a validated, typed `ProductAnalysis` object using an LLM.

**Key Operations:**
- Load prompt template from `prompts/product_analysis_prompt.txt` at initialization
- Interpolate user input into the prompt via string replacement
- Call Gemini API with `response_mime_type: "application/json"` to guarantee JSON output
- Parse and validate the response against the `ProductAnalysis` Pydantic model
- Raise `RuntimeError` on API failure, `ValueError` on schema validation failure

**Design Decision:** By loading the prompt template at `__init__` time, the file I/O cost is paid once per service instantiation, not per request. For production, the service would be instantiated once at startup using FastAPI's dependency injection with `lifespan` events.

---

### 7.2 ICP Generator (`services/icp_generator.py`)

**Responsibility:** Derives an `ICP` object from a structured `ProductAnalysis` using an LLM.

**Key Operations:**
- Serializes `ProductAnalysis` to JSON and injects into the ICP prompt template
- Calls Gemini with structured output enforcement
- Validates response against the `ICP` Pydantic model including nested `CompanySize`

**Design Decision:** Separating Product Analysis from ICP Generation into two discrete LLM calls, rather than one, improves reliability and debuggability. Each LLM call has a narrower scope, a smaller prompt, and a more predictable schema, reducing hallucination risk.

---

### 7.3 Query Generator (`services/query_generator.py`)

**Responsibility:** Generates a set of natural language search queries from an `ICP` and location, suitable for the Google Places API.

**Key Operations:**
- Combines ICP `industries`, `sub_industries`, and `keywords` with the target location
- Produces multiple distinct query strings to maximize discovery surface area

**Design Decision:** Generating multiple targeted queries rather than a single broad query dramatically increases the number and diversity of discovered companies, reducing dependency on any single search term.

---

### 7.4 Company Discovery Service (`services/company_discovery.py`)

**Responsibility:** Orchestrates all registered data source connectors to discover companies, then deduplicates results.

**Key Operations:**
- Iterates over all registered connectors and all generated queries
- Fans out all `connector.search()` calls concurrently via `asyncio.gather(return_exceptions=True)`
- Aggregates results, handles per-task exceptions without failing the entire batch
- Invokes `Deduplicator` to remove near-duplicate company entries

---

### 7.5 Google Connector (`services/connectors/google_connector.py`)

**Responsibility:** Implements the `BaseConnector` interface for the Google Places API (New).

**Key Operations:**
- Calls `POST https://places.googleapis.com/v1/places:searchText` with a `FieldMask` header specifying required fields
- Maps `places.types` to `google_categories` on the resulting `Company` object
- Invokes `Normalizer.normalize_industry()` to map raw Google place types to standardized industry strings

---

### 7.6 Company Enrichment Service (`services/company_enrichment.py`)

**Responsibility:** Asynchronously scrapes multiple pages of a company's website to extract visible, business-relevant text.

**Key Operations:**
- Constructs URL variants for 5 high-signal paths
- Issues concurrent `aiohttp.ClientSession.get()` requests with a per-URL timeout of 5 seconds
- Parses HTML with `BeautifulSoup4`; removes `<nav>`, `<footer>`, `<script>`, `<style>`, and CSS class-matched boilerplate elements
- Combines and truncates extracted text to 5,000 characters

---

### 7.7 ICP Embedding Service (`services/icp_embedding_service.py`)

**Responsibility:** Converts a structured `ICP` object into a rich natural language representation suitable for embedding.

**Key Operations:**
- Generates sentences covering target industries, buyer personas, pain points, buying triggers, and keywords
- Returns a single paragraph string

---

### 7.8 Company Embedding Service (`services/company_embedding_service.py`)

**Responsibility:** Converts a structured, enriched `Company` object into a natural language representation suitable for embedding.

**Key Operations:**
- Generates a description using the company name, industry, location, and `google_categories`
- Appends the full scraped `website_text` for semantic richness

---

### 7.9 Embedding Service (`services/embedding_service.py`)

**Responsibility:** Singleton service managing the `all-MiniLM-L6-v2` sentence transformer model.

**Key Operations:**
- Implements Python's `__new__` pattern to enforce singleton instantiation
- Loads the model on first instantiation (at application startup)
- Exposes `generate_embedding(text)`, `generate_icp_embedding(icp)`, and `generate_company_embedding(company)`

---

### 7.10 Rule Scorer (`services/rule_scorer.py`)

**Responsibility:** Applies deterministic, interpretable heuristic rules to score a company's fit against an ICP.

**Scoring Breakdown:**
- Industry match: up to **25 points** (full or partial match)
- Google category match: up to **25 points** (proportional to matching categories)
- Keyword presence in website text: up to **30 points** (5 points per hit across keywords + pain points + triggers)
- Website and address legitimacy: up to **20 points**

---

### 7.11 Company Ranker (`services/company_ranker.py`)

**Responsibility:** Orchestrates the full scoring pipeline for a batch of companies and returns them sorted by `final_score`.

**Key Operations:**
- Calls `EmbeddingService` to generate ICP embedding once
- For each company, generates company embedding, computes cosine similarity, computes rule score
- Calculates `final_score` and mutates the Company object in place
- Sorts companies in descending order by `final_score`

---

### 7.12 Hybrid Pipeline Service (`services/hybrid_pipeline.py`)

**Responsibility:** Top-level orchestrator that sequences enrichment, then ranking, for a batch of companies.

**Key Operations:**
- Fans out `CompanyEnrichmentService.enrich()` calls concurrently
- Delegates to `CompanyRanker.rank_companies()` for scoring and sorting

---

### 7.13 Deduplicator (`services/deduplication.py`)

**Responsibility:** Removes near-duplicate company entries that may arise from multiple query results.

**Key Operations:**
- Normalizes company names (lowercase, strip punctuation)
- Removes exact duplicates; in production, would implement fuzzy matching (Levenshtein distance)

---

## 8. API Design

### 8.1 `POST /analyze-product`

**Purpose:** Convert a free-text product description into a structured analysis.

**Request Body:**
```json
{
  "product_description": "string (required, min_length: 10)"
}
```

**Response (200 OK):** `ProductAnalysis` object

**Errors:**
| Code | Condition |
|---|---|
| 422 | Request body fails Pydantic validation |
| 422 | Gemini response fails schema validation |
| 502 | Gemini API call fails (network, auth, quota) |
| 500 | Unexpected internal error |

---

### 8.2 `POST /generate-icp`

**Purpose:** Derive an Ideal Customer Profile from a structured product analysis.

**Request Body:** Full `ProductAnalysis` object

**Response (200 OK):** `ICP` object

**Errors:** Same pattern as `/analyze-product`

---

### 8.3 `POST /discover-companies`

**Purpose:** Discover real companies from Google Places that match the ICP.

**Request Body:**
```json
{
  "location": "string (required)",
  "icp": "ICP object (required)"
}
```

**Response (200 OK):** `List[Company]`

**Errors:**
| Code | Condition |
|---|---|
| 422 | Invalid request schema |
| 200 | Empty list if Google Places API is unavailable or returns no results |
| 500 | Unexpected internal error |

**Note:** By design, company discovery failures at the connector level are logged and swallowed rather than surfaced as HTTP errors. This prevents a single failing connector from blocking the pipeline.

---

### 8.4 `POST /score-companies`

**Purpose:** Enrich, embed, score, and rank a list of companies against an ICP.

**Request Body:**
```json
{
  "icp": "ICP object (required)",
  "companies": "List[Company] (required)"
}
```

**Response (200 OK):** `List[Company]` — same schema as discovery, enriched with `website_text`, `rule_score`, `embedding_score`, and `final_score`, sorted descending by `final_score`.

**Errors:**
| Code | Condition |
|---|---|
| 422 | Invalid request schema |
| 502 | Embedding model initialization failure |
| 500 | Unexpected internal error (with traceback in response detail) |

---

## 9. Data Schema

### 9.1 ProductAnalysis

| Field | Type | Required | Description |
|---|---|---|---|
| `product_name` | `string` | Yes | Extracted name of the product |
| `product_category` | `string` | Yes | High-level category (e.g., "SaaS", "IoT Hardware") |
| `value_propositions` | `List[string]` | Yes | Key differentiating benefits |
| `target_use_cases` | `List[string]` | Yes | Primary scenarios where the product is used |
| `competitive_advantages` | `List[string]` | Yes | What makes this product unique vs alternatives |
| `deployment_model` | `string` | Yes | How the product is delivered (Cloud, On-Prem, Hybrid) |

---

### 9.2 ICP (Ideal Customer Profile)

| Field | Type | Required | Description |
|---|---|---|---|
| `industries` | `List[string]` | Yes | Primary target industries (e.g., "Manufacturing") |
| `sub_industries` | `List[string]` | Yes | Niche sub-categories (e.g., "Industrial Automation") |
| `company_size` | `CompanySize` | Yes | Employee count range object |
| `company_size.min_employees` | `int` | Yes | Minimum employee count |
| `company_size.max_employees` | `int` | Yes | Maximum employee count |
| `buyer_personas` | `List[string]` | Yes | Job titles of product users (e.g., "Plant Manager") |
| `decision_makers` | `List[string]` | Yes | Job titles with purchasing authority |
| `pain_points` | `List[string]` | Yes | Business problems the product solves |
| `buying_triggers` | `List[string]` | Yes | Events that precipitate a purchase (e.g., "Expansion") |
| `keywords` | `List[string]` | Yes | Domain-specific terms for discovery and scoring |
| `negative_icp` | `List[string]` | Yes | Characteristics of companies to exclude |

---

### 9.3 Company

| Field | Type | Required | Description |
|---|---|---|---|
| `company_name` | `string` | Yes | Official business name |
| `industry` | `string` | Yes | Normalized industry classification |
| `location` | `string` | Yes | Target geographic location |
| `website` | `string \| null` | No | Company website URL from Google Places |
| `address` | `string \| null` | No | Formatted physical address |
| `google_place_id` | `string \| null` | No | Unique Google Places identifier |
| `source` | `string` | Yes | Data source identifier (e.g., `"google"`) |
| `google_categories` | `List[string]` | No | Raw Google place types (e.g., `["manufacturer"]`) |
| `website_text` | `string` | No | Scraped and cleaned website content (max 5,000 chars) |
| `embedding_score` | `float` | No | Cosine similarity × 100 in [0, 100] |
| `rule_score` | `float` | No | Deterministic heuristic score in [0, 100] |
| `final_score` | `float` | No | Weighted hybrid score in [0, 100] |

---

### 9.4 Embedding (Internal)

| Field | Type | Description |
|---|---|---|
| `text` | `string` | The natural language input to the model |
| `vector` | `np.ndarray` (shape: [384]) | The float32 embedding vector |
| `model` | `string` | Model identifier (`all-MiniLM-L6-v2`) |

---

## 10. Database Design

The current MVP is stateless and does not persist data between requests. The following schema defines an **ideal PostgreSQL design** for a production system with user accounts, session history, and reusable lead intelligence.

### 10.1 Schema Design

#### `users`
| Column | Type | Constraints | Description |
|---|---|---|---|
| `id` | `UUID` | PK, default gen_random_uuid() | User identifier |
| `email` | `VARCHAR(255)` | UNIQUE, NOT NULL | User's email |
| `created_at` | `TIMESTAMPTZ` | DEFAULT NOW() | Account creation time |
| `api_key_hash` | `TEXT` | | Hashed API key for programmatic access |

#### `products`
| Column | Type | Constraints | Description |
|---|---|---|---|
| `id` | `UUID` | PK | Product identifier |
| `user_id` | `UUID` | FK → users.id, NOT NULL | Owner |
| `description` | `TEXT` | NOT NULL | Original product description |
| `created_at` | `TIMESTAMPTZ` | DEFAULT NOW() | |

#### `product_analyses`
| Column | Type | Constraints | Description |
|---|---|---|---|
| `id` | `UUID` | PK | |
| `product_id` | `UUID` | FK → products.id, NOT NULL | |
| `product_name` | `VARCHAR(255)` | | |
| `product_category` | `VARCHAR(255)` | | |
| `value_propositions` | `JSONB` | | Array of strings |
| `target_use_cases` | `JSONB` | | Array of strings |
| `competitive_advantages` | `JSONB` | | Array of strings |
| `deployment_model` | `VARCHAR(100)` | | |
| `created_at` | `TIMESTAMPTZ` | DEFAULT NOW() | |

#### `icps`
| Column | Type | Constraints | Description |
|---|---|---|---|
| `id` | `UUID` | PK | |
| `product_analysis_id` | `UUID` | FK → product_analyses.id | |
| `industries` | `JSONB` | | |
| `sub_industries` | `JSONB` | | |
| `min_employees` | `INT` | | |
| `max_employees` | `INT` | | |
| `buyer_personas` | `JSONB` | | |
| `decision_makers` | `JSONB` | | |
| `pain_points` | `JSONB` | | |
| `buying_triggers` | `JSONB` | | |
| `keywords` | `JSONB` | | |
| `negative_icp` | `JSONB` | | |
| `created_at` | `TIMESTAMPTZ` | DEFAULT NOW() | |

#### `companies`
| Column | Type | Constraints | Description |
|---|---|---|---|
| `id` | `UUID` | PK | |
| `google_place_id` | `VARCHAR(255)` | UNIQUE | Deduplication key |
| `company_name` | `VARCHAR(500)` | NOT NULL | |
| `industry` | `VARCHAR(255)` | | |
| `address` | `TEXT` | | |
| `website` | `TEXT` | | |
| `google_categories` | `JSONB` | | |
| `last_seen_at` | `TIMESTAMPTZ` | | |

#### `company_enrichments`
| Column | Type | Constraints | Description |
|---|---|---|---|
| `id` | `UUID` | PK | |
| `company_id` | `UUID` | FK → companies.id | |
| `website_text` | `TEXT` | | Scraped content |
| `embedding` | `VECTOR(384)` | | Requires `pgvector` extension |
| `scraped_at` | `TIMESTAMPTZ` | | |

#### `ranking_sessions`
| Column | Type | Constraints | Description |
|---|---|---|---|
| `id` | `UUID` | PK | |
| `icp_id` | `UUID` | FK → icps.id | |
| `location` | `VARCHAR(255)` | | |
| `created_at` | `TIMESTAMPTZ` | | |

#### `ranking_results`
| Column | Type | Constraints | Description |
|---|---|---|---|
| `id` | `UUID` | PK | |
| `session_id` | `UUID` | FK → ranking_sessions.id | |
| `company_id` | `UUID` | FK → companies.id | |
| `rule_score` | `NUMERIC(5,2)` | | |
| `embedding_score` | `NUMERIC(5,2)` | | |
| `final_score` | `NUMERIC(5,2)` | | |
| `rank` | `INT` | | Ordinal rank in session |

### 10.2 Entity Relationship Diagram

```mermaid
erDiagram
    users {
        UUID id PK
        VARCHAR email
        TIMESTAMPTZ created_at
        TEXT api_key_hash
    }
    products {
        UUID id PK
        UUID user_id FK
        TEXT description
        TIMESTAMPTZ created_at
    }
    product_analyses {
        UUID id PK
        UUID product_id FK
        VARCHAR product_name
        VARCHAR product_category
        JSONB value_propositions
        JSONB target_use_cases
        JSONB competitive_advantages
        VARCHAR deployment_model
        TIMESTAMPTZ created_at
    }
    icps {
        UUID id PK
        UUID product_analysis_id FK
        JSONB industries
        JSONB sub_industries
        INT min_employees
        INT max_employees
        JSONB keywords
        JSONB pain_points
        JSONB buying_triggers
        TIMESTAMPTZ created_at
    }
    companies {
        UUID id PK
        VARCHAR google_place_id
        VARCHAR company_name
        VARCHAR industry
        TEXT website
        JSONB google_categories
        TIMESTAMPTZ last_seen_at
    }
    company_enrichments {
        UUID id PK
        UUID company_id FK
        TEXT website_text
        VECTOR embedding
        TIMESTAMPTZ scraped_at
    }
    ranking_sessions {
        UUID id PK
        UUID icp_id FK
        VARCHAR location
        TIMESTAMPTZ created_at
    }
    ranking_results {
        UUID id PK
        UUID session_id FK
        UUID company_id FK
        NUMERIC rule_score
        NUMERIC embedding_score
        NUMERIC final_score
        INT rank
    }

    users ||--o{ products : "owns"
    products ||--o{ product_analyses : "has"
    product_analyses ||--o{ icps : "generates"
    icps ||--o{ ranking_sessions : "used in"
    companies ||--o{ company_enrichments : "has"
    companies ||--o{ ranking_results : "appears in"
    ranking_sessions ||--o{ ranking_results : "contains"
```

---

## 11. Service Directory

```
backend/
├── app/
│   ├── api/                         # Route handlers (API layer)
│   │   ├── __init__.py
│   │   ├── routes.py                # /analyze-product, /generate-icp endpoints
│   │   ├── company_routes.py        # /discover-companies endpoint
│   │   └── lead_scoring_routes.py   # /score-companies endpoint
│   │
│   ├── schemas/                     # Pydantic data models (contracts)
│   │   ├── __init__.py
│   │   ├── request.py               # ProductDescriptionRequest
│   │   ├── product_analysis.py      # ProductAnalysis schema
│   │   ├── icp.py                   # ICP, CompanySize schemas
│   │   ├── company.py               # Company schema (enriched)
│   │   ├── company_search_request.py
│   │   └── lead_score_request.py    # BatchLeadScoreRequest
│   │
│   ├── services/                    # Business logic layer
│   │   ├── product_analyzer.py      # LLM-based product analysis
│   │   ├── icp_generator.py         # LLM-based ICP generation
│   │   ├── query_generator.py       # Search query synthesis
│   │   ├── company_discovery.py     # Discovery orchestration
│   │   ├── deduplication.py         # Company deduplication
│   │   ├── normalization.py         # Industry name normalization
│   │   ├── company_enrichment.py    # Async website scraper
│   │   ├── icp_embedding_service.py # ICP → text
│   │   ├── company_embedding_service.py # Company → text
│   │   ├── embedding_service.py     # Singleton embedding model
│   │   ├── rule_scorer.py           # Heuristic scoring
│   │   ├── company_ranker.py        # Cosine sim + hybrid ranking
│   │   ├── hybrid_pipeline.py       # Top-level scoring orchestrator
│   │   └── connectors/
│   │       ├── base_connector.py    # Abstract connector interface
│   │       ├── google_connector.py  # Google Places API connector
│   │       ├── indiamart_connector.py
│   │       ├── justdial_connector.py
│   │       └── apollo_connector.py
│   │
│   ├── prompts/                     # LLM prompt templates
│   │   ├── product_analysis_prompt.txt
│   │   ├── icp_generation_prompt.txt
│   │   ├── lead_scoring_prompt.txt  # (Legacy, retained for reference)
│   │   └── batch_lead_scoring_prompt.txt  # (Legacy)
│   │
│   ├── config.py                    # Settings (Pydantic BaseSettings)
│   └── main.py                      # FastAPI app, CORS, router registration
│
├── .env                             # API keys (gitignored)
├── requirements.txt
└── README.md
```

**Responsibility Summary:**

| Directory | Responsibility |
|---|---|
| `api/` | HTTP request handling, routing, response serialization, HTTP error mapping |
| `schemas/` | Data contracts and validation rules for all inputs and outputs |
| `services/` | All business logic, external API integrations, and ML operations |
| `connectors/` | Isolated implementations of external data source integrations |
| `prompts/` | Externalized LLM prompt templates, decoupled from service code |

---

## 12. Embedding Pipeline

The embedding pipeline transforms both the `ICP` and each `Company` into vectors in a shared semantic space, enabling mathematical measurement of their conceptual similarity.

### 12.1 ICP Text Generation

The `ICPEmbeddingService.icp_to_text()` function converts an `ICP` object into a structured natural language paragraph:

```
Target companies operate in {industries + sub_industries}.
Target buyers include {buyer_personas + decision_makers}.
Pain points include {pain_points}.
Relevant business areas and triggers include {keywords + buying_triggers}.
```

**Rationale:** Sentence transformers are trained on natural language; structured JSON fields alone would yield poor embeddings. The prose-to-embedding approach exploits the model's pre-trained language understanding to capture semantic relationships (e.g., "predictive maintenance" is semantically close to "equipment downtime").

### 12.2 Company Text Generation

The `CompanyEmbeddingService.company_to_text()` function generates a company description:

```
{company_name} is a {industry} company located in {location}.
Business categories include {google_categories}.
Company description: {website_text}
```

The `website_text` is the dominant signal here, providing deep semantic context about what the company actually does, beyond its industry classification label.

### 12.3 Embedding Generation

The `EmbeddingService` wraps `sentence_transformers.SentenceTransformer("all-MiniLM-L6-v2")`:

```
vector = model.encode([text])[0]
```

- **Output dimensionality:** 384 float32 values
- **Model size:** ~22M parameters
- **Latency:** < 10ms per encoding on CPU for texts under 512 tokens

The model is loaded **once** at startup (singleton pattern) and reused across all requests.

### 12.4 Cosine Similarity

Given the ICP embedding vector **I** ∈ ℝ³⁸⁴ and a company embedding vector **C** ∈ ℝ³⁸⁴:

```
similarity = cos(I, C) = (I · C) / (||I|| × ||C||)
```

Since `all-MiniLM-L6-v2` produces L2-normalized embeddings, the dot product equals the cosine similarity:

```
similarity = I · C    (because ||I|| = ||C|| = 1)
```

The similarity is in [-1, 1] (in practice [0, 1] for semantically related texts).

**Conversion to score:**

```
embedding_score = max(0.0, similarity × 100)
```

**Implementation:**
```python
from sklearn.metrics.pairwise import cosine_similarity
similarity = cosine_similarity([icp_vector], [company_vector])[0][0]
```

### 12.5 Hybrid Score Formula

```
final_score = 0.5 × rule_score + 0.5 × embedding_score
```

Where all scores are in [0, 100].

---

## 13. Hybrid Ranking

### 13.1 Rule Score Components

| Component | Max Points | Mechanism |
|---|---|---|
| Industry Match | 25 | Full match: 25 pts. Partial (substring) match: 15 pts |
| Google Category Match | 25 | 10 pts per matching category, capped at 25 |
| Keyword Match in Website Text | 30 | 5 pts per keyword/pain point/trigger found in scraped text, capped at 30 |
| Legitimacy (Website + Address) | 20 | 10 pts for having a valid website, 10 pts for having a physical address |
| **Total** | **100** | |

### 13.2 Mathematical Formulation

```
rule_score = min(100,
    industry_score(icp, company) +
    category_score(icp, company) +
    keyword_score(icp, company) +
    legitimacy_score(company)
)

embedding_score = max(0, cosine_similarity(embed(icp_text), embed(company_text)) × 100)

final_score = round(0.5 × rule_score + 0.5 × embedding_score, 1)
```

### 13.3 Weighting Rationale (50/50 Split)

The equal 50/50 weighting reflects a deliberate balance between two complementary but imperfect signals:

**Why Rule Score alone is insufficient:**
- Rule scoring is brittle — it can only match what it explicitly tests for
- A company might be a perfect buyer but use different vocabulary in their website
- It rewards companies with extensive websites, penalising newer businesses

**Why Embedding Score alone is insufficient:**
- Semantic similarity is directionally correct but coarse at this model scale
- The `all-MiniLM-L6-v2` model was not fine-tuned on B2B sales matching; it may conflate related-but-not-ideal companies
- Embedding scores are opaque to the user — there is no interpretable explanation for *why* a score is high

**Why the combination is powerful:**
- Rule scoring provides a hard, interpretable floor: companies that are plainly in the wrong industry receive low scores regardless of vague semantic overlap
- Embedding scoring promotes companies that *talk the same language* as the ICP even if they don't perfectly match predefined categories
- The combined score is more robust to noise from either signal individually

**Note:** The initial specification included a 70/30 rule-to-embedding weighting. The current implementation uses 50/50 to give equal weight to the semantic signal from website content. The weight can be tuned based on empirical A/B testing against known ground truth lead data.

### 13.4 Sorting

Companies are sorted in descending order by `final_score`. Ties are left in their discovery order (stable sort). The result is a ranked list where `results[0]` represents the company most likely to be a buyer for the described product.

---

## 14. Error Handling

### 14.1 LLM Failures (Gemini)

| Failure Mode | Detection | Handling |
|---|---|---|
| API auth failure (401/403) | Exception on `.generate_content()` | Raise `RuntimeError` → HTTP 502 |
| Rate limit exceeded (429) | Exception string contains "429" or "quota" | Exponential backoff: sleep(2^attempt), max 5 retries |
| Malformed JSON response | `json.JSONDecodeError` | Raise `ValueError` → HTTP 422 |
| Schema validation failure | Pydantic `ValidationError` | Raise `ValueError` → HTTP 422 |
| Timeout | `asyncio.TimeoutError` | Raise `RuntimeError` → HTTP 502 |

### 14.2 Google Places API Failures

| Failure Mode | Detection | Handling |
|---|---|---|
| Invalid API key | `HTTPStatusError` with 400/403 | Log error, return empty list |
| API quota exceeded | `HTTPStatusError` with 429 | Log error, return empty list |
| Network error | `httpx.RequestError` | Log error, return empty list |
| No results found | Empty `places` array | Return empty list (valid state) |

**Design Decision:** Google Places failures return an empty list rather than an error. This is because the discovery step is not an atomic requirement — the pipeline can return zero companies without being in an error state. The frontend handles empty results gracefully.

### 14.3 Website Scraping Failures

| Failure Mode | Detection | Handling |
|---|---|---|
| Connection refused | `aiohttp.ClientConnectionError` | Silently swallow, proceed with empty text |
| Timeout (>5s) | `asyncio.TimeoutError` | Silently swallow |
| Non-200 response | Response status check | Silently swallow |
| No website URL | `company.website is None` | Skip scraping entirely |

**Fallback Behaviour:** If `website_text` remains empty, the company text is generated from name, industry, location, and `google_categories` only. The embedding and rule scores will be lower but the company is not excluded.

### 14.4 Embedding Failures

| Failure Mode | Detection | Handling |
|---|---|---|
| Model load failure at startup | Exception in `__new__` | FastAPI startup fails — operator is alerted |
| Encoding error for unusual text | Exception in `model.encode()` | Log and assign `embedding_score = 0` |

### 14.5 Validation Failures

All request bodies are validated by **Pydantic v2**. Invalid requests are rejected with HTTP 422 before any service code executes, with a detailed error response body describing the specific field violation.

---

## 15. Security

### 15.1 API Key Management

All API keys (`GEMINI_API_KEY`, `GOOGLE_PLACES_API_KEY`) are managed via environment variables, loaded at startup by **Pydantic `BaseSettings`** from a `.env` file. The `.env` file is explicitly excluded from version control via `.gitignore`.

```python
class Settings(BaseSettings):
    gemini_api_key: str
    google_places_api_key: str | None = None
    model_config = SettingsConfigDict(env_file=".env")
```

**Production guidance:** API keys should be stored in a secrets management service (Google Secret Manager, AWS Secrets Manager, Azure Key Vault) and injected as environment variables at runtime — never bundled into container images.

### 15.2 CORS Configuration

The FastAPI backend is configured with `CORSMiddleware` to allow requests from the Next.js frontend origin. In production, `allow_origins` must be restricted to the specific frontend domain rather than the development wildcard `"*"`.

### 15.3 Rate Limiting

The current MVP does not implement rate limiting at the API gateway level. In production, this must be added via:
- **API-level:** A middleware like `slowapi` (FastAPI-compatible) implementing per-IP or per-user token bucket rate limiting
- **Infrastructure-level:** An API gateway (AWS API Gateway, Kong, Nginx) with rate limiting policies

### 15.4 Input Validation

All inputs are validated by Pydantic v2 before reaching service code. This prevents:
- Empty string injections
- Oversized payloads causing memory exhaustion
- Type coercion attacks

**Recommended additions for production:**
- Maximum length constraints on `product_description` (e.g., 2,000 characters)
- Sanitization of URL inputs to the scraper (validate against `http://` or `https://` protocol, reject `file://`, `javascript://`)

### 15.5 Prompt Injection Prevention

User-provided text (the product description) is interpolated into prompt templates via `str.replace("{{PRODUCT_DESCRIPTION}}", user_input)`. Gemini is instructed to return only valid JSON. However, malicious users could attempt to inject instructions into the product description.

**Mitigations:**
- Use `response_mime_type: "application/json"` — Gemini's structured output mode constrains the response format, limiting the impact of prompt injection
- Wrap user input in a clearly delimited block in the prompt (e.g., triple-backtick fencing)
- Validate that the Gemini response strictly conforms to the expected Pydantic schema — any injected exfiltration attempts that break the schema will be rejected

### 15.6 Website Scraping Safety

- All scraped URLs must originate from Google Places API responses, not from user-provided input — limiting the scraping attack surface
- `aiohttp` is configured with a 5-second timeout, preventing server-side request forgery (SSRF) against slow internal hosts
- For production, all outbound HTTP requests from the scraper should be routed through an allow-listed egress proxy

---

## 16. Performance Optimization

### 16.1 Connection Pooling

- The `aiohttp.ClientSession` is created per-`enrich()` call in the current MVP. In production, a shared session should be created at startup and reused across requests, enabling HTTP connection pooling and reducing TLS handshake overhead.
- The `httpx.AsyncClient` used in the Google Connector should similarly be a shared, long-lived client.

### 16.2 Async Requests

The entire pipeline is built on Python's `asyncio` event loop. All I/O-bound operations — Gemini API calls, Google Places API calls, and website scraping — are non-blocking. `asyncio.gather()` is used to fan out concurrent tasks (multiple connectors, multiple queries, multiple web pages) without spawning threads, enabling high concurrency with minimal memory overhead.

### 16.3 Embedding Reuse

The ICP embedding is computed **once per request** at the beginning of `CompanyRanker.rank_companies()` and reused for all cosine similarity computations. This avoids O(N) redundant embedding computations for the same ICP.

The singleton `EmbeddingService` ensures the model is loaded into memory exactly once, amortizing the ~500ms model initialization cost across the application lifetime.

### 16.4 Batch Processing

Website scraping is performed concurrently for all companies simultaneously. The `asyncio.gather()` call means that with 20 companies × 5 URLs each = 100 HTTP requests, the wall time is bounded by the slowest single page load (5 seconds), not the sum of all requests.

### 16.5 Text Truncation

Website text is truncated to 5,000 characters before embedding. `all-MiniLM-L6-v2` has a 512-token context limit; inputs exceeding this are silently truncated by the tokenizer. Explicit truncation in the scraper prevents unnecessary data transfer and memory allocation.

### 16.6 Future Optimizations

| Optimization | Mechanism |
|---|---|
| **ICP Embedding Cache** | Cache `icp_embedding` by a hash of the ICP JSON. Repeated searches with the same ICP skip re-embedding. |
| **Company Enrichment Cache** | Cache `website_text` by domain or `google_place_id` with a TTL of 24 hours. Avoid re-scraping companies seen in prior sessions. |
| **Batch Encoding** | `model.encode(texts_list)` accepts a list of texts and is significantly faster than N sequential `encode(text)` calls due to batched GPU/CPU matrix operations. |
| **Redis Cache** | Store `CompanyEnrichment` objects in Redis with TTL to eliminate repeated scraping. |

---

## 17. Scalability

### 17.1 100 Concurrent Users

**Behaviour:** At this load, a single FastAPI instance on a standard 4-core, 8GB VM handles requests comfortably. The async architecture ensures I/O-bound waits (API calls, scraping) don't block the event loop.

**Bottleneck:** Gemini API rate limits (RPM/TPM quota). Multiple concurrent users each triggering two Gemini calls could exhaust the free tier quota quickly.

**Mitigation:** Implement per-user or global request queuing with a semaphore limiting concurrent Gemini calls.

---

### 17.2 1,000 Concurrent Users

**Behaviour:** Single-instance limits become apparent. The embedding model, being CPU-bound, will become a throughput bottleneck as concurrent scoring requests compete for the same CPU.

**Bottlenecks:**
- CPU saturation from concurrent `model.encode()` calls (synchronous, despite async wrapper)
- Memory pressure from concurrent `aiohttp` connection pools

**Architecture Changes Required:**
- **Horizontal scaling:** Deploy 3–5 FastAPI instances behind a load balancer (Nginx, AWS ALB)
- **Worker processes:** Use `uvicorn` with `--workers 4` (multi-process, each with its own model in memory)
- **Request queuing:** Introduce a task queue (Celery + Redis) for the scoring pipeline, returning a `session_id` immediately and polling for results
- **Caching layer:** Redis for company enrichment caching to reduce scraping load

---

### 17.3 10,000 Concurrent Users

**Behaviour:** This scale requires full decomposition into independently scalable microservices.

**Target Architecture:**
- **API Gateway:** Routes requests, handles auth, rate limiting, and throttling
- **Analysis Service:** Dedicated service for Gemini calls (2 endpoints), auto-scaled to handle LLM throughput
- **Discovery Service:** Dedicated Google Places connector service
- **Enrichment Service:** Pool of async scraper workers, potentially containerized and scaled independently
- **Embedding Service:** GPU-accelerated inference server (e.g., **TorchServe** or **NVIDIA Triton**) serving embedding requests over gRPC
- **Ranking Service:** Stateless ranking computation, horizontally scalable
- **Message Broker:** Kafka or RabbitMQ for async inter-service communication
- **Vector Database:** Qdrant or Pinecone for persistent embedding storage and fast ANN (Approximate Nearest Neighbor) search
- **PostgreSQL:** Full persistence layer with read replicas for query throughput

---

## 18. System Architecture Diagram

```mermaid
graph TB
    subgraph Internet["🌐 Internet"]
        U[👤 End User]
    end

    subgraph Frontend["🖥️ Frontend — Vercel / Static CDN"]
        NX["Next.js 14\nReact + TypeScript\nReact Query + Tailwind"]
    end

    subgraph Backend["⚙️ Backend — FastAPI (Python 3.12)"]
        GW["API Gateway\nCORS · Routing · Pydantic Validation"]
        PA["ProductAnalyzer\nservice"]
        ICPG["ICPGenerator\nservice"]
        QG["QueryGenerator\nservice"]
        CD["CompanyDiscoveryService\norchestrator"]
        DED["Deduplicator\nservice"]
        CE["CompanyEnrichmentService\nasync scraper"]
        ES["EmbeddingService\nSingleton ML Model"]
        RS["RuleScorer\nheuristics"]
        CR["CompanyRanker\ncosine + hybrid"]
        HP["HybridPipelineService\norchestrator"]
    end

    subgraph ExternalAPIs["☁️ External APIs"]
        GEM["Google Gemini 2.0 Flash\nLLM Inference API"]
        GP["Google Places API (New)\nplaces:searchText"]
    end

    subgraph MLLayer["🤖 ML Layer (Local)"]
        ST["sentence-transformers\nall-MiniLM-L6-v2\n384-dim embeddings"]
        SK["scikit-learn\ncosine_similarity"]
    end

    subgraph WebTargets["🌍 Target Websites"]
        W1["Company Website 1"]
        W2["Company Website 2"]
        WN["Company Website N"]
    end

    U -->|HTTPS| NX
    NX -->|REST/JSON| GW
    GW --> PA
    GW --> ICPG
    GW --> CD
    GW --> HP

    PA -->|Prompt| GEM
    ICPG -->|Prompt| GEM

    CD --> QG
    QG --> GP
    GP -->|Company metadata| DED
    DED -->|Unique companies| HP

    HP --> CE
    CE -->|async GET| W1
    CE -->|async GET| W2
    CE -->|async GET| WN

    HP --> CR
    CR --> RS
    CR --> ES
    ES --> ST
    CR --> SK

    GW -->|Ranked JSON| NX
    NX -->|Results| U
```

---

## 19. User Workflow Diagram

```mermaid
flowchart TD
    A([🖥️ Open Application]) --> B["Enter Product Description\n+ Target Location"]
    B --> C["Click 'Generate Leads'"]
    C --> D{"Pipeline Execution"}

    D --> E["Stage 1: Analyzing\nPOST /analyze-product\n→ Gemini 2.0 Flash\n→ Returns ProductAnalysis"]
    E --> F["Stage 2: ICP\nPOST /generate-icp\n→ Gemini 2.0 Flash\n→ Returns ICP"]
    F --> G["Stage 3: Discovering\nPOST /discover-companies\n→ Google Places API\n→ Returns Company List"]
    G --> H["Stage 4: Scoring\nPOST /score-companies\n→ Scrape Websites\n→ Generate Embeddings\n→ Compute Hybrid Scores"]
    H --> I["Stage 5: Complete\nResults Returned"]

    I --> J["📊 View Product Analysis Card\n(Product name, category,\nvalue props, use cases)"]
    I --> K["🎯 View ICP Card\n(Industries, buyer personas,\npain points, decision makers)"]
    I --> L["🏆 View Ranked Company Cards\n(final_score, rule_score, embedding_score,\ngoogle_categories, website_text preview)"]

    J --> M{{"Satisfied with results?"}}
    K --> M
    L --> M
    M -->|Yes| N([✅ Export / Use Leads])
    M -->|No| B
```

---

## 20. Project Directory

```
B2B Lead Generator/
├── frontend/
│   ├── public/
│   │   └── favicon.ico
│   ├── src/
│   │   ├── app/
│   │   │   ├── globals.css
│   │   │   ├── layout.tsx            # Root layout, font imports
│   │   │   └── page.tsx              # Main dashboard page with pipeline orchestration
│   │   ├── components/
│   │   │   ├── ui/                   # shadcn/ui primitives (Badge, etc.)
│   │   │   ├── CompanyCard.tsx       # Lead card with hybrid scores
│   │   │   ├── ICPCard.tsx           # ICP display card
│   │   │   ├── LoadingPipeline.tsx   # Pipeline stage indicator
│   │   │   ├── ProductAnalysisCard.tsx
│   │   │   └── ProductForm.tsx       # User input form
│   │   ├── services/
│   │   │   └── api.ts                # Centralised Axios API client
│   │   └── types/
│   │       ├── company.ts            # Company interface (enriched)
│   │       ├── icp.ts                # ICP interface
│   │       ├── lead.ts               # Lead = Company type alias
│   │       └── productAnalysis.ts    # ProductAnalysis interface
│   ├── next.config.ts
│   ├── package.json
│   ├── tailwind.config.ts
│   └── tsconfig.json
│
└── backend/
    ├── app/
    │   ├── api/
    │   │   ├── __init__.py
    │   │   ├── routes.py
    │   │   ├── company_routes.py
    │   │   └── lead_scoring_routes.py
    │   ├── schemas/
    │   │   ├── __init__.py
    │   │   ├── request.py
    │   │   ├── product_analysis.py
    │   │   ├── icp.py
    │   │   ├── company.py
    │   │   ├── company_search_request.py
    │   │   ├── lead_score.py
    │   │   ├── lead_score_request.py
    │   │   └── scored_company.py
    │   ├── services/
    │   │   ├── product_analyzer.py
    │   │   ├── icp_generator.py
    │   │   ├── query_generator.py
    │   │   ├── company_discovery.py
    │   │   ├── deduplication.py
    │   │   ├── normalization.py
    │   │   ├── company_enrichment.py
    │   │   ├── icp_embedding_service.py
    │   │   ├── company_embedding_service.py
    │   │   ├── embedding_service.py
    │   │   ├── rule_scorer.py
    │   │   ├── company_ranker.py
    │   │   ├── hybrid_pipeline.py
    │   │   ├── lead_scorer.py        # Legacy (LLM scoring, retained)
    │   │   └── connectors/
    │   │       ├── base_connector.py
    │   │       ├── google_connector.py
    │   │       ├── indiamart_connector.py
    │   │       ├── justdial_connector.py
    │   │       └── apollo_connector.py
    │   ├── prompts/
    │   │   ├── product_analysis_prompt.txt
    │   │   ├── icp_generation_prompt.txt
    │   │   ├── lead_scoring_prompt.txt
    │   │   └── batch_lead_scoring_prompt.txt
    │   ├── config.py
    │   └── main.py
    ├── venv/
    ├── .env
    ├── requirements.txt
    └── README.md
```

---

## 21. Tech Stack Justification

### 21.1 FastAPI vs. Django / Flask

| Dimension | FastAPI | Django | Flask |
|---|---|---|---|
| **Async Support** | Native (ASGI) | Limited (requires async view setup) | No (WSGI, sync by default) |
| **Performance** | Very High (uvicorn + async I/O) | Moderate | Moderate |
| **Schema Validation** | Pydantic v2 (built-in) | DRF serializers | No built-in |
| **Auto-generated Docs** | Yes (OpenAPI/Swagger, ReDoc) | Partial (DRF) | No |
| **Concurrency** | asyncio-native, ideal for I/O-bound ML pipelines | Thread-based | Thread-based |
| **Fit for this project** | ✅ Excellent — all API calls, scraping, and ML are I/O-bound | ❌ Overkill ORM/admin, sync-first | ❌ Lacks built-in validation |

**Decision:** FastAPI was selected because the pipeline is heavily I/O-bound (external API calls, web scraping) and benefits enormously from true async execution. Pydantic v2 integration provides type-safe contracts throughout with zero boilerplate.

---

### 21.2 Gemini vs. GPT-4 / Claude

| Dimension | Gemini 2.0 Flash | GPT-4o | Claude 3.5 Sonnet |
|---|---|---|---|
| **Structured Output** | Native JSON mode (`response_mime_type`) | JSON mode via `response_format` | Tool use / structured output |
| **Speed** | Very fast (Flash variant) | Moderate | Fast |
| **Cost** | Low (Flash pricing) | Moderate | Moderate |
| **Python SDK** | `google-genai` with native async | `openai` with async | `anthropic` with async |
| **Integration Complexity** | Low | Low | Low |

**Decision:** Gemini 2.0 Flash provides the best latency-to-cost ratio for the two structured extraction tasks (product analysis, ICP generation). The native JSON response mode eliminates parsing fragility. The `google-genai` SDK's `aio` module enables clean async integration.

---

### 21.3 all-MiniLM-L6-v2 vs. Voyage / OpenAI text-embedding-3-small

| Dimension | all-MiniLM-L6-v2 | text-embedding-3-small | Voyage AI |
|---|---|---|---|
| **Hosting** | Local (zero API cost) | API (per-token cost) | API (per-token cost) |
| **Latency** | ~5-10ms local CPU | ~100-200ms API round-trip | ~100-200ms API round-trip |
| **Dimensions** | 384 | 1536 | 1024 |
| **Quality** | Good for domain-agnostic similarity | Excellent | Excellent |
| **Privacy** | Company website text stays local | Sent to OpenAI | Sent to Voyage |
| **Offline Capability** | Yes | No | No |

**Decision:** `all-MiniLM-L6-v2` is selected for its zero cost, zero latency API overhead, and the fact that it runs entirely locally. For a B2B platform, sending scraped company website content to a third-party embedding API raises privacy and data residency concerns. The quality trade-off is acceptable for this use case, and the model can be replaced with a larger local model (e.g., `all-mpnet-base-v2`) as needed without changing any API contracts.

---

### 21.4 Google Places vs. Apollo / LinkedIn / Crunchbase

| Dimension | Google Places | Apollo.io | LinkedIn | Crunchbase |
|---|---|---|---|---|
| **Data Freshness** | Real-time | Periodic updates | Real-time | Periodic |
| **Geographic Coverage** | Global, excellent local coverage | Global, B2B focused | Global | Startup-focused |
| **Data Type** | Business directory (physical locations) | Contacts + companies | Professional network | Funding + tech |
| **API Availability** | Yes (paid, free tier) | Yes (paid) | Restricted | Yes (paid) |
| **Scraping Required** | No | No | Yes (ToS issues) | No |
| **Cost** | Low per request | High (subscription) | High (Premium API) | Moderate |

**Decision:** Google Places provides the most cost-effective, real-world-grounded company discovery, particularly for geographically targeted B2B search. Its coverage of physical businesses (manufacturers, service providers, technology firms) aligns well with the target use case. The connector architecture allows Apollo, Crunchbase, or LinkedIn integrations to be added without modifying the discovery pipeline.

---

### 21.5 Cosine Similarity vs. LLM Ranking

| Dimension | Cosine Similarity (local) | LLM Ranking (Gemini) |
|---|---|---|
| **Cost** | Zero (local compute) | $$ per 1K tokens × N companies |
| **Latency** | < 1ms per pair | 2-5s per company (sequential) or rate limited (batch) |
| **Scalability** | O(N) linear, trivially parallelizable | API rate limited (RPM/TPM quotas) |
| **Interpretability** | Numeric score (requires explanation separately) | Natural language reasoning generated |
| **Consistency** | Deterministic | Stochastic (temperature > 0) |
| **Privacy** | Company data stays local | Sent to Gemini |

**Decision:** Cosine similarity with a local embedding model is the architecturally superior choice for the scoring phase. LLM ranking was the original implementation but was replaced because it scaled poorly (rate limits with N companies), was expensive, inconsistent, and sent potentially sensitive company data to a third-party API. The hybrid system recovers interpretability through the rule-based component without sacrificing cost or latency.

---

## 22. Design Patterns

### 22.1 Dependency Injection

**Where:** FastAPI route handlers use `Depends()` for service instantiation.

```python
@router.post("/score-companies")
async def score_companies(
    request: BatchLeadScoreRequest,
    pipeline: HybridPipelineService = Depends(get_pipeline_service)
):
```

**Rationale:** Decouples the route handler from service construction logic. Enables easy substitution of mock services during testing without modifying route code.

---

### 22.2 Strategy Pattern

**Where:** The scoring system treats `RuleScorer` and the embedding cosine similarity computation as interchangeable strategies consumed by `CompanyRanker`.

**Rationale:** The `CompanyRanker` is agnostic to how each score is computed. New scoring strategies (e.g., a fine-tuned classifier, a graph-based score) can be introduced by implementing a `BaseScoringStrategy` interface and injecting it into the ranker.

---

### 22.3 Adapter Pattern

**Where:** Each data source connector (`GoogleConnector`, `IndiaMartConnector`, `ApolloConnector`) implements the `BaseConnector` abstract interface.

```python
class BaseConnector(ABC):
    @abstractmethod
    async def search(self, query: str, location: str) -> List[Company]:
        ...
```

**Rationale:** The `CompanyDiscoveryService` is completely decoupled from the specifics of any data source. Adding a new connector (LinkedIn, Crunchbase) requires only implementing the `BaseConnector` interface and registering it in the `connectors` list.

---

### 22.4 Singleton Pattern

**Where:** `EmbeddingService` uses Python's `__new__` method to enforce a single instance.

```python
class EmbeddingService:
    _instance = None
    _model = None

    def __new__(cls):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
            cls._model = SentenceTransformer("all-MiniLM-L6-v2")
        return cls._instance
```

**Rationale:** The embedding model is ~90MB in memory and takes ~500ms to load. Loading it once and reusing it across all requests is essential for performance.

---

### 22.5 Template Method Pattern

**Where:** Prompt templates in `app/prompts/*.txt` define the structure of LLM calls with `{{PLACEHOLDER}}` variables.

**Rationale:** Externalizing prompt templates from service code enables prompt iteration without code changes or redeployment. Prompts can be versioned, reviewed, and A/B tested independently of application logic.

---

### 22.6 Factory Pattern

**Where:** The `get_pipeline_service()` and `get_lead_scorer()` dependency functions in the route handlers act as factories, constructing service instances with all required dependencies.

**Rationale:** Centralizes service construction, making it straightforward to manage service lifecycles and swap implementations.

---

## 23. Future Enhancements

### 23.1 Company Enrichment Caching (Redis)

**Integration:** After `CompanyEnrichmentService.enrich()` scrapes a company, persist the result (`website_text` and embedding vector) in Redis keyed by `google_place_id` with a TTL of 24 hours. On subsequent requests, the `enrich()` method checks the cache before issuing HTTP requests. This eliminates redundant scraping for companies that appear across multiple user sessions.

**Impact:** Reduces pipeline latency for popular/common companies. Reduces outbound network traffic significantly at scale.

---

### 23.2 Background Scraping with Celery

**Integration:** The scoring step currently blocks the HTTP response until all scraping and ranking are complete. In production, the `/score-companies` endpoint can return a `{ session_id }` immediately and delegate the pipeline to a Celery task worker. The frontend polls a `/results/{session_id}` endpoint (or subscribes via WebSocket/SSE) until results are ready.

**Impact:** Eliminates HTTP timeout risk for large company lists. Enables queue-based backpressure management.

---

### 23.3 PostgreSQL Persistence

**Integration:** Using the schema defined in Section 10, each pipeline run would persist `ProductAnalysis`, `ICP`, discovered `Company` records, and `RankingResults`. This creates a historical audit trail, enables analytics on which products generate which leads, and allows re-running ranking sessions without re-calling external APIs.

**Impact:** Transforms the platform from a stateless tool to a persistent intelligence database.

---

### 23.4 Vector Database (Qdrant)

**Integration:** Company embeddings generated during enrichment would be upserted into a **Qdrant** collection, keyed by `google_place_id`. For new ICP requests, the system first performs an ANN (Approximate Nearest Neighbor) search in Qdrant to retrieve semantically similar companies from prior sessions, supplementing or replacing the Google Places discovery step for known markets.

**Impact:** Dramatically accelerates discovery for repeat queries. The vector database becomes a growing company intelligence corpus.

---

### 23.5 RAG-Enhanced Company Profiles

**Integration:** Using the `website_text` and any other collected data as a corpus, a RAG (Retrieval-Augmented Generation) system could answer dynamic questions about each company: *"Does this company have procurement authority at the plant manager level?"* or *"What evidence is there of recent expansion?"* This would replace or supplement the current rule-based scoring with LLM reasoning grounded in retrieved facts.

**Impact:** Significantly improves scoring quality and adds interpretable reasoning to each lead card.

---

### 23.6 AI Agents for Multi-Step Discovery

**Integration:** The current pipeline is linear. An agentic approach would allow the system to dynamically decide to scrape LinkedIn profiles, search news articles for buying signals, or query Crunchbase for funding rounds — all based on the ICP and intermediate results. Using **LangGraph** or the **Gemini API's function calling** capabilities, an AI agent could orchestrate multi-hop discovery with dynamic tool selection.

**Impact:** Transforms the platform from a fixed pipeline into an adaptive intelligence system capable of discovering signals from heterogeneous sources.

---

### 23.7 Fine-Tuned Embedding Model

**Integration:** Collect ground truth data from user feedback (e.g., marking leads as "good fit" or "not a fit"). Use this data to fine-tune the `all-MiniLM-L6-v2` model on B2B lead matching pairs using contrastive learning (e.g., `sentence-transformers` training with `MultipleNegativesRankingLoss`). Replace the base model in `EmbeddingService` with the fine-tuned checkpoint.

**Impact:** Significantly improves `embedding_score` accuracy for the specific B2B domain, reducing the reliance on the rule-based component.

---

*Document End — Version 1.0*

*This blueprint is intended to provide sufficient technical depth for an independent engineering team to implement the complete platform from scratch. All architectural decisions are documented with their rationale to facilitate future modifications and enhancements.*
