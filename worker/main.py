"""Camunda 8 Python job worker.

Handles the `completePayment` service task of the SamplePayment process and
(optionally) auto-deploys the BPMN model on startup so the process is ready to
run as soon as the worker connects.

Built on pyzeebe (async, grpc.aio) against a self-managed Zeebe gateway.
"""

import asyncio
import logging
import os
from pathlib import Path

from pyzeebe import ZeebeClient, ZeebeWorker, create_insecure_channel

from auth import create_basic_auth_channel

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("payment-worker")


def _strip_scheme(address: str) -> str:
    # grpc targets are host:port; drop any http(s):// a user may have set.
    return address.split("://", 1)[-1]


# Gateway address as host:port (no scheme). Override via env in k8s.
ZEEBE_ADDRESS = _strip_scheme(
    os.getenv("ZEEBE_ADDRESS", "localhost:26500")
)

# Basic auth (Camunda 8.8 Identity). Defaults to the demo user.
BASIC_AUTH_USERNAME = os.getenv("CAMUNDA_BASIC_AUTH_USERNAME", "demo")
BASIC_AUTH_PASSWORD = os.getenv("CAMUNDA_BASIC_AUTH_PASSWORD", "demo")
# Set AUTH=none to fall back to an unauthenticated channel.
AUTH = os.getenv("AUTH", "basic").lower()

# BPMN to auto-deploy on startup; disable with AUTO_DEPLOY=false.
AUTO_DEPLOY = os.getenv("AUTO_DEPLOY", "true").lower() in ("1", "true", "yes")
BPMN_PATH = Path(__file__).parent / "resources" / "SamplePayment.bpmn"


def create_channel():
    if AUTH == "basic":
        logger.info("Using basic auth as user %r", BASIC_AUTH_USERNAME)
        return create_basic_auth_channel(ZEEBE_ADDRESS, BASIC_AUTH_USERNAME, BASIC_AUTH_PASSWORD)
    logger.info("Using unauthenticated channel")
    return create_insecure_channel(grpc_address=ZEEBE_ADDRESS)

def read_flag():
    if not Path("/flags/slow_worker").exists():
        logger.warning("Flag file /flags/slow_worker does not exist; defaulting to false")
        return False
    with open("/flags/slow_worker", "r") as f:
        return f.read().strip().lower() in ("1", "true", "yes")

def build_worker(channel) -> ZeebeWorker:
    worker = ZeebeWorker(channel)

    @worker.task(task_type="completePayment")
    async def complete_payment() -> dict:
        n = 1e8
        if read_flag():
            sieve = [True] * int(n)
            sieve[0] = sieve[1] = False
            for i in range(2, int(n**0.5) + 1):
                if sieve[i]:
                    for j in range(i * i, int(n), i):
                        sieve[j] = False
            logger.info("found %d primes up to %d", sum(sieve), n)
        #find primes up to n using Sieve of Eratosthenes
        logger.info("Completing payment for job")
        return {"paymentStatus": "ok"}

    return worker


async def main() -> None:
    channel = create_channel()

    if AUTO_DEPLOY:
        client = ZeebeClient(channel)
        response = await client.deploy_resource(BPMN_PATH)
        for deployment in response.deployments:
            logger.info("Deployed: %s", deployment)

    worker = build_worker(channel)
    logger.info("Worker connected to %s, polling for `completePayment` jobs", ZEEBE_ADDRESS)
    await worker.work()


if __name__ == "__main__":
    asyncio.run(main())
