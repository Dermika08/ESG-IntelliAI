\# Database Schema



\## Overview



ESG-IntelliAI uses SQLite with SQLAlchemy ORM for document metadata and processing-result storage.



\*\*Database file:\*\* `data/esg\_intelliai.db`



\## Documents Table



Table name: `documents`



| Column | Data Type | Constraints / Default | Description |

|---|---|---|---|

| id | String | Primary Key | Unique document identifier |

| filename | String | NOT NULL | Original uploaded filename |

| path | String | NOT NULL | Stored document file path |

| status | String | Default: `uploaded` | Current document processing status |

| created\_at | String | UTC timestamp | Document creation time |

| result\_json | Text | Nullable | Serialized processing result |



\## Data Flow



1\. A user uploads a document.

2\. The application stores the uploaded file in local storage.

3\. Document metadata is recorded in the `documents` table.

4\. The processing workflow updates the document status and stores the result.

5\. The application retrieves stored metadata and results for display.



\## Implementation



\- Database: SQLite

\- ORM: SQLAlchemy

\- Database configuration: `backend/db.py`

\- File and result operations: `backend/storage.py`

\- Database initialization: SQLAlchemy `Base.metadata.create\_all(engine)`



\## Current Scope



The current implementation uses a single document table. Agent traces, metric candidates, evidence, and calculation details are maintained through the processing workflow and its result data rather than separate normalized database tables.	

