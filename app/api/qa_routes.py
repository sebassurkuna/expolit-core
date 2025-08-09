from fastapi import APIRouter, HTTPException, Depends
from typing import List, Dict, Any, Optional
import uuid
from datetime import datetime
from app.models.schemas import QARequest, QAResponse
from app.agents.qa_agent import QAAgent
from app.core.logger import get_logger
from app.core.exceptions import LLMError

logger = get_logger(__name__)
router = APIRouter()

# Initialize QA agent
qa_agent = QAAgent()

# In-memory conversation storage (in production, use proper database)
conversations: Dict[str, List[Dict[str, Any]]] = {}


@router.post("/ask", response_model=QAResponse)
async def ask_question(request: QARequest):
    """Ask a question about scoring results or financial concepts."""
    try:
        run_id = str(uuid.uuid4())
        start_time = datetime.utcnow()
        
        logger.info("Processing Q&A request", 
                   question=request.question[:100],
                   run_id=run_id)
        
        # Get conversation history if conversation_id provided
        conversation_history = []
        if request.conversation_id and request.conversation_id in conversations:
            conversation_history = conversations[request.conversation_id]
        
        # Process the question
        response = await qa_agent.answer_question(request, conversation_history)
        
        # Store the conversation
        if response.conversation_id not in conversations:
            conversations[response.conversation_id] = []
        
        conversations[response.conversation_id].append({
            "question": request.question,
            "answer": response.answer,
            "timestamp": datetime.utcnow().isoformat(),
            "confidence": response.confidence
        })
        
        execution_time = (datetime.utcnow() - start_time).total_seconds()
        
        logger.info("Q&A request completed successfully", 
                   question=request.question[:100],
                   confidence=response.confidence,
                   conversation_id=response.conversation_id,
                   run_id=run_id,
                   execution_time=execution_time)
        
        return response
        
    except LLMError as e:
        logger.error("Q&A failed with known error", 
                    question=request.question[:100],
                    error=e.message,
                    run_id=run_id)
        raise HTTPException(status_code=400, detail=e.message)
    
    except Exception as e:
        logger.error("Q&A failed with unexpected error", 
                    question=request.question[:100],
                    error=str(e),
                    run_id=run_id)
        raise HTTPException(status_code=500, detail=f"Internal server error: {str(e)}")


@router.get("/conversation/{conversation_id}")
async def get_conversation(conversation_id: str):
    """Get conversation history by ID."""
    try:
        if conversation_id not in conversations:
            raise HTTPException(status_code=404, detail="Conversation not found")
        
        return {
            "conversation_id": conversation_id,
            "history": conversations[conversation_id],
            "message_count": len(conversations[conversation_id])
        }
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error("Failed to retrieve conversation", 
                    conversation_id=conversation_id,
                    error=str(e))
        raise HTTPException(status_code=500, detail="Failed to retrieve conversation")


@router.get("/conversations")
async def list_conversations():
    """List all active conversations."""
    try:
        conversation_list = []
        for conv_id, history in conversations.items():
            if history:  # Only include conversations with messages
                last_message = history[-1]
                conversation_list.append({
                    "conversation_id": conv_id,
                    "message_count": len(history),
                    "last_question": last_message.get("question", "")[:100],
                    "last_timestamp": last_message.get("timestamp", "")
                })
        
        # Sort by last timestamp, most recent first
        conversation_list.sort(key=lambda x: x["last_timestamp"], reverse=True)
        
        return {
            "conversations": conversation_list,
            "total_count": len(conversation_list)
        }
        
    except Exception as e:
        logger.error("Failed to list conversations", error=str(e))
        raise HTTPException(status_code=500, detail="Failed to list conversations")


@router.delete("/conversation/{conversation_id}")
async def delete_conversation(conversation_id: str):
    """Delete a conversation."""
    try:
        if conversation_id not in conversations:
            raise HTTPException(status_code=404, detail="Conversation not found")
        
        del conversations[conversation_id]
        
        logger.info("Conversation deleted", conversation_id=conversation_id)
        
        return {"message": "Conversation deleted successfully"}
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error("Failed to delete conversation", 
                    conversation_id=conversation_id,
                    error=str(e))
        raise HTTPException(status_code=500, detail="Failed to delete conversation")


@router.get("/examples")
async def get_question_examples():
    """Get example questions that can be asked."""
    return {
        "financial_analysis": [
            "What does my current ratio mean and how can I improve it?",
            "Why is my profit margin considered low?",
            "How does my payment history affect my score?",
            "What financial metrics are most important for credit approval?"
        ],
        "risk_scoring": [
            "Why did I receive a medium risk rating?",
            "What factors contributed most to my score?",
            "How confident is the system in my risk assessment?",
            "What would happen if I improved my revenue by 20%?"
        ],
        "digital_reputation": [
            "How does my online reputation affect my credit score?",
            "What can I do to improve my web presence score?",
            "Why are online reviews important for credit assessment?",
            "How does social media engagement impact my rating?"
        ],
        "improvement_strategies": [
            "What's the fastest way to improve my score?",
            "Which factor should I focus on first?",
            "How long would it take to see score improvements?",
            "What are the most cost-effective improvements I can make?"
        ],
        "credit_recommendations": [
            "Why was I recommended this specific credit amount?",
            "How can I qualify for a higher credit limit?",
            "What interest rate should I expect with my score?",
            "What documents do I need to apply for credit?"
        ]
    }


@router.post("/batch")
async def ask_multiple_questions(requests: List[QARequest]):
    """Process multiple questions in batch."""
    try:
        if len(requests) > 10:
            raise HTTPException(
                status_code=400, 
                detail="Maximum 10 questions allowed per batch"
            )
        
        responses = []
        for i, request in enumerate(requests):
            try:
                response = await ask_question(request)
                responses.append({
                    "index": i,
                    "status": "success",
                    "response": response
                })
            except Exception as e:
                responses.append({
                    "index": i,
                    "status": "error",
                    "error": str(e)
                })
        
        return {
            "responses": responses,
            "total_processed": len(responses),
            "successful": len([r for r in responses if r["status"] == "success"]),
            "failed": len([r for r in responses if r["status"] == "error"])
        }
        
    except Exception as e:
        logger.error("Batch Q&A processing failed", error=str(e))
        raise HTTPException(status_code=500, detail="Batch processing failed")


@router.get("/knowledge/topics")
async def get_knowledge_topics():
    """Get available knowledge topics."""
    return {
        "topics": {
            "financial_ratios": {
                "description": "Understanding financial ratios and their impact",
                "subtopics": ["profit_margin", "current_ratio", "debt_ratio", "roa"]
            },
            "risk_assessment": {
                "description": "How risk scores are calculated and interpreted",
                "subtopics": ["scoring_methodology", "risk_levels", "confidence_scores"]
            },
            "digital_reputation": {
                "description": "Digital presence and online reputation factors",
                "subtopics": ["web_presence", "reviews", "social_media", "sentiment"]
            },
            "credit_process": {
                "description": "Credit application and approval process",
                "subtopics": ["requirements", "documentation", "timeline", "terms"]
            },
            "improvement_strategies": {
                "description": "Ways to improve creditworthiness and scores",
                "subtopics": ["financial_improvements", "reputation_building", "quick_wins"]
            }
        }
    }
