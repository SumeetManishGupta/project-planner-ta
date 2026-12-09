# FactWise - Team Project Planner

A backend application for managing users, teams, project boards and tasks. The application allows users to be grouped into teams, tasks to be assigned to team members, and boards to be closed once all their tasks are complete. A board can also be exported as a readable text report.

The project uses Django for the HTTP APIs and local JSON files for persistence, as required by the assignment. The provided base classes are extended by concrete service classes without changing their original definitions.

## Tech stack

- Python 3.10 or above
- Django — HTTP request handling and routing
- Pydantic v2 — request validation
- JSON — local file storage
- Postman — manual API testing

## Getting started

From the project root, create and activate a virtual environment.

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python manage.py check
python manage.py runserver
```

On Linux or macOS, activate the environment using `source .venv/bin/activate` instead.

The server runs at `http://127.0.0.1:8000/`. To check whether it is running, send a GET request to `/api/health/`.

No database migrations or external database setup are required. The storage layer creates `db/data.json` when the file does not exist.

## Project structure

```text
factwise-python/
├── config/                     # Django settings and root URLs
├── projectplanner/
│   ├── schemas/                # Pydantic request schemas
│   ├── services/
│   │   ├── user_service.py
│   │   ├── team_service.py
│   │   └── board_service.py
│   ├── storage/
│   │   └── json_storage.py
│   ├── exceptions.py
│   ├── views.py
│   └── urls.py
├── db/                         # Application data (generated at runtime)
├── out/                        # Generated board reports
├── user_base.py
├── team_base.py
├── project_board_base.py
├── manage.py
├── requirements.txt
├── ProblemStatement.md
├── POSTMAN_TESTING.md           # Detailed manual testing guide, if included
└── README.md
```

## Implementation approach

I kept the business logic separate from the Django views so that the methods defined in the base classes can also be called directly without making an HTTP request.

```text
HTTP request → URL routing → View → Service → JSON storage
                              ↑       ↓
                         HTTP response  Pydantic validation
```

The views pass the request body as a JSON string to the appropriate service. The service validates the input, checks the business rules, reads or updates the stored data and returns a JSON string. The view converts that result into an HTTP response.

I used native Django views rather than adding Django REST Framework because the service methods already define the request and response contracts. I also kept the exception handling explicit using `try-except` blocks in the views. This involves some repetition, but makes each endpoint easy to follow and debug.

Pydantic handles field types, required fields, length restrictions and allowed task statuses. Checks that depend on stored data, such as duplicate names or team membership, are handled in the services.

## Data storage

The application stores four collections in `db/data.json`:

```json
{
    "users": {},
    "teams": {},
    "boards": {},
    "tasks": {}
}
```

Each collection is a dictionary keyed by a generated UUID. Teams store member IDs, boards reference their team ID, and tasks reference their board and assigned user IDs. This avoids storing multiple copies of the same user or team information.

I chose a single JSON file because the assignment requires local file storage and several operations need to access related collections together. Dictionary lookups by ID are straightforward, although uniqueness checks and some list operations still require scanning records.

The storage layer uses a reentrant lock (`RLock`) to protect read-modify-write operations within a single process. Updates are written to a temporary file and then moved into place using `os.replace()`. This reduces the risk of leaving a partially written JSON file. If an exception occurs inside a transaction, the modified data is not saved.

The file is read and rewritten as a whole, so this approach is intended for a small, local application rather than a large multi-worker production system.

## API reference

Base URL: `http://127.0.0.1:8000/api`

All POST requests accept JSON. GET requests do not require a body. The operation-based URLs follow the supplied service method contracts.

| Method | Endpoint | Service method | Request fields | Success |
|---|---|---|---|---|
| GET | `/health/` | Health check | — | 200 |
| POST | `/users/create/` | `create_user` | name, display_name | 201 |
| GET | `/users/` | `list_users` | — | 200 |
| POST | `/users/describe/` | `describe_user` | id | 200 |
| POST | `/users/update/` | `update_user` | id, user (name, display_name) | 200 |
| POST | `/users/teams/` | `get_user_teams` | id | 200 |
| POST | `/teams/create/` | `create_team` | name, description, admin | 201 |
| GET | `/teams/` | `list_teams` | — | 200 |
| POST | `/teams/describe/` | `describe_team` | id | 200 |
| POST | `/teams/update/` | `update_team` | id, team (name, description, admin) | 200 |
| POST | `/teams/add-users/` | `add_users_to_team` | id, users | 200 |
| POST | `/teams/remove-users/` | `remove_users_from_team` | id, users | 200 |
| POST | `/teams/users/` | `list_team_users` | id | 200 |
| POST | `/boards/create/` | `create_board` | name, description, team_id, creation_time | 201 |
| POST | `/boards/close/` | `close_board` | id | 200 |
| POST | `/boards/` | `list_boards` | id (team ID) | 200 |
| POST | `/boards/export/` | `export_board` | id (board ID) | 200 |
| POST | `/tasks/create/` | `add_task` | title, description, board_id, user_id, creation_time | 201 |
| POST | `/tasks/update-status/` | `update_task_status` | id, status | 200 |

### Example workflow

