from parent.aws_lambda_generic import aws_invoke_lambda


async def logo_aws(body_content):
    return await aws_invoke_lambda('logo', body_content)