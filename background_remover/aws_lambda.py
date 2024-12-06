from parent.aws_lambda_generic import aws_invoke_lambda


async def aws_remove_background(body_content):
    return await aws_invoke_lambda('aws-pixian', body_content)