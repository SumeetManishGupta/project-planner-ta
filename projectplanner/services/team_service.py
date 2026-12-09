
import json

from uuid import uuid4
from datetime import datetime, timezone
from django.conf import settings

from team_base import TeamBase

from projectplanner.storage.json_storage import JSONStorage

from projectplanner.schemas.team_schema import (
    CreateTeamSchema,
    TeamIdSchema,
    UpdateTeamSchema,
    TeamUsersSchema
)

from projectplanner.exceptions import (
    ConflictError,
    NotFoundError,
    ValidationError
)


class TeamService(TeamBase):

    def __init__(self, storage: JSONStorage | None = None):
        self.storage = (
            storage if storage is not None
            else JSONStorage(settings.DATA_DIR / "data.json")
        )

    # Helper method to format team response
    def _format_team(self, team: dict) -> dict:
        return {
            "name": team["name"],
            "description": team["description"],
            "creation_time": team["creation_time"],
            "admin": team["admin"]
        }

    # 1. Create team
    def create_team(self, request: str) -> str:

        validated_data = CreateTeamSchema.model_validate_json(
            request
        )

        with self.storage.transaction() as data:

            teams = data["teams"]
            users = data["users"]

            if validated_data.admin not in users:
                raise NotFoundError("Admin user not found")

            for team in teams.values():
                if team["name"] == validated_data.name:
                    raise ConflictError(
                        "Team name already exists"
                    )

            team_id = str(uuid4())

            teams[team_id] = {
                "name": validated_data.name,
                "description": validated_data.description,
                "admin": validated_data.admin,
                "creation_time": datetime.now(
                    timezone.utc
                ).isoformat(),
                "members": [validated_data.admin]
            }

        return json.dumps({"id": team_id})

    # 2. List all teams
    def list_teams(self) -> str:

        data = self.storage.read()

        teams = [
            self._format_team(team)
            for team in data["teams"].values()
        ]

        return json.dumps(teams)

    # 3. Describe team
    def describe_team(self, request: str) -> str:

        validated_data = TeamIdSchema.model_validate_json(
            request
        )

        data = self.storage.read()

        team = data["teams"].get(validated_data.id)

        if team is None:
            raise NotFoundError("Team not found")

        return json.dumps(self._format_team(team))

    # 4. Update team
    def update_team(self, request: str) -> str:

        validated_data = UpdateTeamSchema.model_validate_json(
            request
        )

        with self.storage.transaction() as data:

            teams = data["teams"]
            users = data["users"]

            team = teams.get(validated_data.id)

            if team is None:
                raise NotFoundError("Team not found")

            if validated_data.team.admin not in users:
                raise NotFoundError("Admin user not found")

            for team_id, existing_team in teams.items():

                if (
                    team_id != validated_data.id
                    and existing_team["name"]
                    == validated_data.team.name
                ):
                    raise ConflictError(
                        "Team name already exists"
                    )

            team["name"] = validated_data.team.name
            team["description"] = validated_data.team.description
            team["admin"] = validated_data.team.admin

            if team["admin"] not in team["members"]:
                team["members"].append(team["admin"])

        return json.dumps({})

    # 5. Add users to team
    def add_users_to_team(self, request: str) -> str:

        validated_data = TeamUsersSchema.model_validate_json(
            request
        )

        with self.storage.transaction() as data:

            team = data["teams"].get(validated_data.id)

            if team is None:
                raise NotFoundError("Team not found")

            for user_id in validated_data.users:

                if user_id not in data["users"]:
                    raise NotFoundError(
                        f"User {user_id} not found"
                    )

                if user_id not in team["members"]:
                    team["members"].append(user_id)

        return json.dumps({})

    # 6. Remove users from team
    def remove_users_from_team(self, request: str) -> str:

        validated_data = TeamUsersSchema.model_validate_json(
            request
        )

        with self.storage.transaction() as data:

            team = data["teams"].get(validated_data.id)

            if team is None:
                raise NotFoundError("Team not found")

            for user_id in validated_data.users:

                if user_id not in data["users"]:
                    raise NotFoundError(
                        f"User {user_id} not found"
                    )

                if user_id == team["admin"]:
                    raise ValidationError(
                        "Cannot remove the team admin"
                    )

                if user_id in team["members"]:
                    team["members"].remove(user_id)

        return json.dumps({})

    # 7. List users of a team
    def list_team_users(self, request: str) -> str:

        validated_data = TeamIdSchema.model_validate_json(
            request
        )

        data = self.storage.read()

        team = data["teams"].get(validated_data.id)

        if team is None:
            raise NotFoundError("Team not found")

        result = []

        for user_id in team["members"]:

            user = data["users"][user_id]

            result.append({
                "id": user_id,
                "name": user["name"],
                "display_name": user["display_name"]
            })

        return json.dumps(result)
