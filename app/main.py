"""In-memory task API for the Jenkins mastery lab.

The store lives in the process. Restarting the process discards every task.
That is deliberate: the lab does not need a database.
"""

from fastapi import FastAPI, HTTPException, status
from pydantic import BaseModel, Field, field_validator

from app import __version__

app = FastAPI(title="TaskFlow", version=__version__)


class TaskCreate(BaseModel):
    title: str = Field(min_length=1, max_length=120)
    done: bool = False

    @field_validator("title")
    @classmethod
    def title_must_contain_text(cls, value: str) -> str:
        stripped = value.strip()
        if not stripped:
            raise ValueError("title must not be blank")
        return stripped


class Task(TaskCreate):
    id: int


class TaskStore:
    """Process-local tasks. Tests call reset() so ids stay deterministic."""

    def __init__(self) -> None:
        self._tasks: dict[int, Task] = {}
        self._next_id = 1

    def reset(self) -> None:
        self._tasks = {}
        self._next_id = 1

    def list_tasks(self) -> list[Task]:
        return [self._tasks[task_id] for task_id in sorted(self._tasks)]

    def create(self, payload: TaskCreate) -> Task:
        task = Task(id=self._next_id, title=payload.title, done=payload.done)
        self._tasks[task.id] = task
        self._next_id += 1
        return task

    def get(self, task_id: int) -> Task:
        task = self._tasks.get(task_id)
        if task is None:
            raise KeyError(task_id)
        return task

    def delete(self, task_id: int) -> None:
        if task_id not in self._tasks:
            raise KeyError(task_id)
        del self._tasks[task_id]


store = TaskStore()
app.state.store = store


def reset_store() -> None:
    store.reset()


def _missing(task_id: int) -> HTTPException:
    return HTTPException(
        status_code=status.HTTP_404_NOT_FOUND,
        detail=f"Task {task_id} not found",
    )


@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok", "service": "taskflow", "version": __version__}


@app.get("/tasks", response_model=list[Task])
def list_tasks() -> list[Task]:
    return store.list_tasks()


@app.post("/tasks", response_model=Task, status_code=status.HTTP_201_CREATED)
def create_task(payload: TaskCreate) -> Task:
    return store.create(payload)


@app.get("/tasks/{task_id}", response_model=Task)
def get_task(task_id: int) -> Task:
    try:
        return store.get(task_id)
    except KeyError:
        raise _missing(task_id) from None


@app.delete("/tasks/{task_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_task(task_id: int) -> None:
    try:
        store.delete(task_id)
    except KeyError:
        raise _missing(task_id) from None