1. Create a user with `POST /users/create/`:

   ```json
   {"name":"admin01","display_name":"Admin User"}
   ```

2. Use the returned user ID to create a team with `POST /teams/create/`:

   ```json
   {"name":"Backend Team","description":"API development","admin":"<user_id>"}
   ```

3. Create a board using `POST /boards/create/`:

   ```json
   {"name":"Sprint 1","description":"Initial development","team_id":"<team_id>","creation_time":"2026-12-09T10:00:00+00:00"}
   ```

4. Add a task using `POST /tasks/create/`:

   ```json
   {"title":"Implement API","description":"Create user endpoints","board_id":"<board_id>","user_id":"<user_id>","creation_time":"2026-12-09T10:00:00+00:00"}
   ```

5. Complete the task using `POST /tasks/update-status/`:

   ```json
   {"id":"<task_id>","status":"COMPLETE"}
   ```

6. Close the board using `POST /boards/close/`, then export it using `POST /boards/export/`. Both requests take `{"id":"<board_id>"}`.

Replace the placeholders with IDs returned by the preceding requests. Creation endpoints return `{"id":"<generated_id>"}`. Export returns `{"out_file":"<filename>"}`. Mutations without a specified response return an empty JSON object.

## Assumptions and decisions

Some details were not specified in the method documentation. I made the following choices to keep the behaviour consistent.

| Method | Assumption and reason |
|---|---|
| `create_user` | Usernames and display names must be non-empty. Uniqueness is case-sensitive. UUIDs and server-generated UTC creation times are used. |
| `list_users` | Returns records in stored order, without IDs, as specified in the response contract. No pagination is added. |
| `describe_user` | Returns an empty `description` because user creation does not accept or store a description, but the describe response requires one. |
| `update_user` | The original username must be supplied unchanged; only the display name is modified. Returns `{}` on success. |
| `get_user_teams` | Returns teams where the user is a member, including teams they administer. A valid user with no teams receives an empty list. |
| `create_team` | The admin must be an existing user and is automatically added as the first member. Team names are non-empty and case-sensitive; descriptions may be empty. |
| `list_teams`, `describe_team` | Return the documented fields without exposing the internal members list. No pagination or sorting is added. |
| `update_team` | A new admin must exist and is added to the members list if necessary. The previous admin remains a member. Creation time is unchanged. |
| `add_users_to_team` | The limit of 50 is interpreted as the number of IDs per request, not total team capacity. Empty lists are rejected. Existing members are not added twice. All supplied users must exist. |
| `remove_users_from_team` | The same 50-ID request limit applies to removal. The current admin cannot be removed. Removing an existing user who is not a member has no effect. Existing task assignments are retained when a member leaves. |
| `list_team_users` | Members are returned in stored order. Changing the admin does not reorder the list. |
| `create_board` | New boards start with status `OPEN` and no end time. The team must exist. Board names are non-empty and unique within their team, using case-sensitive comparison. |
| `add_task` | The documented request omits a board identifier, so `board_id` is required to identify the target board. `user_id` is treated as a user ID despite the placeholder referring to a team ID. The user must belong to the board's team. New tasks start as `OPEN`. |
| `update_task_status` | Any of the three documented statuses can be selected while the board is open. Tasks on closed boards cannot be modified. |
| `close_board` | An empty board can be closed because it has no incomplete tasks. Closing an already closed board raises a conflict. The end time is generated by the server in UTC. |
| `list_boards` | Only open boards for the requested team are returned, as specified in the base method comment. An existing team without open boards receives an empty list. |
| `export_board` | Both open and closed boards can be exported. Each export has a unique filename to avoid overwriting earlier reports. An empty board shows 0% task completion. |

Across all methods, unknown resource IDs raise exceptions. Request schemas reject unexpected fields and incorrect data types. Empty names and IDs are rejected. Board and task creation times are accepted as non-empty strings; callers should use ISO 8601 timestamps. Date format validation is not currently enforced.

The different display-name limits (64 characters on creation and 128 on update), immutable username, board closure condition and allowed task statuses come directly from the supplied method documentation, rather than being new assumptions.

## Error handling

| HTTP status | Meaning |
|---|---|
| 200 | Successful read or update |
| 201 | Resource created |
| 400 | Invalid JSON, invalid fields or business rule violation |
| 404 | Requested resource does not exist |
| 405 | HTTP method not allowed |
| 409 | Duplicate name or conflicting operation |
| 500 | Unexpected server or storage error |

Expected errors are returned as JSON, for example:

```json
{"error":"Username already exists"}
```



## Testing

The APIs can be tested using Postman with `Content-Type: application/json` for POST requests. 

## Current limitations

Since this was an assignment implementation. Authentication, authorization, production CSRF configuration and deployment security are outside its current scope. The admin field represents team ownership information, not an authenticated permission check. File locking works within one process only. There is no pagination, database indexing or automatic recovery of corrupted JSON. These are areas that could be improved if the application were extended for production use.

## Submission

The final ZIP should contain the source code, original base classes, `requirements.txt` and this README. Generated database files, exported reports, the virtual environment, installed libraries, Git metadata and Python cache files should be excluded. The application creates its storage and export directories as needed.
