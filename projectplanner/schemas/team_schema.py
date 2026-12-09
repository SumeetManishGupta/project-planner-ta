
from pydantic import Field
from .base_schema import BaseSchema


class CreateTeamSchema(BaseSchema):
    name: str = Field(min_length=1, max_length=64)
    description: str = Field(max_length=128)
    admin: str = Field(min_length=1)


class TeamIdSchema(BaseSchema):
    id: str = Field(min_length=1)


class UpdateTeamSchema(TeamIdSchema):
    team: CreateTeamSchema


class TeamUsersSchema(TeamIdSchema):
    users: list[str] = Field(
        min_length=1,
        max_length=50
    )
