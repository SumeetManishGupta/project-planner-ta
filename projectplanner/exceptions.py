class PlannerError(Exception):
    pass


class ValidationError(PlannerError):
    pass


class NotFoundError(PlannerError):
    pass


class ConflictError(PlannerError):
    pass