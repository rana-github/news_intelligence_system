import os
import json
import math
from datetime import datetime

from langchain_chroma import Chroma
from langchain_google_genai import GoogleGenerativeAIEmbeddings

from app.core.logger import get_logger
from app.schemas.models import Analog


logger = get_logger("vector_store", "init")

PERSIST_DIR = "data/chroma"
os.makedirs(PERSIST_DIR, exist_ok=True)

MAX_CONFIDENCE = 0.95


# =========================
# INIT
# =========================
try:
    logger.info("initializing vector store")

    embedding = GoogleGenerativeAIEmbeddings(model="models/gemini-embedding-001")

    db = Chroma(
        persist_directory=PERSIST_DIR,
        embedding_function=embedding
    )

    logger.info("vector store initialized")

except Exception as e:
    logger.error(f"vector store init failed error={e}")
    raise


# =========================
# STORE EVENT
# =========================
def store_event(text: str, metadata: dict):
    logger = get_logger("vector_store", "store_event")

    try:
        logger.info("storing event in vector DB")

        # ✅ normalize confidence (fix historical 1.0 issue)
        raw_conf = metadata.get("prediction", {}).get("confidence", 0.5)
        safe_conf = min(MAX_CONFIDENCE, raw_conf)

        safe_metadata = {
            "company": metadata.get("signal", {}).get("company"),
            "event_type": metadata.get("signal", {}).get("event_type"),
            "direction": metadata.get("prediction", {}).get("direction"),
            "confidence": safe_conf,
            "timestamp": datetime.utcnow().isoformat(),  # ✅ add time
            "raw": json.dumps(metadata)
        }

        logger.debug(f"text={text[:100]}")
        logger.debug(f"metadata={safe_metadata}")

        db.add_texts(
            texts=[text],
            metadatas=[safe_metadata]
        )

        logger.info("event stored successfully")

    except Exception as e:
        logger.error(f"store_event failed error={e}")
        raise


# =========================
# TIME DECAY FUNCTION
# =========================
def compute_time_decay(timestamp_str: str, half_life_days: int = 30):
    """
    Exponential decay:
    newer events → closer to 1
    older events → decay towards 0
    """
    try:
        event_time = datetime.fromisoformat(timestamp_str)
        now = datetime.utcnow()

        days_old = (now - event_time).days

        decay = math.exp(-days_old / half_life_days)

        return decay

    except Exception:
        return 1.0  # fallback (no penalty)


# =========================
# RETRIEVE ANALOGS
# =========================
def retrieve_analogs(text: str, k: int = 3):
    logger = get_logger("vector_store", "retrieve_analogs")

    try:
        logger.info("retrieving similar events")
        logger.debug(f"query={text[:100]} k={k}")

        docs_with_scores = db.similarity_search_with_score(text, k=k)

        results = []

        for doc, score in docs_with_scores:
            try:
                raw = doc.metadata.get("raw")
                parsed = json.loads(raw) if raw else {}

                # =========================
                # SIMILARITY SCORE
                # =========================
                similarity_score = max(0.0, 1 - score)

                # =========================
                # TIME DECAY
                # =========================
                timestamp = doc.metadata.get("timestamp")
                time_decay = compute_time_decay(timestamp) if timestamp else 1.0

                # =========================
                # FINAL ANALOG OBJECT
                # =========================
                analog = Analog(
                    text=doc.page_content,
                    company=parsed.get("signal", {}).get("company"),
                    direction=parsed.get("prediction", {}).get("direction"),
                    confidence=parsed.get("prediction", {}).get("confidence"),
                    similarity_score=similarity_score,
                    time_decay=time_decay
                )

                results.append(analog)

            except Exception as inner_e:
                logger.warning(f"failed to parse analog error={inner_e}")

        logger.debug(f"retrieved={results}")
        logger.info("retrieval success")

        return results

    except Exception as e:
        logger.error(f"retrieve_analogs failed error={e}")
        return []