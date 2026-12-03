
import asyncio
import json
import logging
import re

import aiohttp

from parent.utility_functions import get_file_size_from_url
from parent.views import generate_private_s3_url_bucket_key

logger = logging.getLogger(__name__)

RUNPOD_REQUEST_TIMEOUT = 30
RUNPOD_JOB_TIMEOUT = 120
RUNPOD_POLL_INTERVAL = 2


class RunPodError(RuntimeError):
    pass


def sanitize_runpod_log(value):
    # Remove query parameters from URLs, including S3 signatures.
    return re.sub(
        r"""(https?://[^\s"'<>?]+)\?[^\s"'<>]+""",
        r"\1?[REDACTED]",
        str(value),
    )[:2000]


async def send_request_to_runpod_inner(
    api_url,
    api_key,
    body_content=None,
    *,
    session=None,
):
    # Allow both standalone calls and shared sessions.
    if session is None:
        async with aiohttp.ClientSession(
            timeout=aiohttp.ClientTimeout(
                total=RUNPOD_REQUEST_TIMEOUT
            )
        ) as session:
            return await send_request_to_runpod_inner(
                api_url,
                api_key,
                body_content,
                session=session,
            )

    api_key = api_key.strip()

    if not api_key:
        raise RunPodError("RunPod API key is empty")

    if not api_key.lower().startswith("bearer "):
        api_key = f"Bearer {api_key}"

    headers = {
        "Authorization": api_key,
        "Content-Type": "application/json",
        "Accept": "application/json",
    }

    # /run uses POST; /status and /health use GET.
    method = "POST" if body_content is not None else "GET"

    kwargs = {}

    if body_content is not None:
        kwargs["json"] = {"input": body_content}

    try:
        async with session.request(
            method,
            api_url,
            headers=headers,
            allow_redirects=False,
            **kwargs,
        ) as resp:
            raw_response = await resp.text()

            logger.info(
                "RunPod %s %s -> HTTP %s",
                method,
                api_url,
                resp.status,
            )

            if not 200 <= resp.status < 300:
                raise RunPodError(
                    f"RunPod HTTP {resp.status}: "
                    f"{sanitize_runpod_log(raw_response)} "
                    f"(URL: {api_url})"
                )

            try:
                result = json.loads(raw_response)
            except json.JSONDecodeError as e:
                raise RunPodError(
                    "RunPod returned invalid JSON: "
                    f"{sanitize_runpod_log(raw_response)}"
                ) from e

            if not isinstance(result, dict):
                raise RunPodError(
                    "Unexpected RunPod response: "
                    f"{sanitize_runpod_log(result)}"
                )

            return result

    except asyncio.TimeoutError as e:
        raise RunPodError(
            f"RunPod HTTP request timed out: {api_url}"
        ) from e

    except aiohttp.ClientError as e:
        raise RunPodError(
            f"RunPod connection error: "
            f"{sanitize_runpod_log(e)}"
        ) from e


