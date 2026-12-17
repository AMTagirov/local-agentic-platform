from typing import AsyncGenerator, Optional
import openai
from rag.core.interfaces import LLMService
from rag.config.schema import LLMConfig


            
class BasaltLLMService(LLMService):
    def __init__(self, config: LLMConfig):
        """
        Инициализирует сервис на основе конфигурации.
        """
        self.config = config
        # Синхронный клиент используется в CLI и скриптах оценки.
        self.client = openai.OpenAI(base_url=config.base_url, api_key="not-needed")
        
        self.async_client = openai.AsyncOpenAI(base_url=config.base_url, api_key="not-needed")

    def generate(self, prompt: str, system_prompt: Optional[str] = None) -> str:
        """
        Синхронная генерация ответа (используется в скриптах оценки и датасетов).
        Полностью детерминирована на основе параметров из конфига.
        """
        
        messages = []
        if system_prompt:
            messages.append({"role": "system", "content": system_prompt})
        messages.append({"role": "user", "content": prompt})
        
        try:
            response = self.client.chat.completions.create(
                model=self.config.model_name,
                messages = messages,
                temperature=self.config.temperature,
                top_p=self.config.top_p,
                seed=self.config.seed
                )
            return response.choices[0].message.content
        except Exception as e:
            raise RuntimeError(f"Ошибка при генерации ответа через Basalt: {e}")

    async def generate_stream(
        self,
        prompt: str,
        system_prompt: Optional[str] = None,
    ) -> AsyncGenerator[str, None]:
        """
        Потоковая генерация ответа.
        Возвращает генератор токенов по мере их создания моделью Qwen.
        """
        
        messages = []
        if system_prompt:
            messages.append({"role": "system", "content": system_prompt})
        messages.append({"role": "user", "content": prompt})
        
        try:
            stream = await self.async_client.chat.completions.create(
                stream=True,
                model=self.config.model_name,
                messages = messages,
                temperature=self.config.temperature,
                top_p=self.config.top_p,
                seed=self.config.seed
                )
            
            
            async for chunk in stream:
                content = chunk.choices[0].delta.content
                if content:
                    yield content
                
        except Exception as e:
            raise RuntimeError(f"Ошибка при потоковой генерации через Basalt: {e}")           
