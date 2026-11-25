from __future__ import annotations

import asyncio
import logging
import random
from dataclasses import dataclass
from typing import Any

import httpx

LOGGER = logging.getLogger(__name__)
BASE_URL = "https://jsonplaceholder.typicode.com"
ENDPOINTS = {"posts": "/posts", "users": "/users", "comments": "/comments"}


@dataclass
class CollectionResult:
    data: dict[str, list[dict[str, Any]]]
    errors: dict[str, str]
    elapsed_seconds: float


async def fetch_endpoint(
    client: httpx.AsyncClient,
    name: str,
    path: str,
    semaphore: asyncio.Semaphore,
    retries: int,
) -> list[dict[str, Any]]:
    """Fetch one endpoint, retrying only transient failures."""
    for attempt in range(retries + 1):
        try:
            async with semaphore:
                response = await client.get(path)
            response.raise_for_status()
            payload = response.json()
            if not isinstance(payload, list):
                raise ValueError(f"{name} endpoint returned a non-list payload")
            if not all(isinstance(item, dict) for item in payload):
                raise ValueError(f"{name} endpoint contains a non-object item")
            LOGGER.info("Fetched %s records from %s", len(payload), name)
            return payload
        except (httpx.TimeoutException, httpx.NetworkError, httpx.RemoteProtocolError) as exc:
            retryable = True
            error = exc
        except httpx.HTTPStatusError as exc:
            retryable = exc.response.status_code == 429 or exc.response.status_code >= 500
            error = exc
        except ValueError:
            raise

        if not retryable or attempt >= retries:
            raise error
        delay = min(2 ** attempt, 8) + random.uniform(0, 0.2)
        LOGGER.warning("%s failed (attempt %s/%s): %s; retrying in %.2fs",
                       name, attempt + 1, retries + 1, error, delay)
        await asyncio.sleep(delay)
    raise RuntimeError(f"Unreachable retry state for {name}")


async def collect_all(
    concurrency: int = 3,
    timeout: float = 10.0,
    retries: int = 3,
    limit: int | None = None,
) -> CollectionResult:
    import time
    started = time.perf_counter()
    semaphore = asyncio.Semaphore(concurrency)
    limits = httpx.Limits(max_connections=concurrency, max_keepalive_connections=concurrency)
    data: dict[str, list[dict[str, Any]]] = {}
    errors: dict[str, str] = {}

    async with httpx.AsyncClient(base_url=BASE_URL, timeout=timeout, limits=limits) as client:
        tasks = {
            name: asyncio.create_task(fetch_endpoint(client, name, path, semaphore, retries))
            for name, path in ENDPOINTS.items()
        }
        results = await asyncio.gather(*tasks.values(), return_exceptions=True)

    for name, result in zip(tasks, results):
        if isinstance(result, BaseException):
            errors[name] = f"{type(result).__name__}: {result}"
            LOGGER.exception("Collection failed for %s", name,
                             exc_info=(type(result), result, result.__traceback__))
        else:
            data[name] = result[:limit] if limit and name in {"posts", "comments"} else result

    return CollectionResult(data, errors, time.perf_counter() - started)
