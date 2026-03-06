"""
Analysis Agent - Specialized in analyzing query results and generating insights
"""
from typing import Dict, Any, List
from agents.base_agent import BaseAgent
import json

class AnalysisAgent(BaseAgent):
    """Agent responsible for analyzing query results and generating insights"""
    
    def __init__(self, llm=None):
        super().__init__("AnalysisAgent", "Data Analysis Specialist", llm)
    
    async def execute(self, task: str, context: Dict[str, Any] = None) -> Dict[str, Any]:
        """
        Analyze query results or file content and generate insights
        """
        self.log("Analyzing data")

        context = context or {}

        # Check if we have file data
        if "file_data" in context and context["file_data"]:
            return await self._analyze_file_content(task, context)

        # Original database analysis
        if "query_results" not in context:
            return {
                "agent": self.name,
                "analysis": "No data to analyze",
                "status": "error"
            }

        query_results = context["query_results"]
        original_question = context.get("original_question", task)

        # Generate analysis using LLM
        analysis = await self._analyze_results(original_question, query_results)

        # Generate summary
        summary = await self._generate_summary(original_question, query_results, analysis)

        return {
            "agent": self.name,
            "analysis": analysis,
            "summary": summary,
            "row_count": len(query_results),
            "status": "success"
        }

    async def _analyze_file_content(self, task: str, context: Dict[str, Any]) -> Dict[str, Any]:
        """Analyze file content and provide insights"""
        file_data = context["file_data"]
        original_question = context.get("original_question", task)

        self.log(f"Analyzing file content: {file_data['metadata']['file_type']}")

        # Generate analysis using LLM based on file content
        analysis = await self._analyze_file_results(original_question, file_data)

        # Generate summary
        summary = await self._generate_file_summary(original_question, file_data, analysis)

        return {
            "agent": self.name,
            "analysis": analysis,
            "summary": summary,
            "file_type": file_data['metadata']['file_type'],
            "status": "success"
        }
    
    async def _analyze_results(self, question: str, results: List[Dict[str, Any]]) -> str:
        """Analyze the query results and provide insights"""
        
        # Limit results for analysis to avoid token limits
        results_sample = results[:50] if len(results) > 50 else results
        
        system_prompt = """You are a data analyst expert. Analyze the query results and provide meaningful insights.
        Focus on patterns, trends, and key findings. Be concise but comprehensive."""
        
        user_prompt = f"""Question asked: {question}

Query Results (showing {len(results_sample)} of {len(results)} rows):
{json.dumps(results_sample, indent=2, default=str)}

Provide a detailed analysis of these results. Include:
1. Key findings
2. Patterns or trends observed
3. Notable statistics
4. Business insights"""
        
        analysis = await self._call_llm(user_prompt, system_prompt, temperature=0.7)
        return analysis
    
    async def _generate_summary(self, question: str, results: List[Dict[str, Any]], analysis: str) -> str:
        """Generate a concise summary"""
        
        system_prompt = """You are a business intelligence expert. Create a concise executive summary."""
        
        user_prompt = f"""Question: {question}

Analysis:
{analysis}

Number of results: {len(results)}

Create a concise executive summary (2-3 paragraphs) that answers the question and highlights key insights."""
        
        summary = await self._call_llm(user_prompt, system_prompt, temperature=0.5)
        return summary

    async def _analyze_file_results(self, question: str, file_data: Dict[str, Any]) -> str:
        """Analyze file content and provide insights"""

        system_prompt = """You are a document analysis expert. Analyze the file content and provide meaningful insights.
        Focus on key information, patterns, and important findings from the document."""

        content_summary = file_data.get('summary_text', '')
        metadata = file_data.get('metadata', {})

        user_prompt = f"""Question asked: {question}

File Type: {metadata.get('file_type', 'Unknown')}
Content Summary:
{content_summary}

Provide a detailed analysis of this file content. Include:
1. Key information extracted
2. Main themes or topics
3. Important data points or findings
4. Structure and organization of the content
5. Any patterns or insights from the data"""

        analysis = await self._call_llm(user_prompt, system_prompt, temperature=0.7)
        return analysis

    async def _generate_file_summary(self, question: str, file_data: Dict[str, Any], analysis: str) -> str:
        """Generate a concise summary of file analysis"""

        system_prompt = """You are a document summarization expert. Create a concise executive summary of the file analysis."""

        metadata = file_data.get('metadata', {})

        user_prompt = f"""Question: {question}

File Type: {metadata.get('file_type', 'Unknown')}

Analysis:
{analysis}

Create a concise executive summary (2-3 paragraphs) that addresses the question and highlights the most important insights from the file."""

        summary = await self._call_llm(user_prompt, system_prompt, temperature=0.5)
        return summary

