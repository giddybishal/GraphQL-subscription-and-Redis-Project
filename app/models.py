from enum import Enum
from pydantic import BaseModel
import strawberry

# GraphQL types
@strawberry.type
class Movie(BaseModel):
    title: str
    genre: str

@strawberry.type
class CreateTaskResponse:
    task_id: str
    status: str

@strawberry.type
class TaskResponse:
    task_id: str
    movie_title: str
    status: str
    result: list[str] | None = None

# Enum for task status
class TaskStatus(str, Enum):
    PENDING = "pending"
    PROCESSING = "processing"
    COMPLETED = "completed"
    FAILED = "failed"

# Pydantic models
class RecommendationTask(BaseModel):
    task_id: str
    movie_title: str
    status: TaskStatus
    result: list[str] | None = None