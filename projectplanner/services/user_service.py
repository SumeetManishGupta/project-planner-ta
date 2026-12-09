import json

from uuid import uuid4
from datetime import datetime, timezone

from django.conf import settings

from user_base import UserBase
from projectplanner.storage.json_storage import JSONStorage
from projectplanner.schemas.user_schema import (CreateUserSchema, UserIdSchema, UpdateUserSchema, ) 
from projectplanner.exceptions import (ConflictError, NotFoundError, ValidationError, )

class UserService(UserBase):

    def __init__(self, storage: JSONStorage | None = None):
        self.storage = (
            storage if storage is not None
            else JSONStorage(settings.DATA_DIR / "data.json")
        )

    def create_user(self, request: str) -> str:
        validated_data = CreateUserSchema.model_validate_json(request)

        # print(validated_data.name, validated_data.display_name)

        with self.storage.transaction() as data:
            users = data["users"]

            for user in users.values():
                if user["name"] == validated_data.name:
                    raise ConflictError("Username already exits")

            user_id  = str(uuid4())
            creation_time = datetime.now(timezone.utc).isoformat()

            users[user_id] = {
                "name": validated_data.name,
                "display_name": validated_data.display_name,
                "creation_time": creation_time
            }

        return json.dumps({"id": user_id})

    def list_users(self) -> str:
        data = self.storage.read()

        users = list(data["users"].values())

        return json.dumps(users)

    def list_users(self) -> str:
        data = self.storage.read()

        users = list(data["users"].values())

        return json.dumps(users)

    def describe_user(self, request: str) -> str:
        validated_data = UserIdSchema.model_validate_json(
            request
        )

        data = self.storage.read()

        user = data["users"].get(validated_data.id)

        if user is None:
            raise NotFoundError("User not found")

        return json.dumps({
            "name": user["name"],
            "description": "",
            "creation_time": user["creation_time"]
        })

    
    def update_user(self, request: str) -> str:

        validated_data = UpdateUserSchema.model_validate_json(
            request
        )

        with self.storage.transaction() as data:

            user = data["users"].get(validated_data.id)

            if user is None:
                raise NotFoundError("User not found")

            if user["name"] != validated_data.user.name:
                raise ValidationError("Username cannot be updated")

            user["display_name"] = validated_data.user.display_name

        return json.dumps({})

    def get_user_teams(self, request: str) -> str:

        validated_data = UserIdSchema.model_validate_json(request)

        data = self.storage.read()

        if validated_data.id not in data["users"]:
            raise NotFoundError("User not found")

        result = []

        for team in data["teams"].values():

            if validated_data.id in team["members"]:

                result.append({
                    "name": team["name"],
                    "description": team["description"],
                    "creation_time": team["creation_time"]
                })

        return json.dumps(result)
