import json
import time

from asgiref.sync import sync_to_async


@sync_to_async
def send_request_to_runpod(api_endpoint, api_secret, body_content):
    print('options: ', body_content['options'])

    import runpod
    runpod.api_key = api_secret
    endpoint = runpod.Endpoint(api_endpoint)

    run_request = endpoint.run(
        body_content
    )

    while run_request.status() in ["IN_QUEUE", "IN_PROGRESS"]:
        time.sleep(0.25)

    output = run_request.output()['body']

    return json.loads(output)
