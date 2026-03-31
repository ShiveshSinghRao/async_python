import asyncio
import random


async def fetch_service(name, delay, fail=False):
    """Simulate an external service call."""
    print(f"  [{name}] calling... ({delay:.1f}s)")
    await asyncio.sleep(delay)
    if fail:
        raise ConnectionError(f"{name} is down!")
    print(f"  [{name}] responded")
    return {"service": name, "data": f"{name}_payload"}


async def log_request(request_id):
    """Background logging — fire and forget."""
    await asyncio.sleep(0.5)
    print(f"  [logger] request {request_id} logged to analytics")


async def handle_request(request_id):
    print(f"\n{'=' * 50}")
    print(f"  Handling request #{request_id}")
    print(f"{'=' * 50}")

    # ── STEP 1: create_task for background work ──
    # Fire off logging — we don't need to wait for it
    log_task = asyncio.create_task(log_request(request_id), name="logger")

    # ── STEP 2: wait_for on a slow/unreliable service ──
    # Auth service has a strict 1.5s SLA
    print("\n  [Phase 1] Authenticating (1.5s timeout)...")
    try:
        auth = await asyncio.wait_for(
            fetch_service("auth", random.uniform(0.5, 2.5)),
            timeout=1.5,
        )
        print(f"  Auth OK: {auth}")
    except asyncio.TimeoutError:
        print("  Auth timed out! Using cached token instead.")
        auth = {"service": "auth", "data": "cached_token"}

    # ── STEP 3: gather for parallel fetches ──
    # Fetch user data from 3 services concurrently, need ALL results
    print("\n  [Phase 2] Fetching data from 3 services in parallel...")
    results = await asyncio.gather(
        fetch_service("profile", random.uniform(0.5, 1.5)),
        fetch_service("orders", random.uniform(0.5, 1.5)),
        fetch_service("recommendations", random.uniform(0.5, 1.5)),
        return_exceptions=True,
    )

    for r in results:
        if isinstance(r, Exception):
            print(f"  ⚠ Service error: {r}")
        else:
            print(f"  Received: {r}")

    # ── STEP 4: wait with FIRST_COMPLETED for redundant calls ──
    # Hit 3 CDN mirrors, use the fastest response, cancel the rest
    print("\n  [Phase 3] Racing 3 CDN mirrors (first wins)...")
    cdn_tasks = {
        asyncio.create_task(
            fetch_service(f"cdn-{i}", random.uniform(0.3, 2.0)), name=f"cdn-{i}"
        )
        for i in range(3)
    }

    done, pending = await asyncio.wait(cdn_tasks, return_when=asyncio.FIRST_COMPLETED)
    winner = done.pop()
    print(f"  Winner: {winner.get_name()} → {winner.result()}")

    # Cancel the slower mirrors — we don't need them
    for t in pending:
        t.cancel()
        print(f"  Cancelled: {t.get_name()}")

    # ── Make sure our background log task finished ──
    await log_task
    print(f"\n  Request #{request_id} complete!\n")


async def main():
    await handle_request(42)


asyncio.run(main())


"""
How the 4 primitives work together here:

  create_task  → Background logging: fire-and-forget, don't block the
                 main request flow. We await it at the end to be clean.

  wait_for     → Auth service: must respond within 1.5s or we fall back
                 to a cached token. Hard deadline on one critical call.

  gather       → Profile + Orders + Recommendations: we need data from
                 all three, so gather runs them in parallel and gives us
                 a clean list. return_exceptions=True ensures one failure
                 doesn't kill the others.

  wait         → CDN mirrors: redundant calls where we only need the
    (FIRST_     fastest. wait(FIRST_COMPLETED) gives us the winner,
    COMPLETED)   then we cancel the rest to save resources.

This is the real-world pattern:
  1. Fire background work          → create_task
  2. Call unreliable service       → wait_for (timeout + fallback)
  3. Fetch N things, need all      → gather (parallel, ordered results)
  4. Race N things, need fastest   → wait (first wins, cancel rest)
"""


"""
CDN stands for Content Delivery Network. 
It's a network of geographically distributed servers that cache and deliver content
(images, videos, CSS, JS, HTML) to users from the server closest to them.
How it works:
Your origin server is in, say, Mumbai.
A user in New York requests an image.
Without CDN: request travels all the way to Mumbai → slow.
With CDN: the image is cached on a CDN server in New York → fast.
"""
