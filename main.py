from pathlib import Path

from application.task_service import TaskService
from infrastructure.json_repository import JsonTaskRepository
from presentation.console import ConsoleApp


def main() -> None:
    # Composition root: здесь связываем слои друг с другом.
    repository = JsonTaskRepository(Path(__file__).parent / "tasks.json")
    service = TaskService(repository)
    app = ConsoleApp(service)
    app.run()


if __name__ == "__main__":
    main()
