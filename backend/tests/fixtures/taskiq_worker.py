import asyncio
from collections.abc import AsyncGenerator
from pathlib import Path

import pytest

from app.core.tasks.broker import broker


@pytest.fixture
async def taskiq_worker() -> AsyncGenerator[None, None]:
    """Start and stop a Taskiq worker for integration tests."""

    backend_dir = Path(__file__).resolve().parents[2]
    process = None
    output_task = None
    broker_started = False

    try:
        await broker.startup()
        broker_started = True

        process = await asyncio.create_subprocess_exec(
            "uv",
            "run",
            "taskiq",
            "worker",
            "app.core.tasks.worker:broker",
            "tests.core.tasks.integration.test_broker",
            "tests.features.notifications.integration.worker_tasks",
            "--workers",
            "1",
            "--max-async-tasks",
            "5",
            "--max-prefetch",
            "0",
            "--log-level",
            "WARNING",
            cwd=backend_dir,
            stdout=asyncio.subprocess.PIPE,
            stderr=asyncio.subprocess.STDOUT,
        )

        output_task = asyncio.create_task(process.communicate())

        await asyncio.sleep(1)

        if process.returncode is not None:
            output, _ = await output_task
            raise RuntimeError(
                f"Taskiq worker exited unexpectedly:\n"
                f"{output.decode(errors='replace')}"
            )

        yield

    finally:
        if process is not None:
            if process.returncode is None:
                process.terminate()

            try:
                await asyncio.wait_for(process.wait(), timeout=10)
            except TimeoutError:
                process.kill()
                await process.wait()

            if output_task is not None:
                await output_task

        if broker_started:
            await broker.shutdown()