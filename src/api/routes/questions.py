from fastapi import APIRouter, HTTPException, status

from src.db import QuestionRepository
from src.models.schemas import (
    QuestionGenerateRequest,
    QuestionGenerateResponse,
    QuestionListResponse,
    QuestionResponse,
    TaskStatusResponse,
)
from src.workers.tasks.question_tasks import generate_questions

router = APIRouter(prefix="/questions", tags=["Questions"])


@router.post("/generate", response_model=QuestionGenerateResponse)
async def generate_questions_endpoint(request: QuestionGenerateRequest):
    """
    Generate questions from a topic or document.

    Either topic or document_id must be provided.
    For async processing of large documents, use /generate/async.
    """
    if not request.topic and not request.document_id:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Either topic or document_id must be provided",
        )

    # Synchronous generation for quick results
    from src.services.llm import get_llm
    from src.services.embeddings import get_embeddings
    from src.services.vector_store import get_vector_store

    llm = get_llm()
    content = ""

    if request.document_id:
        embeddings = get_embeddings()
        vector_store = get_vector_store()

        query = request.topic or "main concepts and key points"
        query_embedding = await embeddings.embed_query(query)
        results = await vector_store.search(
            query_embedding=query_embedding,
            k=10,
            filter={"document_id": request.document_id},
        )

        if not results:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="No content found for this document",
            )

        content = "\n\n".join([r.content for r in results])

    elif request.topic:
        embeddings = get_embeddings()
        vector_store = get_vector_store()

        query_embedding = await embeddings.embed_query(request.topic)
        results = await vector_store.search(
            query_embedding=query_embedding,
            k=10,
        )

        if results:
            content = "\n\n".join([r.content for r in results])
        else:
            content = f"Topic: {request.topic}"

    # Generate questions
    prompt = f"""Based on the following content, generate {request.num_questions} {request.question_type} questions.

Content:
{content[:8000]}

Requirements:
- Generate exactly {request.num_questions} questions
- Question type: {request.question_type}
- Difficulty level: {request.difficulty}
- Questions should test understanding, not just recall
- For MCQs, provide 4 options with one correct answer
- Include the correct answer for each question

Respond in JSON format:
{{
    "questions": [
        {{
            "question": "...",
            "type": "{request.question_type}",
            "difficulty": "{request.difficulty}",
            "options": ["A", "B", "C", "D"],
            "correct_answer": "...",
            "explanation": "..."
        }}
    ]
}}
"""

    try:
        response = await llm.generate_json(prompt)
        questions = response.get("questions", [])
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to generate questions: {str(e)}",
        )

    # Save questions to database
    question_repo = QuestionRepository()
    saved_questions = []

    for q in questions:
        question_id = await question_repo.create(
            question=q.get("question", ""),
            question_type=q.get("type", request.question_type),
            difficulty=q.get("difficulty", request.difficulty),
            options=q.get("options", []),
            correct_answer=q.get("correct_answer"),
            explanation=q.get("explanation"),
            topic=request.topic,
            document_id=request.document_id,
        )
        saved_questions.append(
            QuestionResponse(
                id=question_id,
                question=q.get("question", ""),
                question_type=q.get("type", request.question_type),
                difficulty=q.get("difficulty", request.difficulty),
                options=q.get("options", []),
                correct_answer=q.get("correct_answer"),
                explanation=q.get("explanation"),
                topic=request.topic,
                document_id=request.document_id,
            )
        )

    return QuestionGenerateResponse(
        topic=request.topic,
        document_id=request.document_id,
        question_type=request.question_type,
        difficulty=request.difficulty,
        questions=saved_questions,
    )


@router.post("/generate/async", response_model=TaskStatusResponse)
async def generate_questions_async(request: QuestionGenerateRequest):
    """
    Generate questions asynchronously (for large documents).

    Returns a task ID that can be used to check status.
    """
    if not request.topic and not request.document_id:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Either topic or document_id must be provided",
        )

    # Queue async task
    task = generate_questions.delay(
        topic=request.topic,
        document_id=request.document_id,
        num_questions=request.num_questions,
        question_type=request.question_type,
        difficulty=request.difficulty,
    )

    return TaskStatusResponse(
        task_id=task.id,
        status="pending",
        result=None,
        error=None,
    )


@router.get("/task/{task_id}", response_model=TaskStatusResponse)
async def get_task_status(task_id: str):
    """Get the status of an async question generation task."""
    from celery.result import AsyncResult

    from src.workers.celery_app import celery_app

    result = AsyncResult(task_id, app=celery_app)

    return TaskStatusResponse(
        task_id=task_id,
        status=result.status.lower(),
        result=result.result if result.successful() else None,
        error=str(result.result) if result.failed() else None,
    )


@router.get("", response_model=QuestionListResponse)
async def list_questions(
    skip: int = 0,
    limit: int = 20,
    question_type: str = None,
    difficulty: str = None,
    topic: str = None,
    document_id: str = None,
):
    """List questions with optional filters."""
    question_repo = QuestionRepository()
    questions = await question_repo.list_all(
        skip=skip,
        limit=limit,
        question_type=question_type,
        difficulty=difficulty,
        topic=topic,
        document_id=document_id,
    )
    total = await question_repo.count(
        question_type=question_type,
        difficulty=difficulty,
        topic=topic,
    )

    return QuestionListResponse(
        questions=[QuestionResponse(**q) for q in questions],
        total=total,
        skip=skip,
        limit=limit,
    )


@router.get("/random")
async def get_random_questions(
    count: int = 10,
    question_type: str = None,
    difficulty: str = None,
    topic: str = None,
):
    """Get random questions for a quiz."""
    question_repo = QuestionRepository()
    questions = await question_repo.get_random(
        count=count,
        question_type=question_type,
        difficulty=difficulty,
        topic=topic,
    )

    return {"questions": [QuestionResponse(**q) for q in questions]}


@router.get("/{question_id}", response_model=QuestionResponse)
async def get_question(question_id: str):
    """Get a specific question."""
    question_repo = QuestionRepository()
    question = await question_repo.get_by_id(question_id)

    if not question:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Question not found",
        )

    return QuestionResponse(**question)


@router.delete("/{question_id}")
async def delete_question(question_id: str):
    """Delete a question."""
    question_repo = QuestionRepository()
    deleted = await question_repo.delete(question_id)

    if not deleted:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Question not found",
        )

    return {"message": "Question deleted successfully"}
