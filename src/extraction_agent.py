import os
from typing import Dict, List, Optional, Union
import pandas as pd
from langchain_experimental.agents.agent_toolkits import create_pandas_dataframe_agent
from langchain_openai import ChatOpenAI
from langchain_anthropic import ChatAnthropic

from .excel_loader import ExcelLoader
from .prompts import EXTRACTION_SYSTEM_PROMPT


class ExcelExtractionAgent:
    def __init__(
        self,
        file_path: str,
        model_provider: str = "openai",
        model_name: Optional[str] = None,
        temperature: float = 0,
        verbose: bool = False
    ):
        self.loader = ExcelLoader(file_path)
        self.verbose = verbose
        self.model_provider = model_provider

        if model_provider == "openai":
            self.llm = ChatOpenAI(
                model=model_name or "gpt-4-turbo-preview",
                temperature=temperature,
                api_key=os.getenv("OPENAI_API_KEY")
            )
        elif model_provider == "anthropic":
            self.llm = ChatAnthropic(
                model=model_name or "claude-3-sonnet-20240229",
                temperature=temperature,
                api_key=os.getenv("ANTHROPIC_API_KEY")
            )
        else:
            raise ValueError(f"Unsupported model provider: {model_provider}")

        self.agents: Dict[str, any] = {}
        self.current_sheet = None

    def load_sheet(self, sheet_name: Union[str, int] = 0) -> pd.DataFrame:
        df = self.loader.load_sheet(sheet_name)
        self.current_sheet = str(sheet_name)
        return df

    def create_agent_for_sheet(self, sheet_name: Union[str, int] = 0):
        df = self.load_sheet(sheet_name)

        agent = create_pandas_dataframe_agent(
            self.llm,
            df,
            verbose=self.verbose,
            agent_type="openai-tools",
            allow_dangerous_code=True,
            prefix=EXTRACTION_SYSTEM_PROMPT
        )

        self.agents[str(sheet_name)] = agent
        return agent

    def query(self, question: str, sheet_name: Optional[Union[str, int]] = None) -> str:
        if sheet_name is None:
            sheet_name = self.current_sheet or 0

        sheet_key = str(sheet_name)

        if sheet_key not in self.agents:
            self.create_agent_for_sheet(sheet_name)

        agent = self.agents[sheet_key]
        response = agent.invoke(question)

        return response.get('output', str(response))

    def extract_data(
        self,
        extraction_query: str,
        sheet_name: Optional[Union[str, int]] = None
    ) -> str:
        return self.query(extraction_query, sheet_name)

    def get_summary(self, sheet_name: Optional[Union[str, int]] = None) -> Dict:
        if sheet_name is None:
            return self.loader.get_summary()
        else:
            df = self.loader.load_sheet(sheet_name)
            return {
                'sheet_name': str(sheet_name),
                'rows': len(df),
                'columns': len(df.columns),
                'column_names': df.columns.tolist(),
                'dtypes': df.dtypes.to_dict(),
                'sample_data': df.head().to_dict(orient='records')
            }

    def get_dataframe(self, sheet_name: Union[str, int] = 0) -> pd.DataFrame:
        return self.loader.load_sheet(sheet_name)

    def batch_query(
        self,
        questions: List[str],
        sheet_name: Optional[Union[str, int]] = None
    ) -> List[Dict[str, str]]:
        results = []
        for question in questions:
            try:
                answer = self.query(question, sheet_name)
                results.append({
                    'question': question,
                    'answer': answer,
                    'status': 'success'
                })
            except Exception as e:
                results.append({
                    'question': question,
                    'answer': None,
                    'status': 'error',
                    'error': str(e)
                })

        return results