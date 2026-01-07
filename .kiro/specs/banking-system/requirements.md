# Requirements Document

## Introduction

A simple Banking System application designed for teaching REST API concepts, CRUD operations, Docker containerization, and database interactions. The system provides a FastAPI backend with a PostgreSQL database and a basic web UI for managing bank account details.

## Glossary

- **System**: The Banking System application comprising the API, database, and UI components
- **Account**: A bank account entity with customer details and balance information
- **API**: The FastAPI REST interface for account management operations
- **UI**: The web-based user interface for interacting with the system
- **Container**: Docker container running PostgreSQL database

## Requirements

### Requirement 1: Database Setup

**User Story:** As a developer, I want SQL files that seed a PostgreSQL database, so that I can quickly set up the data layer for development and testing.

#### Acceptance Criteria

1. THE System SHALL provide DDL files in a `data/` folder to create the accounts table with fields: id, name, email, balance, phone_number, and account_type
2. THE System SHALL provide DML files to seed initial sample data into the accounts table
3. WHEN the database is initialized, THE System SHALL enforce name, email, and balance as required fields
4. WHEN the database is initialized, THE System SHALL allow phone_number and account_type as optional fields

### Requirement 2: Account Data Model

**User Story:** As a developer, I want Pydantic data models for account entities, so that I have type-safe request/response handling.

#### Acceptance Criteria

1. THE System SHALL define a Pydantic model for Account with required fields: name (string), email (string), balance (decimal)
2. THE System SHALL define optional fields in the Account model: phone_number (string), account_type (string)
3. WHEN validating account data, THE System SHALL ensure email follows valid email format

### Requirement 3: RESTful API for Account Management

**User Story:** As a user, I want RESTful API endpoints to perform CRUD operations on accounts, so that I can manage bank account data programmatically.

#### Acceptance Criteria

1. WHEN a POST request is made to `/api/v1/accounts`, THE API SHALL create a new account and return it with status 201 Created
2. WHEN a GET request is made to `/api/v1/accounts`, THE API SHALL return a list of all accounts with status 200
3. WHEN a GET request is made to `/api/v1/accounts/{id}`, THE API SHALL return the account with the specified ID and status 200
4. IF a GET request is made for a non-existent account ID, THEN THE API SHALL return status 404 Not Found
5. WHEN a PUT request is made to `/api/v1/accounts/{id}`, THE API SHALL replace the account with the provided data and return status 200
6. WHEN a PATCH request is made to `/api/v1/accounts/{id}`, THE API SHALL partially update the account and return status 200
7. IF a PUT or PATCH request is made for a non-existent account ID, THEN THE API SHALL return status 404 Not Found
8. WHEN a DELETE request is made to `/api/v1/accounts/{id}`, THE API SHALL remove the account and return status 204 No Content
9. IF a DELETE request is made for a non-existent account ID, THEN THE API SHALL return status 404 Not Found
10. THE API SHALL use proper RESTful conventions: nouns for resources, HTTP methods for actions, appropriate status codes

### Requirement 4: OpenAPI Specification

**User Story:** As a developer, I want an OpenAPI specification, so that I can understand and document the API contract.

#### Acceptance Criteria

1. THE System SHALL generate an OpenAPI 3.0 specification from the FastAPI application
2. THE System SHALL expose the OpenAPI spec at `/openapi.json`
3. THE System SHALL provide Swagger UI documentation at `/docs`

### Requirement 5: Web User Interface

**User Story:** As a user, I want a simple web UI to manage accounts, so that I can perform CRUD operations without using API tools directly.

#### Acceptance Criteria

1. WHEN the UI loads, THE System SHALL display a list of all accounts fetched from the API
2. THE UI SHALL provide a form to create new accounts with all required and optional fields
3. THE UI SHALL provide edit functionality for existing accounts
4. THE UI SHALL provide delete functionality with confirmation for existing accounts
5. WHEN an API operation succeeds, THE UI SHALL display a success message and refresh the data
6. IF an API operation fails, THEN THE UI SHALL display an error message to the user

### Requirement 6: Infrastructure Setup Script

**User Story:** As a developer, I want a shell script to set up the entire environment, so that I can get started with one command.

#### Acceptance Criteria

1. THE Setup_Script SHALL check if Docker is installed and running
2. THE Setup_Script SHALL check if a PostgreSQL container already exists and handle it appropriately
3. THE Setup_Script SHALL start the PostgreSQL container using Docker Compose
4. THE Setup_Script SHALL wait for the database to be ready before proceeding
5. THE Setup_Script SHALL run the DDL and DML scripts to initialize the database
6. THE Setup_Script SHALL start the FastAPI application

### Requirement 7: Teardown Functionality

**User Story:** As a developer, I want a way to cleanly shut down the system and clear data, so that I can reset my environment.

#### Acceptance Criteria

1. WHEN a DELETE request is made to `/api/v1/admin/teardown`, THE System SHALL clear all data from the database and return status 204
2. WHEN teardown is triggered, THE System SHALL gracefully stop the application
3. THE System SHALL provide a teardown shell script as an alternative to the API endpoint

### Requirement 8: Basic Testing (Optional Exercise)

**User Story:** As a student, I want a simple test example, so that I can learn how to write tests and extend them as an exercise.

#### Acceptance Criteria

1. THE System SHALL include a basic pytest test file as a starting point
2. THE System SHALL include at least one example test for the API
3. THE System MAY be extended by students to add more validation and tests as a learning exercise
