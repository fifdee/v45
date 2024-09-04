from django.conf import settings


def count_size_in_queue_paid_storage(user_id):
    s3_bucket = settings.AWS_STORAGE_PAID_BUCKET_NAME
    s3_prefix = f"{user_id}/"

    queue_elements_size = 0

    # Create a synchronous S3 client using boto3
    s3_client = settings.S3_CLIENT

    # Create a paginator
    paginator = s3_client.get_paginator("list_objects_v2")

    # Iterate over pages synchronously
    for result in paginator.paginate(Bucket=s3_bucket, Prefix=s3_prefix):
        # Process each object in the current page
        for content in result.get("Contents", []):
            if not content["Key"].endswith(".zip"):
                queue_elements_size += content["Size"]

    # Convert the total size to megabytes
    queue_elements_size = int(queue_elements_size / 1024 / 1024)

    return queue_elements_size
