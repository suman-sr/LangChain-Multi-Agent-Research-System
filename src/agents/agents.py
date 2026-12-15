
import os
from dotenv import load_dotenv

from langchain.agents import create_agent
from langchain_openai import ChatOpenAI
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import StrOutputParser

from src.tools.tools import web_search, scrape_url

load_dotenv()

# Model Initialization
llm = ChatOpenAI(
    model="openai/gpt-oss-120b",
    temperature=0,
    api_key=os.getenv("GROQ_API_KEY"),
    base_url="https://api.groq.com/openai/v1"
)

# 1st Agent: Search Agent
def build_search_agent():
    return create_agent(
        model=llm,
        tools=[web_search],
        system_prompt="""
        You are a professional research assistant.

        Find recent, reliable and detailed information.

        When calling web_search:
        - Always provide the required query argument.
        - Never call the tool without a query.
        - Use relevant search terms.
        - Summarize the results clearly.
        """
    )


# 2nd Agent: Reader Agent
def build_reader_agent():
    return create_agent(
        model=llm,
        tools=[scrape_url],
        system_prompt="""
        You are a professional research reader.

        Analyze the search results, identify the most relevant URL,
        and use scrape_url to extract detailed information.
        Always provide the required URL argument.
        """
    )


# Writer Chain
writer_prompt = ChatPromptTemplate.from_messages([
    (
        "system",
        "You are an expert research writer. "
        "Write clear, structured and insightful reports."
    ),
    (
        "human",
        """Write a detailed research report on the topic below.

Topic: {topic}

Research Gathered:
{research}

Structure the report as:
- Abstract
- Introduction
- Key Finding (minimum 5 well explained points)
- Modern Approach
- Major Challenges and Knowledge Gaps
- Conclusion
- Sources (list all URLs found in the research)

Be detailed, factual and professional."""
    )
])

writer_chain = writer_prompt | llm | StrOutputParser()


# Critic Chain
critic_prompt = ChatPromptTemplate.from_messages([
    (
        "system",
        "You are a sharp and constructive research critic. "
        "Be honest and specific."
    ),
    (
        "human",
        """Review the research report below and evaluate it strictly.

Report:
{report}

Respond in this exact format:

Score: X/10

Strengths:
- ...
- ...

Areas to Improve:
- ...
- ...

One line verdict:
..."""
    )
])

critic_chain = critic_prompt | llm | StrOutputParser()
