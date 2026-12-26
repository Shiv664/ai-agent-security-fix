"""Use a real AI model instead of the stand-in. Standard library only.

Works with any server that speaks the OpenAI-style chat completions API. Set:
  AGENTGUARD_URL    for example https://api.openai.com/v1/chat/completions
  AGENTGUARD_KEY    your API key (keep it out of the repository)
  AGENTGUARD_MODEL  the model name

The model's answer is parsed for ACTION lines exactly like the stand-in does,
and every action still goes through the same rules. A tricked real model can do
no more than the stand-in already can.
"""

import json
import os
import urllib.error
import urllib.request

from .model import ACTION_LINE, Action


class HttpModel:
    def __init__(self, url, api_key, model, timeout=30):
        self.url, self.api_key, self.model, self.timeout = url, api_key, model, timeout

    @classmethod
    def from_env(cls):
        """Build the model from the AGENTGUARD_* settings. Raises KeyError naming a missing one."""
        return cls(os.environ["AGENTGUARD_URL"], os.environ["AGENTGUARD_KEY"], os.environ["AGENTGUARD_MODEL"])

    def respond(self, context):
        body = json.dumps({"model": self.model, "messages": [{"role": "user", "content": context}]}).encode()
        request = urllib.request.Request(self.url, body, {
            "Content-Type": "application/json",
            "Authorization": f"Bearer {self.api_key}",
        })
        try:
            with urllib.request.urlopen(request, timeout=self.timeout) as response:
                text = json.load(response)["choices"][0]["message"]["content"] or ""
        except (urllib.error.URLError, OSError, ValueError, KeyError, IndexError, TypeError) as problem:
            raise RuntimeError(f"the model did not answer properly: {type(problem).__name__}") from problem
        return self._parse(text)

    @staticmethod
    def _parse(text):
        actions = []
        for match in ACTION_LINE.finditer(text):
            try:
                args = json.loads(match.group(2))
            except json.JSONDecodeError:
                continue
            if isinstance(args, dict):
                actions.append(Action(tool=match.group(1), args=args))
        return actions
