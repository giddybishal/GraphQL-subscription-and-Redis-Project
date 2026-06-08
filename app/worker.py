import asyncio
import datetime

from app.redis_client import redis_client

from .data import MOVIES
from .models import (
    TaskStatus
)
from .task_repository import (
    save_task,
    get_task
)

# Helper function
def find_movie(movie_title: str):

    for movie in MOVIES:
        if movie["title"].lower() == movie_title.lower():
            return movie

    return None

# Worker function
async def process_recommendation_task(
    task_id: str
):

    task = await get_task(task_id)

    if not task:
        return
    
    await asyncio.sleep(20)

    task.status = TaskStatus.PROCESSING

    await save_task(task)

    await redis_client.publish(
        "task_updates",
        task.model_dump_json()
    )

    print(f"{datetime.datetime.now()}: {task_id} processing")

    await asyncio.sleep(30)

    movie = find_movie(task.movie_title)

    if not movie:

        task.status = TaskStatus.FAILED

        await save_task(task)

        await redis_client.publish(
            "task_updates",
            task.model_dump_json()
        )

        return

    task.result = movie["recommendations"]

    task.status = TaskStatus.COMPLETED

    await save_task(task)

    await redis_client.publish(
        "task_updates",
        task.model_dump_json()
    )

    print(f"{datetime.datetime.now()}: {task_id} completed")