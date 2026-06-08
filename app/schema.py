import uuid
import asyncio
import strawberry
import json

from typing import AsyncGenerator

from .models import (
    RecommendationTask,
    TaskStatus,
    CreateTaskResponse,
    Movie,
    TaskResponse
)

from .task_repository import save_task, get_task
from .data import MOVIES
from .worker import process_recommendation_task
from .redis_client import redis_client

@strawberry.type
class Query:

    @strawberry.field
    def movies(self) -> list[Movie]:

        return [
            Movie(
                title=movie["title"],
                genre=movie["genre"]
            )
            for movie in MOVIES
        ]

    @strawberry.field
    async def task(
        self,
        task_id: str
    ) -> TaskResponse | None:

        task = await get_task(task_id)

        if not task:
            return None

        return TaskResponse(
            task_id=task.task_id,
            movie_title=task.movie_title,
            status=task.status.value,
            result=task.result
        )

@strawberry.type
class Mutation:

    @strawberry.mutation
    async def create_recommendation_task(
        self,
        movie_title: str
    ) -> CreateTaskResponse:

        task = RecommendationTask(
            task_id=str(uuid.uuid4()),
            movie_title=movie_title,
            status=TaskStatus.PENDING
        )

        await save_task(task)

        asyncio.create_task(
            process_recommendation_task(
                task.task_id
            )
        )

        return CreateTaskResponse(
            task_id=task.task_id,
            status=task.status.value
        )

@strawberry.type
class Subscription:

    @strawberry.subscription
    async def task_status(
        self,
        task_id: str
    ) -> AsyncGenerator[TaskResponse, None]:

        pubsub = redis_client.pubsub()

        await pubsub.subscribe(
            "task_updates"
        )

        try:

            while True:

                message = await pubsub.get_message(
                    ignore_subscribe_messages=True
                )

                if not message:
                    await asyncio.sleep(0.1)
                    continue

                data = json.loads(
                    message["data"]
                )

                if data["task_id"] != task_id:
                    continue

                yield TaskResponse(
                    task_id=data["task_id"],
                    movie_title=data["movie_title"],
                    status=data["status"],
                    result=data.get("result")
                )

        finally:

            await pubsub.unsubscribe(
                "task_updates"
            )

schema = strawberry.Schema(query=Query, mutation=Mutation, subscription=Subscription)