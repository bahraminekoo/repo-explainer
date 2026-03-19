from abc import ABC, abstractmethod
from typing import Optional, Dict, Any, List
import os
import requests
import json
from langchain_ollama import ChatOllama
from langchain.schema import HumanMessage, SystemMessage


class LLMProvider(ABC):
    @abstractmethod
    def get_chat_model(self):
        pass
    
    @abstractmethod
    def get_embeddings(self):
        pass
    
    @abstractmethod
    def generate(self, prompt: str, system_prompt: Optional[str] = None) -> str:
        pass


class OllamaProvider(LLMProvider):
    def __init__(self, config: Dict[str, Any]):
        self.config = config
        self.model_name = config.get("model", "deepseek-coder")
        self.embedding_model = config.get("embedding_model", "nomic-embed-text")
        self.base_url = config.get("base_url", os.getenv("OLLAMA_HOST", "http://localhost:11434"))
        self.temperature = config.get("temperature", 0.1)
        self.max_tokens = config.get("max_tokens", 4096)
        
        self._chat_model = None
        self._embeddings = None
    
    def get_chat_model(self):
        if self._chat_model is None:
            self._chat_model = ChatOllama(
                model=self.model_name,
                base_url=self.base_url,
                temperature=self.temperature,
                num_predict=self.max_tokens,
            )
        return self._chat_model
    
    def get_embeddings(self):
        if self._embeddings is None:
            self._embeddings = self
        return self._embeddings
    
    def embed_documents(self, texts: List[str]) -> List[List[float]]:
        """Embed multiple documents using direct Ollama API"""
        embeddings = []
        for text in texts:
            embedding = self.embed_query(text)
            embeddings.append(embedding)
        return embeddings
    
    def embed_query(self, text: str) -> List[float]:
        """Embed a single query using direct Ollama API"""
        try:
            url = f"{self.base_url}/api/embeddings"
            payload = {
                "model": self.embedding_model,
                "prompt": text
            }
            
            response = requests.post(url, json=payload, timeout=30)
            
            # Check if response is successful
            if response.status_code != 200:
                error_msg = f"Ollama API returned {response.status_code}: {response.text}"
                raise Exception(error_msg)
            
            result = response.json()
            if "embedding" not in result:
                raise Exception(f"No embedding in response: {result}")
                
            return result["embedding"]
            
        except requests.exceptions.RequestException as e:
            raise Exception(f"Request failed: {e}")
        except Exception as e:
            raise Exception(f"Failed to get embedding: {e}")
    
    def generate(self, prompt: str, system_prompt: Optional[str] = None) -> str:
        messages = []
        if system_prompt:
            messages.append(SystemMessage(content=system_prompt))
        messages.append(HumanMessage(content=prompt))
        
        chat_model = self.get_chat_model()
        response = chat_model.invoke(messages)
        return response.content


class OpenAIProvider(LLMProvider):
    def __init__(self, config: Dict[str, Any]):
        self.config = config
        self.model_name = config.get("model", "gpt-4")
        self.api_key = os.getenv("OPENAI_API_KEY")
        self.temperature = config.get("temperature", 0.1)
        self.max_tokens = config.get("max_tokens", 4096)
        
        if not self.api_key:
            raise ValueError("OPENAI_API_KEY environment variable not set")
    
    def get_chat_model(self):
        from langchain_openai import ChatOpenAI
        return ChatOpenAI(
            model=self.model_name,
            temperature=self.temperature,
            max_tokens=self.max_tokens,
            api_key=self.api_key,
        )
    
    def get_embeddings(self):
        from langchain_openai import OpenAIEmbeddings
        return OpenAIEmbeddings(api_key=self.api_key)
    
    def generate(self, prompt: str, system_prompt: Optional[str] = None) -> str:
        from langchain.schema import HumanMessage, SystemMessage
        messages = []
        if system_prompt:
            messages.append(SystemMessage(content=system_prompt))
        messages.append(HumanMessage(content=prompt))
        
        chat_model = self.get_chat_model()
        response = chat_model.invoke(messages)
        return response.content


class AnthropicProvider(LLMProvider):
    def __init__(self, config: Dict[str, Any]):
        self.config = config
        self.model_name = config.get("model", "claude-3-5-sonnet-20241022")
        self.api_key = os.getenv("ANTHROPIC_API_KEY")
        self.temperature = config.get("temperature", 0.1)
        self.max_tokens = config.get("max_tokens", 4096)
        
        if not self.api_key:
            raise ValueError("ANTHROPIC_API_KEY environment variable not set")
    
    def get_chat_model(self):
        from langchain_anthropic import ChatAnthropic
        return ChatAnthropic(
            model=self.model_name,
            temperature=self.temperature,
            max_tokens=self.max_tokens,
            api_key=self.api_key,
        )
    
    def get_embeddings(self):
        from langchain_openai import OpenAIEmbeddings
        return OpenAIEmbeddings(api_key=os.getenv("OPENAI_API_KEY"))
    
    def generate(self, prompt: str, system_prompt: Optional[str] = None) -> str:
        from langchain.schema import HumanMessage, SystemMessage
        messages = []
        if system_prompt:
            messages.append(SystemMessage(content=system_prompt))
        messages.append(HumanMessage(content=prompt))
        
        chat_model = self.get_chat_model()
        response = chat_model.invoke(messages)
        return response.content


def get_llm_provider(config: Dict[str, Any]) -> LLMProvider:
    provider_type = config.get("provider", "ollama").lower()
    
    if provider_type == "ollama":
        return OllamaProvider(config)
    elif provider_type == "openai":
        return OpenAIProvider(config)
    elif provider_type == "anthropic":
        return AnthropicProvider(config)
    else:
        raise ValueError(f"Unsupported provider: {provider_type}")
