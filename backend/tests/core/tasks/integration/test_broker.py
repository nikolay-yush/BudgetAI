from app.core.tasks.broker import broker


@broker.task
async def sample_task(message: str) -> str:
    """Test task execution through Redis broker."""

    return message


async def test_task_execution(taskiq_worker):
    message = "Hello from BudgetAI!"

    task = await sample_task.kiq(message)
    result = await task.wait_result(timeout=15)

    assert result.is_err is False
    assert result.return_value == message