1. Executive Summary & Problem Statement

Users frequently hoard fragmented pieces of critical everyday information—gift card codes, warranty receipts, recipe snippets, appliance manuals, and login notes—across screenshots, email threads, and messaging apps. There is no lightweight, zero-overhead central space to organize them.

Smart Pocket is a local-first digital organizer that allows users to store both digital files (images, PDFs) and plain text organized by categories. Each category features custom dynamic metadata fields (e.g., expiration dates, store name, voucher codes), powered by a unified dashboard with quick search and countdown alerts.

2. Goals & Non-Goals

Goals (In Scope)

Local-First Architecture: Zero cloud account friction; runs entirely on localhost with local SQLite storage and a local file directory.

Dynamic Custom Schemas: Built-in ability to define new categories with customized input fields (Text, Number, Date) without requiring database migrations.

Fast Ingestion: Drag-and-drop or file upload paired with tailored metadata inputs.

Actionable Metadata: Visual expiration alerts (e.g., "Gift card expiring in 7 days") and quick-copy action buttons.

Non-Goals (Out of Scope for v1.0)

Multi-user authentication, roles, or cloud sync.

End-to-end banking-grade cryptographic hashing.

Native mobile apps (web responsive viewport only).

3. High-Level Architecture

hubDiagram

Component Details

Frontend: React (Vite) + Tailwind CSS + Lucide Icons.

Backend: FastAPI (Python 3.10+) with Uvicorn server and Pydantic validation.

Database: SQLite managed via SQLAlchemy ORM.

File Storage: Local file system directory (./backend/uploads/) mounted as static files.

4. Data Models & Database Schema

4.1 categories Table

Stores pre-seeded and user-created categories along with their expected metadata schema.

Column

Type

Constraints

Description

id

Integer

PK, Auto-increment

Unique identifier

name

String(100)

Unique, Not Null

Category display name

icon

String(50)

Not Null

Lucide icon identifier (e.g., gift, receipt)

color

String(20)

Not Null

Badge color token (e.g., emerald, amber, sky)

dynamic_fields

JSON

Not Null

Array of field definition objects

created_at

DateTime

Default: utcnow

Timestamp

Example dynamic_fields JSON structure:

codeJSON

[
  {"key": "expiration_date", "label": "Expiration Date", "type": "date"},
  {"key": "code", "label": "Voucher Code", "type": "text"},
  {"key": "amount", "label": "Amount (ILS)", "type": "number"}
]

4.2 items Table

Stores individual vault records, referencing categories and storing dynamic data as JSON.

Column

Type

Constraints

Description

id

Integer

PK, Auto-increment

Unique identifier

category_id

Integer

FK (categories.id), Not Null

Linked category

title

String(255)

Not Null

Item title (e.g., "Zara Gift Card")

notes

Text

Nullable

General notes or recipe body

file_path

String(500)

Nullable

Path to file in /uploads

file_type

String(100)

Nullable

MIME type (e.g., image/png, application/pdf)

custom_data

JSON

Default: {}

Key-value pairs matching category schema

created_at

DateTime

Default: utcnow

Timestamp

updated_at

DateTime

Default: utcnow

Updated timestamp

5. Functional Requirements (User Stories)

ID

Priority

As a User, I Want to...

Acceptance Criteria

FR-01

P0

View pre-seeded default categories

System initializes with: Gift Cards, Invoices & Warranties, Recipes, Credentials & Notes.

FR-02

P0

Add an item with file or text

Can upload an image/PDF or enter text; input form dynamically reflects category's dynamic_fields.

FR-03

P0

Browse items in a card grid

Cards show thumbnail preview, title, category badge, and top metadata fields.

FR-04

P0

Search and filter items

Can filter by category tab and type keywords matching title, notes, or JSON custom_data.

FR-05

P1

Create a custom category

Modal allows naming the category, picking an icon/color, and adding custom input definitions.

FR-06

P1

See expiration alerts

Any item with a date field flagged within 

≤30≤30

 days shows an alert badge (e.g., "Expires in 5 days").

FR-07

P1

Copy codes quickly

Detail view provides a single-click "Copy" button for any code/voucher field.

FR-08

P2

Delete / Edit an item

Updating metadata reflects instantly; deleting an item purges the file from local disk.

6. REST API Specifications

Categories API

GET /api/categories

Response: 200 OK → Array of Category objects with field definitions.

POST /api/categories

Body: { "name": "Travel Docs", "icon": "plane", "color": "blue", "dynamic_fields": [...] }

Response: 201 Created

Items API

GET /api/items

Query Params: category_id (optional), search (optional)

Response: 200 OK → Array of Item objects.

POST /api/items

Payload: multipart/form-data containing:

category_id (int)

title (str)

notes (str, optional)

custom_data (JSON string)

file (Binary upload, optional)

Response: 201 Created

DELETE /api/items/{id}

Response: 204 No Content (removes DB record and file from /uploads).

7. Non-Functional Requirements (NFR)

Performance: Dashboard item query and local image thumbnail load time under

150 ms150 ms

.



Data Integrity: Cascading operations ensure that deleting an item deletes its stored binary file from disk.

File Size Constraints: Maximum allowed file size per upload is

15 MB15 MB

. Supported formats: PNG, JPG, WEBP, PDF.



Local Storage Safety: Stored files are renamed using UUIDs ({uuid4}_{original_filename}) to prevent path traversal or name collisions.

8. Development Implementation Roadmap (Vibe Prompts)

codeCode

[ ] Phase 1: Backend Foundation (FastAPI, SQLite, Models, Seed Data, File Upload handler)
[ ] Phase 2: Frontend Layout (Dashboard, Category Tabs, Search Bar, Card Grid)
[ ] Phase 3: Dynamic Category Builder & Dynamic "Add Item" Modal
[ ] Phase 4: Expiration Badges, Quick-Copy buttons & Polish

