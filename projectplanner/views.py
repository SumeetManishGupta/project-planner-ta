# Controllers
import json

from django.http import JsonResponse
from django.views.decorators.http import require_GET, require_POST


from projectplanner.exceptions import (
    ValidationError,
    NotFoundError,
    ConflictError
)

from pydantic import ValidationError as PydanticValidationError

from projectplanner.services.user_service import UserService
from projectplanner.services.team_service import TeamService
from projectplanner.services.board_service import BoardService

user_service = UserService()
team_service = TeamService()
board_service = BoardService()

def service_response(response: str, status: int = 200):
    return JsonResponse(
        json.loads(response),
        safe=False,
        status=status
    )

@require_GET
def health_check(request):
    return JsonResponse({
        "status": "ok",
        "message": "Project Planner API is running"
    })


# ==========================
# USER MANAGEMENT
# ==========================

@require_POST
def create_user(request):

    try:
        response = user_service.create_user(
            request.body.decode("utf-8")
        )

        return service_response(response, status=201)

    except (PydanticValidationError, ValidationError, UnicodeDecodeError) as error:
        return JsonResponse({"error": str(error)}, status=400)

    except ConflictError as error:
        return JsonResponse({"error": str(error)}, status=409)


@require_GET
def list_users(request):

    response = user_service.list_users()

    return service_response(response)


@require_POST
def describe_user(request):

    try:
        response = user_service.describe_user(
            request.body.decode("utf-8")
        )

        return service_response(response)

    except (PydanticValidationError, ValidationError, UnicodeDecodeError) as error:
        return JsonResponse({"error": str(error)}, status=400)

    except NotFoundError as error:
        return JsonResponse({"error": str(error)}, status=404)


@require_POST
def update_user(request):

    try:
        response = user_service.update_user(
            request.body.decode("utf-8")
        )

        return service_response(response)

    except (PydanticValidationError, ValidationError, UnicodeDecodeError) as error:
        return JsonResponse({"error": str(error)}, status=400)

    except NotFoundError as error:
        return JsonResponse({"error": str(error)}, status=404)


@require_POST
def get_user_teams(request):

    try:
        response = user_service.get_user_teams(
            request.body.decode("utf-8")
        )

        return service_response(response)

    except (PydanticValidationError, ValidationError, UnicodeDecodeError) as error:
        return JsonResponse({"error": str(error)}, status=400)

    except NotFoundError as error:
        return JsonResponse({"error": str(error)}, status=404)


# ==========================
# TEAM MANAGEMENT
# ==========================

@require_POST
def create_team(request):

    try:
        response = team_service.create_team(
            request.body.decode("utf-8")
        )

        return service_response(response, status=201)

    except (PydanticValidationError, ValidationError, UnicodeDecodeError) as error:
        return JsonResponse({"error": str(error)}, status=400)

    except NotFoundError as error:
        return JsonResponse({"error": str(error)}, status=404)

    except ConflictError as error:
        return JsonResponse({"error": str(error)}, status=409)


@require_GET
def list_teams(request):

    response = team_service.list_teams()

    return service_response(response)


@require_POST
def describe_team(request):

    try:
        response = team_service.describe_team(
            request.body.decode("utf-8")
        )

        return service_response(response)

    except (PydanticValidationError, ValidationError, UnicodeDecodeError) as error:
        return JsonResponse({"error": str(error)}, status=400)

    except NotFoundError as error:
        return JsonResponse({"error": str(error)}, status=404)


@require_POST
def update_team(request):

    try:
        response = team_service.update_team(
            request.body.decode("utf-8")
        )

        return service_response(response)

    except (PydanticValidationError, ValidationError, UnicodeDecodeError) as error:
        return JsonResponse({"error": str(error)}, status=400)

    except NotFoundError as error:
        return JsonResponse({"error": str(error)}, status=404)

    except ConflictError as error:
        return JsonResponse({"error": str(error)}, status=409)


@require_POST
def add_users_to_team(request):

    try:
        response = team_service.add_users_to_team(
            request.body.decode("utf-8")
        )

        return service_response(response)

    except (PydanticValidationError, ValidationError, UnicodeDecodeError) as error:
        return JsonResponse({"error": str(error)}, status=400)

    except NotFoundError as error:
        return JsonResponse({"error": str(error)}, status=404)


@require_POST
def remove_users_from_team(request):

    try:
        response = team_service.remove_users_from_team(
            request.body.decode("utf-8")
        )

        return service_response(response)

    except (PydanticValidationError, ValidationError, UnicodeDecodeError) as error:
        return JsonResponse({"error": str(error)}, status=400)

    except NotFoundError as error:
        return JsonResponse({"error": str(error)}, status=404)


@require_POST
def list_team_users(request):

    try:
        response = team_service.list_team_users(
            request.body.decode("utf-8")
        )

        return service_response(response)

    except (PydanticValidationError, ValidationError, UnicodeDecodeError) as error:
        return JsonResponse({"error": str(error)}, status=400)

    except NotFoundError as error:
        return JsonResponse({"error": str(error)}, status=404)


# ==========================
# BOARD MANAGEMENT
# ==========================

@require_POST
def create_board(request):

    try:
        response = board_service.create_board(
            request.body.decode("utf-8")
        )

        return service_response(response, status=201)

    except (PydanticValidationError, ValidationError, UnicodeDecodeError) as error:
        return JsonResponse({"error": str(error)}, status=400)

    except NotFoundError as error:
        return JsonResponse({"error": str(error)}, status=404)

    except ConflictError as error:
        return JsonResponse({"error": str(error)}, status=409)


@require_POST
def close_board(request):

    try:
        response = board_service.close_board(
            request.body.decode("utf-8")
        )

        return service_response(response)

    except (PydanticValidationError, ValidationError, UnicodeDecodeError) as error:
        return JsonResponse({"error": str(error)}, status=400)

    except NotFoundError as error:
        return JsonResponse({"error": str(error)}, status=404)

    except ConflictError as error:
        return JsonResponse({"error": str(error)}, status=409)


@require_POST
def list_boards(request):

    try:
        response = board_service.list_boards(
            request.body.decode("utf-8")
        )

        return service_response(response)

    except (PydanticValidationError, ValidationError, UnicodeDecodeError) as error:
        return JsonResponse({"error": str(error)}, status=400)

    except NotFoundError as error:
        return JsonResponse({"error": str(error)}, status=404)


@require_POST
def export_board(request):

    try:
        response = board_service.export_board(
            request.body.decode("utf-8")
        )

        return service_response(response)

    except (PydanticValidationError, ValidationError, UnicodeDecodeError) as error:
        return JsonResponse({"error": str(error)}, status=400)

    except NotFoundError as error:
        return JsonResponse({"error": str(error)}, status=404)

# ==========================
# TASK MANAGEMENT
# ==========================

@require_POST
def add_task(request):

    try:
        response = board_service.add_task(
            request.body.decode("utf-8")
        )

        return service_response(response, status=201)

    except (PydanticValidationError, ValidationError, UnicodeDecodeError) as error:
        return JsonResponse({"error": str(error)}, status=400)

    except NotFoundError as error:
        return JsonResponse({"error": str(error)}, status=404)

    except ConflictError as error:
        return JsonResponse({"error": str(error)}, status=409)


@require_POST
def update_task_status(request):

    try:
        response = board_service.update_task_status(
            request.body.decode("utf-8")
        )

        return service_response(response)

    except (PydanticValidationError, ValidationError, UnicodeDecodeError) as error:
        return JsonResponse({"error": str(error)}, status=400)

    except NotFoundError as error:
        return JsonResponse({"error": str(error)}, status=404)