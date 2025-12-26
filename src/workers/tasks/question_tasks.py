import asyncio
import json

from src.workers.celery_app import celery_app
from src.services.llm import get_llm
from src.services.embeddings import get_embeddings
from src.services.vector_store import get_vector_store


QUESTION_GENERATION_PROMPT = """Based on the following content, generate {num_questions} {question_type} questions.

Content:
{content}

Requirements:
- Generate exactly {num_questions} questions
- Question type: {question_type}
- Difficulty level: {difficulty}
- Questions should test understanding, not just recall
- For MCQs, provide 4 options with one correct answer
- Include the correct answer for each question

Respond in JSON format:
{{
    "questions": [
        {{
            "question": "...",
            "type": "{question_type}",
            "difficulty": "{difficulty}",
            "options": ["A", "B", "C", "D"],  // Only for MCQ
            "correct_answer": "...",
            "explanation": "..."
        }}
    ]
}}
"""


@celery_app.task(bind=True, name="generate_questions")
def generate_questions(
    self,
    topic: str | None = None,
    document_id: str | None = None,
    num_questions: int = 5,
    question_type: str = "MCQ",
    difficulty: str = "medium",
):
    """
    Generate questions from topic or document.

    Args:
        topic: Topic to generate questions about
        document_id: Document ID to generate questions from
        num_questions: Number of questions to generate
        question_type: Type of questions (MCQ, short_answer, long_answer)
        difficulty: Difficulty level (easy, medium, hard)

    Returns:
        Dict with generated questions
    """
    return asyncio.get_event_loop().run_until_complete(
        _generate_questions_async(
            topic, document_id, num_questions, question_type, difficulty
        )
    )


async def _generate_questions_async(
    topic: str | None,
    document_id: str | None,
    num_questions: int,
    question_type: str,
    difficulty: str,
) -> dict:
    """Async implementation of question generation."""
    llm = get_llm()
    content = ""

    if document_id:
        # Retrieve content from vector store
        embeddings = get_embeddings()
        vector_store = get_vector_store()

        # Use topic as query or use document_id filter
        if topic:
            query_embedding = await embeddings.embed_query(topic)
            results = await vector_store.search(
                query_embedding=query_embedding,
                k=10,
                filter={"document_id": document_id},
            )
        else:
            # Get all chunks for this document
            results = await vector_store.search(
                query_embedding=await embeddings.embed_query("main concepts"),
                k=10,
                filter={"document_id": document_id},
            )

        content = "\n\n".join([r.content for r in results])

    elif topic:
        # Search for relevant content across all documents
        embeddings = get_embeddings()
        vector_store = get_vector_store()

        query_embedding = await embeddings.embed_query(topic)
        results = await vector_store.search(
            query_embedding=query_embedding,
            k=10,
        )

        if results:
            content = "\n\n".join([r.content for r in results])
        else:
            # No stored content, generate from topic directly
            content = f"Topic: {topic}"

    else:
        raise ValueError("Either topic or document_id must be provided")

    # Generate questions using LLM
    prompt = QUESTION_GENERATION_PROMPT.format(
        content=content[:8000],  # Limit content length
        num_questions=num_questions,
        question_type=question_type,
        difficulty=difficulty,
    )

    response = await llm.generate_json(prompt)

    return {
        "topic": topic,
        "document_id": document_id,
        "question_type": question_type,
        "difficulty": difficulty,
        "questions": response.get("questions", []),
    }


@celery_app.task(bind=True, name="generate_questions_batch")
def generate_questions_batch(
    self,
    topics: list[str],
    num_questions: int = 5,
    question_type: str = "MCQ",
    difficulty: str = "medium",
):
    """
    Generate questions for multiple topics.

    Args:
        topics: List of topics
        num_questions: Number of questions per topic
        question_type: Type of questions
        difficulty: Difficulty level

    Returns:
        List of question generation results
    """
    results = []
    for topic in topics:
        try:
            result = generate_questions(
                topic=topic,
                num_questions=num_questions,
                question_type=question_type,
                difficulty=difficulty,
            )
            results.append(result)
        except Exception as e:
            results.append({
                "topic": topic,
                "error": str(e),
            })
    return results
