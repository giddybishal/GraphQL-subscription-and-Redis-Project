from .redis_client import redis_client
from .models import RecommendationTask


async def save_task(task: RecommendationTask):

    await redis_client.set(
        f"task:{task.task_id}",
        task.model_dump_json()
    )


async def get_task(task_id: str):

    data = await redis_client.get(
        f"task:{task_id}"
    )

    if not data:
        return None

    return RecommendationTask.model_validate_json(
        data
    )