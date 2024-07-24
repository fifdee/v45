import json
import os

import requests
from django.conf import settings
from openai import OpenAI

tasks = {
            "svg_pattern": "You are responsible for brainstorming ideas for digital seamless patterns. Suggest two, comma-separated nouns in singular form that together create a common theme (for example: 'flower,butterfly' or 'plane,cloud'. Design should be suitable for tumbler wraps, phone cases, digital paper, pillows, etc."
        }


class GPTIdea:
    def __init__(self, temperature=1):
        self.client = OpenAI(api_key=settings.OPENAI_API_KEY)
        self.model = "gpt-4o"
        self.temperature = temperature

    def generate_idea(self, input_task):
        while True:
            response = self.client.chat.completions.create(
                model=self.model,
                messages=[
                    {
                        "role": "system",
                        "content": input_task
                    },
                ],
                temperature=self.temperature,
            )
            content = response.choices[0].message.content

            split_content = content.split(',')
            if len(split_content) == 2:
                split_content = [x.strip().lower() for x in split_content]
                split_content.sort()
                content = ', '.join(split_content)
                print('idea:', content)
                break
            else:
                print('repeating, wrong tags count')

        return content


class Icons:
    def __init__(self, target_app, idea):
        self.idea = idea
        self.target_app = target_app
        self.responses = []

        self.parse_idea()

    def parse_idea(self):
        if self.target_app == 'svg_pattern':
            for word in self.idea.split(','):
                self.get_svg_icons(word)

    def get_svg_icons(self, word):
        # try:
        #     # SVGREPO API
        #     print('fetching from SVG repo')
        #     url = f'https://api.svgrepo.com/search/?term={word}&limit=50'
        #     response = requests.get(url)
        #     icons = [icon for icon in response.json()['icons']]
        #     icon_urls = [f'https://www.svgrepo.com/show/{icon["id"]}/{icon["slug"]}.svg' for icon in icons]
        #     #############
        # except Exception as e:
        #     print(f'Error fetching from SVG repo: {e}')
        #     icon_urls = []
        #
        # if len(icon_urls) > 0:
        #     self.responses.append(icon_urls)
        #     return

        # ICONIFY API
        print('fetching from Iconify API')
        url = f'https://api.iconify.design/search?query={word}&limit=50'
        response = requests.get(url)
        icons = [icon for icon in response.json()['icons']]
        icon_urls = [f'https://api.iconify.design/{icon.split(":")[0]}/{icon.split(":")[1]}.svg' for icon in icons]
        #############

        self.responses.append(icon_urls)