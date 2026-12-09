
import json

from uuid import uuid4
from datetime import datetime, timezone
from django.conf import settings

from project_board_base import ProjectBoardBase

from projectplanner.storage.json_storage import JSONStorage

from projectplanner.schemas.board_schema import (
    CreateBoardSchema,
    BoardIdSchema,
    AddTaskSchema,
    UpdateTaskStatusSchema
)

from projectplanner.schemas.team_schema import TeamIdSchema

from projectplanner.exceptions import (
    ConflictError,
    NotFoundError,
    ValidationError
)


class BoardService(ProjectBoardBase):

    def __init__(self, storage: JSONStorage | None = None):
        self.storage = (
            storage if storage is not None
            else JSONStorage(settings.DATA_DIR / "data.json")
        )

    # 1. Create board
    def create_board(self, request: str) -> str:

        validated_data = CreateBoardSchema.model_validate_json(
            request
        )

        with self.storage.transaction() as data:

            if validated_data.team_id not in data["teams"]:
                raise NotFoundError("Team not found")

            for board in data["boards"].values():

                if (
                    board["team_id"] == validated_data.team_id
                    and board["name"] == validated_data.name
                ):
                    raise ConflictError(
                        "Board name already exists for this team"
                    )

            board_id = str(uuid4())

            data["boards"][board_id] = {
                "name": validated_data.name,
                "description": validated_data.description,
                "team_id": validated_data.team_id,
                "creation_time": validated_data.creation_time,
                "status": "OPEN",
                "end_time": None
            }

        return json.dumps({"id": board_id})

    # 2. Close board
    def close_board(self, request: str) -> str:

        validated_data = BoardIdSchema.model_validate_json(
            request
        )

        with self.storage.transaction() as data:

            board = data["boards"].get(validated_data.id)

            if board is None:
                raise NotFoundError("Board not found")

            if board["status"] == "CLOSED":
                raise ConflictError("Board is already closed")

            for task in data["tasks"].values():

                if (
                    task["board_id"] == validated_data.id
                    and task["status"] != "COMPLETE"
                ):
                    raise ValidationError(
                        "All tasks must be complete before closing"
                    )

            board["status"] = "CLOSED"

            board["end_time"] = datetime.now(
                timezone.utc
            ).isoformat()

        return json.dumps({})

    # 3. Add task to board
    def add_task(self, request: str) -> str:

        validated_data = AddTaskSchema.model_validate_json(
            request
        )

        with self.storage.transaction() as data:

            board = data["boards"].get(
                validated_data.board_id
            )

            if board is None:
                raise NotFoundError("Board not found")

            if board["status"] != "OPEN":
                raise ValidationError(
                    "Tasks can only be added to open boards"
                )

            if validated_data.user_id not in data["users"]:
                raise NotFoundError("Assigned user not found")

            team = data["teams"][board["team_id"]]

            if validated_data.user_id not in team["members"]:
                raise ValidationError(
                    "Assigned user must belong to the team"
                )

            for task in data["tasks"].values():

                if (
                    task["board_id"] == validated_data.board_id
                    and task["title"] == validated_data.title
                ):
                    raise ConflictError(
                        "Task title already exists for this board"
                    )

            task_id = str(uuid4())

            data["tasks"][task_id] = {
                "title": validated_data.title,
                "description": validated_data.description,
                "board_id": validated_data.board_id,
                "user_id": validated_data.user_id,
                "creation_time": validated_data.creation_time,
                "status": "OPEN"
            }

        return json.dumps({"id": task_id})

    # 4. Update task status
    def update_task_status(self, request: str) -> str:

        validated_data = UpdateTaskStatusSchema.model_validate_json(
            request
        )

        with self.storage.transaction() as data:

            task = data["tasks"].get(validated_data.id)

            if task is None:
                raise NotFoundError("Task not found")

            board = data["boards"][task["board_id"]]

            if board["status"] == "CLOSED":
                raise ValidationError(
                    "Cannot modify tasks of a closed board"
                )

            task["status"] = validated_data.status

        return json.dumps({})

    # 5. List open boards for a team
    def list_boards(self, request: str) -> str:

        validated_data = TeamIdSchema.model_validate_json(
            request
        )

        data = self.storage.read()

        if validated_data.id not in data["teams"]:
            raise NotFoundError("Team not found")

        result = []

        for board_id, board in data["boards"].items():

            if (
                board["team_id"] == validated_data.id
                and board["status"] == "OPEN"
            ):
                result.append({
                    "id": board_id,
                    "name": board["name"]
                })

        return json.dumps(result)

    # 6. Export board
    def export_board(self, request: str) -> str:

        validated_data = BoardIdSchema.model_validate_json(
            request
        )

        data = self.storage.read()

        board = data["boards"].get(validated_data.id)

        if board is None:
            raise NotFoundError("Board not found")

        team = data["teams"][board["team_id"]]

        tasks = [
            task
            for task in data["tasks"].values()
            if task["board_id"] == validated_data.id
        ]

        total_tasks = len(tasks)

        completed_tasks = sum(
            1 for task in tasks
            if task["status"] == "COMPLETE"
        )

        progress = (
            completed_tasks / total_tasks * 100
            if total_tasks > 0
            else 0
        )

        bar_length = 20
        filled = int(progress / 100 * bar_length)

        progress_bar = (
            "#" * filled
            + "-" * (bar_length - filled)
        )

        lines = [
            "=" * 60,
            "               PROJECT BOARD REPORT",
            "=" * 60,
            "",
            f"Board       : {board['name']}",
            f"Description : {board['description']}",
            f"Team        : {team['name']}",
            f"Status      : {board['status']}",
            f"Created At  : {board['creation_time']}",
            f"Closed At   : {board['end_time'] or 'N/A'}",
            "",
            "-" * 60,
            "PROGRESS SUMMARY",
            "-" * 60,
            f"Total Tasks : {total_tasks}",
            f"Completed   : {completed_tasks}",
            f"Remaining   : {total_tasks - completed_tasks}",
            f"Progress    : [{progress_bar}] {progress:.1f}%",
            ""
        ]

        for status in ["OPEN", "IN_PROGRESS", "COMPLETE"]:

            lines.extend([
                "-" * 60,
                status,
                "-" * 60
            ])

            status_tasks = [
                task for task in tasks
                if task["status"] == status
            ]

            if not status_tasks:
                lines.append("No tasks")
                lines.append("")

            for index, task in enumerate(status_tasks, start=1):

                user = data["users"][task["user_id"]]

                lines.extend([
                    f"{index}. {task['title']}",
                    f"   Description : {task['description']}",
                    f"   Assigned To : {user['display_name']}",
                    f"   Created At  : {task['creation_time']}",
                    ""
                ])

        lines.extend([
            "=" * 60,
            "END OF REPORT",
            "=" * 60
        ])

        settings.EXPORT_DIR.mkdir(
            parents=True,
            exist_ok=True
        )

        file_name = (
            f"board_{validated_data.id}_{uuid4().hex[:8]}.txt"
        )

        file_path = settings.EXPORT_DIR / file_name

        file_path.write_text(
            "\n".join(lines),
            encoding="utf-8"
        )

        return json.dumps({"out_file": file_name})
