import asyncio
import random
import time


async def process_job(job):
    """Simulate processing a single job. Some are slow, some fail."""
    delay = random.uniform(0.2, 2.5)
    await asyncio.sleep(delay)

    if random.random() < 0.2:
        raise RuntimeError(f"Job {job['id']} crashed!")

    return {"job_id": job["id"], "result": f"processed in {delay:.1f}s"}


async def worker(name, queue, results, sem, job_timeout):
    """
    A long-lived worker that:
    - Pulls jobs from a queue
    - Limits concurrency via semaphore
    - Handles timeouts per job
    - Handles errors per job
    - Shuts down gracefully on cancellation
    """
    jobs_done = 0
    try:
        while True:
            job = (
                await queue.get()
            )  # this is the job queue (not a "worker ready" queue)
            try:
                async with sem:
                    print(f"  [{name}] processing job {job['id']}...")
                    result = await asyncio.wait_for(
                        process_job(job), timeout=job_timeout
                    )
                    results.append(result)
                    print(f"  [{name}] job {job['id']} OK: {result['result']}")

            except asyncio.TimeoutError:
                results.append({"job_id": job["id"], "result": "TIMEOUT"})
                print(f"  [{name}] job {job['id']} TIMED OUT")

            except RuntimeError as e:
                results.append({"job_id": job["id"], "result": f"ERROR: {e}"})
                print(f"  [{name}] job {job['id']} FAILED: {e}")

            finally:
                jobs_done += 1
                queue.task_done()

    except asyncio.CancelledError:
        print(f"  [{name}] shutting down. Completed {jobs_done} jobs.")
        raise


async def main():
    NUM_JOBS = 15
    NUM_WORKERS = 4
    MAX_CONCURRENT_EXTERNAL = 3
    JOB_TIMEOUT = 1.5

    print(f"=== Worker Pool ===")
    print(
        f"Jobs: {NUM_JOBS} | Workers: {NUM_WORKERS} | "
        f"Max concurrent: {MAX_CONCURRENT_EXTERNAL} | "
        f"Timeout: {JOB_TIMEOUT}s\n"
    )

    queue = asyncio.Queue()
    results = []
    sem = asyncio.Semaphore(MAX_CONCURRENT_EXTERNAL)

    start = time.time()

    # Spawn workers
    workers = [
        asyncio.create_task(
            worker(f"W-{i}", queue, results, sem, JOB_TIMEOUT),
            name=f"W-{i}",
        )
        for i in range(NUM_WORKERS)
    ]

    # Feed jobs into the queue
    for i in range(NUM_JOBS):
        await queue.put({"id": i, "payload": f"data-{i}"})
    print(f"All {NUM_JOBS} jobs queued.\n")

    # Wait for all jobs to be processed
    await queue.join()

    # Shut down workers
    for w in workers:
        w.cancel()
    await asyncio.gather(*workers, return_exceptions=True)

    elapsed = time.time() - start

    # Summary
    print(f"\n{'=' * 50}")
    print(f"  Completed in {elapsed:.1f}s")
    ok = sum(
        1
        for r in results
        if "ERROR" not in r["result"] and "TIMEOUT" not in r["result"]
    )
    errors = sum(1 for r in results if "ERROR" in r["result"])
    timeouts = sum(1 for r in results if "TIMEOUT" in r["result"])
    print(f"  OK: {ok} | Errors: {errors} | Timeouts: {timeouts}")
    print(f"  Total: {len(results)}/{NUM_JOBS} jobs accounted for")
    print(f"{'=' * 50}")


asyncio.run(main())
