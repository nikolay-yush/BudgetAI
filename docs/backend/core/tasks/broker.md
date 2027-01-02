# Task Broker

## 🎯 Short overview

The Task Broker module provides infrastructure for executing background tasks asynchronously.

It allows the application to delegate time-consuming operations to independent workers without blocking HTTP request processing.

The module is based on Taskiq and Redis Streams.

## ⚙️ Technical overview

- **Data representation:**
  - `broker.py` — configures the Redis Stream Broker and result backend.
  - `registry.py` — explicitly imports task modules so that Taskiq can register available tasks.
  - `worker.py` — provides the production entry point for starting a worker with the registered tasks.
  - Redis — stores task messages and execution results.
  - Taskiq — manages task registration, publishing, execution and result retrieval.

- **Processing flow:**

  1. The application initializes the broker during its lifespan.
  2. A feature service publishes a task using the broker's `.kiq()` method.
  3. The broker places the task into the Redis Stream queue.
  4. A separately running Taskiq Worker consumes the task.
  5. The worker executes the registered task.
  6. The result backend stores the execution result for subsequent retrieval.

  **Task registration:**

  Feature task modules are explicitly imported through `registry.py`.

  The production worker must be started using:

  ```bash
  uv run taskiq worker app.core.tasks.worker:broker
  ```

  This ensures that the task registry is imported before the worker starts.

- **Result:**

  The application can publish background tasks independently of their execution. Workers process these tasks outside the API process.

## 📝 Notes

- The API process acts as a task producer and does not execute worker tasks itself.
- Workers run as separate processes and can be started, stopped and scaled independently.
- Redis configuration and the Taskiq Redis database index are managed through application settings.
- The broker is shared infrastructure; individual features register their own tasks.
- The API and worker must use compatible broker configuration.
- Test workers are started separately through pytest fixtures.

## 💡 Decisions

[2027-01-02] 🔴 Separate API and Worker processes

Background task execution must not depend on the API process. Workers run independently.

[2027-01-02] 🔴 Centralized task registration

Feature task modules are explicitly imported through `registry.py`. This avoids maintaining feature task imports in external startup commands or the Makefile.

[2027-01-02] 🟠 Redis Streams as the broker transport

Redis Streams is used as the message transport for background tasks.

[2027-01-02] 🟠 Dedicated worker entry point

The production worker starts through `app.core.tasks.worker:broker`, ensuring that all registered feature tasks are loaded.