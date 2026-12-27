
import json
import re

from backend.services.ollama_service import ollama_service
from backend.services.retrieval_service import retrieval_service


TOPIC_KEYWORDS = {
        "remote_work": [
        "remote work",
        "remote",
        "remotely",
        "work from home",
        "working from home",
    ],
    "security": [
        "security", "secure", "mfa", "multi-factor",
        "multifactor", "password", "suspicious email",
        "unauthorized", "cybersecurity", "company data",
        "access control", "locked", "authentication",
        "encryption", "network access",
    ],
    "customer_support": [
        "customer support", "customer request",
        "support interaction", "support manager",
        "critical incident", "acknowledged", "escalated",
    ],
    "leave": [
        "leave", "paid leave", "vacation", "holiday",
        "carry forward", "time off",
    ],
    "working_hours": [
        "working hours", "working schedule",
        "work schedule", "office hours", "attendance",
    ],
    "business_travel": [
        "business travel", "business trip", "travel",
        "travel expense", "travel approval",
        "reimbursement", "travel claims",
    ],
}


def detect_requested_topic(question: str) -> str | None:
    question_lower = question.lower()

    for topic, keywords in TOPIC_KEYWORDS.items():
        if any(keyword in question_lower for keyword in keywords):
            return topic

    return None


def normalize_text(text: str) -> str:
    text = text.lower()
    text = re.sub(r"[^a-z0-9\s]", "", text)
    text = re.sub(r"\s+", " ", text)
    return text.strip()


def split_sentences(document: str) -> list[str]:

    document = re.sub(
        r"ENTERPRISEIQ\s*[-:]\s*"
        r"(?:REMOTE WORK POLICY|IT SECURITY POLICY|"
        r"EMPLOYEE HANDBOOK|CUSTOMER SUPPORT POLICY)\s*",
        "",
        document,
        flags=re.IGNORECASE,
    )

    sentences = re.split(
        r"(?<=[.!?])\s+",
        document.strip(),
    )

    cleaned_sentences = []

    for sentence in sentences:
        sentence = sentence.strip()
        sentence = re.sub(r"^\d+\.\s*", "", sentence)

        sentence = re.sub(
            r"^(?:SECURITY POLICY|LEAVE POLICY|"
            r"WORKING HOURS|BUSINESS TRAVEL)\s*",
            "",
            sentence,
            flags=re.IGNORECASE,
        )

        sentence = sentence.strip()

        if len(sentence.split()) >= 4:
            cleaned_sentences.append(sentence)

    return cleaned_sentences


def get_policy_keywords(
    topic: str,
    question: str,
) -> list[str]:

    question_lower = question.lower()

    if topic == "remote_work":
        return [
            "work remotely",
            "remote meetings",
            "working remotely",
            "company data",
            "secure networks",
            "working schedule",
        ]

    if topic == "security":

        if any(
            phrase in question_lower
            for phrase in [
                "remote",
                "remotely",
                "working from home",
                "work from home",
            ]
        ):
            return [
                "company data",
                "multi-factor",
                "mfa",
                "multifactor",
            ]

        return [
            "strong passwords",
            "multi-factor",
            "mfa",
            "multifactor",
            "suspicious emails",
            "company devices",
            "unauthorized external parties",
            "secure networks",
        ]

    if topic == "leave":
        return [
            "paid leave",
            "carried forward",
            "carry forward",
        ]

    if topic == "working_hours":
        return [
            "standard working hours",
            "working hours",
        ]

    if topic == "business_travel":
        return [
            "business travel",
            "travel expense",
            "travel claims",
        ]

    if topic == "customer_support":
        return [
            "customer requests",
            "critical incidents",
            "support interactions",
        ]

    return []


def build_policy_answer(
    question: str,
    topic: str,
    source_ids: dict,
    source_documents: dict,
) -> dict | None:

    keywords = get_policy_keywords(topic, question)

    if not keywords:
        return None

    question_lower = question.lower()

    remote_question = any(
        phrase in question_lower
        for phrase in [
            "remote",
            "remotely",
            "working from home",
            "work from home",
        ]
    )
    if topic == "remote_work":
        remote_question = True
    requirements = []
    cited_sources = []

    for filename, documents in source_documents.items():

        for document in documents:

            for sentence in split_sentences(document):

                sentence_lower = sentence.lower()

                if not any(
                    keyword in sentence_lower
                    for keyword in keywords
                ):
                    continue

                if topic == "remote_work":
                    if not any(
                        keyword in sentence_lower
                        for keyword in [
                            "work remotely",
                            "remote meetings",
                            "working remotely",
                            "company data",
                            "secure networks",
                            "working schedule",
                        ]
                    ):
                        continue

                if topic == "security" and remote_question:

                    is_network_rule = (
                        "company data" in sentence_lower
                        and "secure network" in sentence_lower
                    )

                    is_mfa_rule = (
                        "multi-factor" in sentence_lower
                        or "multifactor" in sentence_lower
                        or "mfa" in sentence_lower
                    )

                    if not (is_network_rule or is_mfa_rule):
                        continue

                source_id = source_ids[filename]
                answer_line = f"{sentence} [{source_id}]"

                if answer_line not in requirements:
                    requirements.append(answer_line)

                if filename not in cited_sources:
                    cited_sources.append(filename)

    if not requirements:
        return None

    return {
        "answer": "\n\n".join(requirements),
        "sources": cited_sources,
    }


