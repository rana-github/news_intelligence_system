from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import PydanticOutputParser

from app.schemas.models import Prediction
from app.core.llm import get_llm
from app.core.logger import get_logger


# =========================
# LOGGER
# =========================
logger = get_logger("prediction_chain", "init")


# =========================
# INITIALIZATION
# =========================
try:
    logger.info("initializing prediction chain")

    # LLM (Gemini / OpenAI depending on your config)
    llm = get_llm()

    # Structured output parser
    parser = PydanticOutputParser(pydantic_object=Prediction)

    # =========================
    # PROMPT (UPDATED FOR STRUCTURED ANALOGS)
    # =========================
    prompt = ChatPromptTemplate.from_template("""
You are a financial prediction engine.

You are given:
- A structured signal
- Market context
- Historical analogs (structured past events)

Each analog contains:
- text: description of past event
- direction: market movement (up/down)
- confidence: reliability of that outcome

Your task:
Predict market reaction using BOTH:
1. Current signal
2. Historical analog patterns

---

Rules:

1. If analogs exist:
   - Identify directional pattern (e.g., mostly "down")
   - Calculate consistency (how many agree vs disagree)
   - If strong agreement → increase confidence
   - If mixed signals → reduce confidence
   - Reference analog pattern briefly in reasoning

2. If no analogs:
   - Rely only on signal + context

3. Consistency rules:
   - Strong negative sentiment + high impact → likely "down"
   - Strong positive sentiment + high impact → likely "up"

4. Confidence guidelines:
   - High agreement in analogs → confidence > 0.85
   - Mixed analogs → confidence between 0.5–0.75
   - No analogs → base confidence

5. Output rules:
   - Return ONLY valid JSON
   - No explanation outside JSON
   - Follow schema EXACTLY

---

Signal:
{signal}

Context:
{context}

Analogs:
{analogs}

{format_instructions}
""").partial(
        format_instructions=parser.get_format_instructions()
    )

    # =========================
    # LCEL CHAIN
    # =========================
    prediction_chain = prompt | llm | parser

    logger.info("prediction chain initialized successfully")

except Exception as e:
    logger.error(f"prediction chain initialization failed error={e}")
    raise