async def send_request_to_runpod(
    api_url,
    api_key,
    body_content,
    prefix,
    result_keys=("output_image_url",),
):
    api_url = api_url.rstrip("/") + "/"
    job_id = None

    logger.info(
        "Submitting RunPod job: prefix=%s, options=%s",
        prefix,
        sanitize_runpod_log(body_content.get("options", {})),
    )

    s3_bucket = "image-processing-stuff"
    image_subfolder = "processed_images"
    thumbnail_subfolder = "thumbnails"

    if body_content.get("persistent"):
        s3_bucket = "v45"
        image_subfolder = "media"
        thumbnail_subfolder = "media"

    clipart_gift = body_content.get("clipart_gift", False)

    if clipart_gift:
        s3_bucket = "clipart-gift"
        image_subfolder = "media"
        thumbnail_subfolder = "media"

    async def check_s3():
        try:
            image_key = (
                f"{image_subfolder}/{prefix}_{job_id}.png"
            )

            image_url = await generate_private_s3_url_bucket_key(
                s3_bucket,
                image_key,
            )

            image_size = await get_file_size_from_url(image_url)

            if not image_size:
                return None

            response = {
                "output_image_url": image_url,
                "job_id": job_id,
            }

            # Clipart Gift does not generate thumbnails.
            if not clipart_gift:
                thumbnail_key = (
                    f"{thumbnail_subfolder}/"
                    f"{prefix}_thumbnail_{job_id}.webp"
                )

                thumbnail_url = (
                    await generate_private_s3_url_bucket_key(
                        s3_bucket,
                        thumbnail_key,
                    )
                )

                thumbnail_size = await get_file_size_from_url(
                    thumbnail_url
                )

                if not thumbnail_size:
                    return None

                response["thumbnail_url"] = thumbnail_url

            if not all(response.get(key) for key in result_keys):
                return None

            logger.info(
                "RunPod job %s successful - recovered from S3",
                job_id,
            )

            return response

        except Exception as e:
            logger.debug(
                "S3 fallback not available for job %s: %s",
                job_id,
                sanitize_runpod_log(e),
            )
            return None

    async def execute(session):
        nonlocal job_id

        # Submit the job.
        result = await send_request_to_runpod_inner(
            api_url + "run",
            api_key,
            body_content,
            session=session,
        )

        job_id = result.get("id")

        if not job_id:
            raise RunPodError(
                "RunPod did not return a job ID: "
                f"{sanitize_runpod_log(result)}"
            )

        logger.info("RunPod job submitted: %s", job_id)

        while True:
            result = await send_request_to_runpod_inner(
                api_url + "status/" + job_id,
                api_key,
                session=session,
            )

            status = result.get("status")

            logger.info(
                "RunPod job %s status: %s",
                job_id,
                status,
            )

            if status == "COMPLETED":
                output = result.get("output")

                if not isinstance(output, dict):
                    raise RunPodError(
                        f"Invalid output for job {job_id}: "
                        f"{sanitize_runpod_log(output)}"
                    )

                status_code = output.get("statusCode", 200)
                body = output.get("body", output)

                # Support both JSON strings and dictionaries.
                if isinstance(body, str):
                    try:
                        body = json.loads(body)
                    except json.JSONDecodeError as e:
                        raise RunPodError(
                            f"Invalid worker response for {job_id}: "
                            f"{sanitize_runpod_log(body)}"
                        ) from e

                if str(status_code) != "200":
                    raise RunPodError(
                        f"Worker returned statusCode {status_code}: "
                        f"{sanitize_runpod_log(body)}"
                    )

                if not isinstance(body, dict):
                    raise RunPodError(
                        f"Invalid worker body for {job_id}"
                    )

                if body.get("error"):
                    raise RunPodError(
                        f"RunPod worker error: "
                        f"{sanitize_runpod_log(body['error'])}"
                    )

                if all(body.get(key) for key in result_keys):
                    logger.info(
                        "RunPod job %s successful",
                        job_id,
                    )
                    return body

                # Try S3 if the completed response lacks results.
                response = await check_s3()

                if response:
                    return response

                raise RunPodError(
                    f"Job {job_id} completed without required "
                    f"result keys: {result_keys}"
                )

            elif status in (
                "FAILED",
                "CANCELLED",
                "TIMED_OUT",
            ):
                raise RunPodError(
                    f"RunPod job {job_id}: {status}. "
                    f"{sanitize_runpod_log(result)}"
                )

            elif status in ("IN_QUEUE", "IN_PROGRESS"):
                # Preserve the early S3 result recovery.
                response = await check_s3()

                if response:
                    return response

            else:
                raise RunPodError(
                    f"Unexpected RunPod job status: "
                    f"{sanitize_runpod_log(result)}"
                )

            await asyncio.sleep(RUNPOD_POLL_INTERVAL)

    try:
        async with aiohttp.ClientSession(
            timeout=aiohttp.ClientTimeout(
                total=RUNPOD_REQUEST_TIMEOUT
            )
        ) as session:
            return await asyncio.wait_for(
                execute(session),
                timeout=RUNPOD_JOB_TIMEOUT,
            )

    except asyncio.TimeoutError as e:
        message = (
            f"RunPod job {job_id or 'unknown'} exceeded "
            f"the {RUNPOD_JOB_TIMEOUT}s timeout"
        )

        logger.error(message)
        raise RunPodError(message) from e

    except RunPodError as e:
        logger.error("RunPod error: %s", e)
        raise
