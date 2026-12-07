"""Session-scoped chat adapters. No shared credential cache or mutable client."""
from dataclasses import dataclass, field
import time
import os
import requests
from src.providers import PROVIDERS
from src.config import LLM_TIMEOUT_SECONDS
from src.accounting import usage_record

class ProviderError(RuntimeError):
    pass

class TemporaryProviderError(ProviderError):
    pass

@dataclass(frozen=True)
class Connection:
    provider: str
    model: str
    key: str = field(repr=False)
    usage: list = field(default_factory=list, repr=False, compare=False)

    def chat(self, messages, temperature=0.1):
        spec = PROVIDERS[self.provider]
        headers = {}
        if self.provider == "Anthropic (Claude)":
            headers.update({"x-api-key": self.key, "anthropic-version":"2023-06-01"})
            body = {"model":self.model,"max_tokens":2048,"messages":[m for m in messages if m["role"]!="system"]}
            system = "\n".join(m["content"] for m in messages if m["role"]=="system")
            if system: body["system"]=system
        else:
            headers["Authorization"]="Bearer "+self.key
            body={"model":self.model,"messages":messages,"stream":False}
            if self.provider == "NVIDIA NIM (Nemotron)":
                if self.model == "nvidia/nemotron-3-nano-omni-30b-a3b-reasoning":
                    body["max_tokens"]=2048
                else:
                    body.update(max_tokens=1024, temperature=temperature,chat_template_kwargs={"enable_thinking":False})
            elif self.provider == "OpenAI (GPT)":
                body["max_completion_tokens"]=2048
            else:
                body["max_tokens"]=2048
        started=time.perf_counter()
        try:
            response=requests.post(spec.endpoint,headers=headers,json=body,timeout=(10,LLM_TIMEOUT_SECONDS),allow_redirects=False)
            if response.status_code != 200:
                hint={401:"Check your API key.",403:"Check model access and permissions.",429:"Quota or rate limit reached.",402:"Check billing or credit.",400:"Check the model ID and request support.",404:"This model may not be available."}.get(response.status_code,"Try again later.")
                error_type = TemporaryProviderError if response.status_code in {429,500,502,503,504} else ProviderError
                raise error_type(f"{self.provider} returned HTTP {response.status_code}. {hint}")
            data=response.json()
            self.usage.append(usage_record(self.provider,self.model,data,time.perf_counter()-started))
            if self.provider=="Anthropic (Claude)":
                answer="\n".join(b["text"] for b in data["content"] if b["type"]=="text")
            else:
                answer=data["choices"][0]["message"]["content"]
            if not isinstance(answer,str) or not answer.strip(): raise ValueError()
            return answer.strip()
        except requests.RequestException:
            raise TemporaryProviderError("Could not reach the provider. Check connectivity and try again.") from None
        except (KeyError,IndexError,ValueError,TypeError):
            raise ProviderError("The provider did not return a usable text response.") from None

def chat(messages,temperature=0.1,model=None):
    # Trusted, local CLI/API only. The public Streamlit UI injects its own client.
    key=os.getenv("NVIDIA_API_KEY")
    if not key: raise ProviderError("Set NVIDIA_API_KEY to use the local CLI/API.")
    name="NVIDIA NIM (Nemotron)"
    client=Connection(name,model or os.getenv("NVIDIA_MODEL") or PROVIDERS[name].model,key)
    for attempt in range(3):
        try:
            return client.chat(messages,temperature)
        except TemporaryProviderError:
            if attempt==2: raise
            time.sleep(2**attempt)
