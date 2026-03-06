"""
Base Agent Class for Multi-Agent Framework using LangChain
"""
from abc import ABC, abstractmethod
from typing import Dict, Any, List
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import StrOutputParser
import os
from dotenv import load_dotenv

load_dotenv()

class BaseAgent(ABC):
    """Base class for all agents in the framework using LangChain"""

    def __init__(self, name: str, role: str, llm=None):
        self.name = name
        self.role = role
        # Use provided LLM or create Gemini LLM via LangChain
        if llm is None:
            api_key = os.getenv("GEMINI_API_KEY")
            if not api_key:
                raise ValueError("GEMINI_API_KEY not found in environment variables")
            self.llm = ChatGoogleGenerativeAI(
                model="gemini-2.0-flash",
                google_api_key=api_key,
                temperature=0.7
            )
        else:
            self.llm = llm
        self.tools = []
        self.conversation_history = []

    @abstractmethod
    async def execute(self, task: str, context: Dict[str, Any] = None) -> Dict[str, Any]:
        """
        Execute the agent's primary task
        Args:
            task: The task description
            context: Additional context from other agents
        Returns:
            Dictionary with results and metadata
        """
        pass

    def add_tool(self, tool):
        """Add a tool to the agent's toolkit"""
        self.tools.append(tool)

    async def _call_llm(self, prompt: str, system_prompt: str = None, temperature: float = 0.7) -> str:
        """Helper method to call LLM via LangChain"""
        # Create prompt template
        if system_prompt:
            chat_template = ChatPromptTemplate.from_messages([
                ("system", system_prompt),
                ("human", prompt)
            ])
        else:
            chat_template = ChatPromptTemplate.from_messages([
                ("human", prompt)
            ])

        # Create chain
        chain = chat_template | self.llm | StrOutputParser()

        # Set temperature if different from default
        if temperature != 0.7:
            self.llm.temperature = temperature

        # Generate response
        response = await chain.ainvoke({})

        return response

    def log(self, message: str):
        """Log agent activity"""
        print(f"[{self.name}] {message}")