def build_candidate_sentences(
    source_documents: dict,
) -> dict:

    candidates = {}
    counter = 1

    for filename, documents in source_documents.items():

        for document in documents:

            for sentence in split_sentences(document):

                normalized = normalize_text(sentence)

                if not normalized:
                    continue

                # Avoid duplicate sentences.
                if any(
                    normalize_text(item["sentence"]) == normalized
                    for item in candidates.values()
                ):
                    continue

                candidate_id = f"C{counter}"

                candidates[candidate_id] = {
                    "sentence": sentence,
                    "source": filename,
                }

                counter += 1

    return candidates


class RAGService:

    async def answer_question(self, question: str) -> dict:

        question = question.strip()

        if not question:
            return {
                "answer": "Please enter a question.",
                "sources": [],
            }

        requested_topic = detect_requested_topic(question)

        # STEP 1: Retrieve relevant document chunks.
        retrieved_chunks = await retrieval_service.retrieve(
            question,
            top_k=8,
            max_per_source=3,
        )

        if not retrieved_chunks:
            return {
                "answer": (
                    "I couldn't find relevant information "
                    "in the uploaded enterprise documents."
                ),
                "sources": [],
            }

        source_ids = {}
        source_documents = {}

        for item in retrieved_chunks:

            metadata = item.get("metadata") or {}
            filename = metadata.get("source")
            document = (item.get("document") or "").strip()

            if not filename or not document:
                continue

            if filename not in source_ids:
                source_ids[filename] = f"S{len(source_ids) + 1}"
                source_documents[filename] = []

            if document not in source_documents[filename]:
                source_documents[filename].append(document)

        if not source_documents:
            return {
                "answer": "No usable document content was retrieved.",
                "sources": [],
            }

        # STEP 2: Direct policy answers.
        if requested_topic in TOPIC_KEYWORDS:

            policy_result = build_policy_answer(
                question,
                requested_topic,
                source_ids,
                source_documents,
            )

            if policy_result:
                return policy_result

        # STEP 3: Prepare individual source sentences.
        candidates = build_candidate_sentences(source_documents)

        if not candidates:
            return {
                "answer": (
                    "I couldn't find relevant information "
                    "in the uploaded documents."
                ),
                "sources": [],
            }

        candidate_context = "\n".join(
            f"{candidate_id}: {item['sentence']}"
            for candidate_id, item in candidates.items()
        )

        # STEP 4: Ask Ollama to select relevant sentence IDs only.
        generation_prompt = f"""
You are EnterpriseIQ, an enterprise document assistant.

USER QUESTION:
{question}

AVAILABLE DOCUMENT SENTENCES:
{candidate_context}

TASK:
Select only the sentence IDs that directly answer the user's question.

STRICT RULES:
1. Select only relevant sentences.
2. Do not select unrelated policy information.
3. Do not rewrite or invent sentences.
4. Do not generate your own citations.
5. Do not select sentences merely because they come from the same document.
6. Return only the sentence IDs.
7. If no sentence is relevant, return an empty claims list.

Return valid JSON in this exact format:

{{
    "claims": [
        {{"text": "C1"}},
        {{"text": "C3"}}
    ]
}}
"""

        try:
            raw_response = await ollama_service.generate_structured_response(
                generation_prompt
            )

            generated = json.loads(raw_response)

        except (json.JSONDecodeError, RuntimeError):
            return {
                "answer": (
                    "I couldn't reliably generate an answer from "
                    "the available documents. Please try again."
                ),
                "sources": [],
            }

        claims = generated.get("claims", [])

        if not isinstance(claims, list):
            claims = []

        # STEP 5: Validate selected IDs and assign real citations.
        final_claims = []
        cited_sources = []
        seen_sentences = set()

        for claim in claims:

            if not isinstance(claim, dict):
                continue

            candidate_id = claim.get("text", "")

            if not isinstance(candidate_id, str):
                continue

            candidate_id = candidate_id.strip().upper()

            # Only accept IDs that actually exist.
            if candidate_id not in candidates:
                continue

            candidate = candidates[candidate_id]

            sentence = candidate["sentence"]
            filename = candidate["source"]

            normalized_sentence = normalize_text(sentence)

            if normalized_sentence in seen_sentences:
                continue

            if filename not in source_ids:
                continue

            source_id = source_ids[filename]

            final_claims.append(
                f"{sentence} [{source_id}]"
            )

            seen_sentences.add(normalized_sentence)

            if filename not in cited_sources:
                cited_sources.append(filename)

        if not final_claims:
            return {
                "answer": (
                    "I couldn't find sufficiently relevant information "
                    "to answer this question in the available documents."
                ),
                "sources": [],
            }

        return {
            "answer": "\n\n".join(final_claims),
            "sources": cited_sources,
        }


rag_service = RAGService()
