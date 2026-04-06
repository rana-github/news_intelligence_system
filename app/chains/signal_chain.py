from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import PydanticOutputParser

from app.schemas.models import Signal
from app.core.llm import get_llm
from app.core.logger import get_logger


# =========================
# LOGGER
# =========================
logger = get_logger("signal_chain", "init")


# =========================
# INITIALIZATION
# =========================
try:
    logger.info("initializing signal chain")

    # LLM (Gemini / OpenAI depending on config)
    llm = get_llm()

    # Structured output parser
    parser = PydanticOutputParser(pydantic_object=Signal)

    # Prompt (STRICT + deterministic)
    prompt = ChatPromptTemplate.from_template("""
You are a financial signal extraction engine.

Your task:
Extract a structured financial signal from the given text.

STRICT RULES:
- Return ONLY valid JSON
- Do NOT include explanation outside JSON
- Follow schema EXACTLY
- Be precise and deterministic

Guidelines:
- Identify the company name clearly
- Classify event type (earnings, merger, regulation, product, user metrics, etc.)
- Assign sentiment between -1 and 1
- Assign impact_level: low | medium | high

Text:
{text}

{format_instructions}
""").partial(
        format_instructions=parser.get_format_instructions()
    )

    # LCEL chain
    signal_chain = prompt | llm | parser

    logger.info("signal chain initialized successfully")

except Exception as e:
    logger.error(f"signal chain initialization failed error={e}")
    raise