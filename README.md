# oddball-code-challenge-repo-1797441869377-sampson-architect

# Production Data Platform Architecture Challenge

## Problem Description
Bryce, this coding challenge is for an **Architect** position and is designed at a **senior level**. The goal is to assess how you design and implement a production-oriented data platform slice that reflects real-world architecture concerns across database design, Python ETL, Kafka-style event ingestion, API integration, Terraform-based infrastructure thinking, and compliance-aware engineering.

You will work from the provided starter files to implement a small but realistic architecture workflow:
- ingest customer account events from an API source,
- transform and normalize the data through a Python ETL pipeline,
- persist the transformed records into a production database schema,
- publish processing outcomes as Kafka-style events,
- and document infrastructure/compliance considerations appropriate for an Architect.

This exercise is intentionally scoped to be completable in **90 minutes**. Focus on correctness, architectural clarity, maintainability, and pragmatic tradeoffs rather than building a large system.

## Requirements
Complete the following tasks using the provided starter files:

1. **API Ingestion**
   - Use the provided API client stub to retrieve account records.
   - Support reading from the included sample payload source without requiring external credentials.

2. **Python ETL Implementation**
   - Implement transformation logic to normalize incoming records into a canonical structure.
   - Validate required fields.
   - Add compliance-aware handling for sensitive fields:
     - mask or avoid logging raw email values,
     - preserve region and consent metadata,
     - capture an audit timestamp.

3. **Production Database Architecture**
   - Persist normalized records into SQLite using the provided schema bootstrap.
   - Ensure inserts are idempotent by account ID.
   - Store processing status and audit metadata suitable for operational reporting.

4. **Kafka-style Event Emission**
   - Publish a processing event for each successfully transformed record to the local event sink.
   - Event payloads should include account ID, processing status, region, and processed timestamp.

5. **Terraform/Infrastructure Thinking**
   - Complete the Terraform starter so it reflects the core infrastructure components for this workflow.
   - Keep it concise and production-minded.
   - Include variables/tags relevant to environment and compliance.

6. **Compliance Considerations**
   - In your implementation and notes, demonstrate awareness of compliance-sensitive architecture concerns such as:
     - PII minimization,
     - auditability,
     - regional metadata handling,
     - secure-by-default infrastructure patterns.

7. **Architectural Notes**
   - Add a short section to your submission notes describing tradeoffs you made if this were scaled for production.

## Technical Specifications
### Expected Stack
Only use technologies relevant to the role:
- **Python 3.11+** for ETL and orchestration
- **SQLite** as the local stand-in for a production relational database
- **Kafka-style event output** via local file sink
- **HTTP/API integration** through the provided Python client pattern
- **Terraform** for infrastructure definition

### Provided Starter Files
You are given these starter files:
- `src/main.py`
- `src/pipeline.py`
- `data/sample_api_response.json`
- `infra/main.tf`
- `README_SUBMISSION.md`

### What You Should Implement
In `src/pipeline.py`:
- record normalization
- validation
- compliance-safe masking helper usage
- database upsert logic
- event emission logic

In `src/main.py`:
- wire the pipeline together end-to-end
- print a concise summary only

In `infra/main.tf`:
- complete the Terraform configuration with a practical architecture skeleton for:
  - ETL compute
  - managed database
  - streaming/event integration
  - tagging/compliance metadata

### Constraints
- Keep the solution scoped for **90 minutes**.
- Do not add unnecessary frameworks.
- Keep code clean and runnable locally.
- Avoid logging raw sensitive values.

### Local Run Expectations
A reviewer should be able to:
1. Run the Python script locally.
2. See normalized records persisted to SQLite.
3. See processing events written to the local event sink file.
4. Review Terraform structure for architectural completeness.

## Evaluation Criteria
Your submission will be evaluated on:

1. **Architecture Judgment**
   - sensible production-oriented design choices
   - clear separation of concerns
   - practical handling of database, ETL, APIs, and eventing

2. **Code Quality**
   - readability
   - maintainability
   - correctness
   - pragmatic structure

3. **Data Engineering Fundamentals**
   - normalization quality
   - idempotent persistence
   - reliable event generation

4. **Compliance Awareness**
   - safe treatment of PII
   - audit metadata capture
   - evidence of secure-by-default thinking

5. **Infrastructure Design**
   - Terraform clarity
   - environment-aware structure
   - relevance to an Architect role

6. **Communication**
   - concise explanation of assumptions and tradeoffs

## Submission Instructions
Submit:
1. Your completed code changes.
2. Your completed Terraform file.
3. A short note in `README_SUBMISSION.md` covering:
   - assumptions,
   - tradeoffs,
   - how you would evolve this into a production-grade platform.

### Optional but Helpful
If you have time, include:
- a brief schema rationale,
- retry/error-handling notes,
- indexing or partitioning considerations for scale.
