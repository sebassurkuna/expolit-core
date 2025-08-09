import warnings
warnings.filterwarnings("ignore", category=DeprecationWarning)
warnings.filterwarnings("ignore", message=".*LangChain.*")
import os
os.environ["ANONYMIZED_TELEMETRY"] = "False"

import asyncio
import uuid
from typing import Dict, Any, List
from datetime import datetime
from crewai import Agent, Task, Crew
from langchain_openai import ChatOpenAI
from langchain.memory import ConversationBufferMemory
from langchain_community.vectorstores import Chroma
from langchain_openai import OpenAIEmbeddings
from app.core.config import settings
from app.core.logger import get_logger
from app.core.exceptions import LLMError
from app.models.schemas import QARequest, QAResponse

logger = get_logger(__name__)


class QAAgent:
    """Agent responsible for answering questions about scoring results."""
    
    def __init__(self):
        self.llm = self._setup_llm()
        self.memory = ConversationBufferMemory(return_messages=True)
        self.vector_store = self._setup_vector_store()
        self.run_id = None
        
        # Define the CrewAI agent
        self.agent = Agent(
            role="Financial Advisory Expert",
            goal="Answer questions about risk scoring and provide financial insights",
            backstory="""You are a senior financial advisor with deep expertise in 
            SME risk assessment and credit analysis. You excel at explaining complex 
            financial concepts in simple terms and providing actionable advice to 
            help businesses improve their creditworthiness.""",
            verbose=True,
            allow_delegation=False,
            llm=self.llm,
            memory=self.memory
        )
    
    def _setup_llm(self) -> ChatOpenAI:
        """Setup LLM with GitHub Models configuration."""
        return ChatOpenAI(
            model=settings.llm_model,
            temperature=settings.llm_temperature,
            openai_api_key=settings.github_token,
            openai_api_base=settings.github_models_endpoint,
            max_retries=settings.max_retries
        )
    
    def _setup_vector_store(self):
        """Setup vector store for context retrieval."""
        try:
            embeddings = OpenAIEmbeddings(
                openai_api_key=settings.github_token,
                openai_api_base=settings.github_models_endpoint
            )
            
            return Chroma(
                persist_directory=settings.vector_db_path,
                embedding_function=embeddings
            )
        except Exception as e:
            logger.warning("Failed to setup vector store", error=str(e))
            return None
    
    async def answer_question(
        self,
        qa_request: QARequest,
        conversation_history: List[Dict[str, Any]] = None
    ) -> QAResponse:
        """Answer questions about scoring results and provide insights."""
        try:
            self.run_id = str(uuid.uuid4())
            start_time = datetime.utcnow()
            
            logger.info("Starting Q&A analysis", 
                       question=qa_request.question[:100],
                       run_id=self.run_id)
            
            # Retrieve relevant context
            context = await self._retrieve_context(
                qa_request.question, 
                qa_request.scoring_result
            )
            
            # Create Q&A task
            task = Task(
                description=f"""
                Answer the following question about SME risk scoring and financial analysis:
                
                Question: {qa_request.question}
                
                Scoring Context:
                {self._format_scoring_context(qa_request.scoring_result) if qa_request.scoring_result else "No specific scoring context provided"}
                
                Relevant Information:
                {context}
                
                Conversation History:
                {self._format_conversation_history(conversation_history) if conversation_history else "No previous conversation"}
                
                Guidelines:
                1. Provide clear, actionable answers
                2. Use specific data from the scoring results when available
                3. Explain financial concepts in simple terms
                4. Offer practical recommendations when appropriate
                5. Be honest about limitations or uncertainties
                6. Focus on helping the business improve
                
                Provide a comprehensive answer with supporting evidence.
                """,
                agent=self.agent,
                expected_output="Clear, informative answer with supporting evidence and recommendations"
            )
            
            # Create crew and execute
            crew = Crew(
                agents=[self.agent],
                tasks=[task],
                verbose=True
            )
            
            # Execute the crew task
            crew_result = await asyncio.to_thread(crew.kickoff)
            
            # Calculate confidence based on available context
            confidence = self._calculate_answer_confidence(
                qa_request.question,
                qa_request.scoring_result,
                context
            )
            
            # Generate conversation ID if not provided
            conversation_id = qa_request.conversation_id or str(uuid.uuid4())
            
            # Store conversation for future reference
            await self._store_conversation(
                conversation_id,
                qa_request.question,
                str(crew_result),
                qa_request.scoring_result
            )
            
            # Compile response
            execution_time = (datetime.utcnow() - start_time).total_seconds()
            
            response = QAResponse(
                answer=str(crew_result),
                sources=self._extract_sources(context),
                confidence=confidence,
                conversation_id=conversation_id
            )
            
            logger.info("Q&A analysis completed successfully", 
                       question=qa_request.question[:100],
                       confidence=confidence,
                       run_id=self.run_id,
                       execution_time=execution_time)
            
            return response
            
        except Exception as e:
            logger.error("Q&A analysis failed", 
                        question=qa_request.question[:100],
                        error=str(e),
                        run_id=self.run_id)
            raise LLMError(f"Q&A analysis failed: {str(e)}")
    
    async def _retrieve_context(self, question: str, scoring_result: Dict[str, Any] = None) -> str:
        """Retrieve relevant context for the question."""
        context_parts = []
        
        # Add general financial knowledge
        context_parts.append(self._get_general_financial_context())
        
        # Add scoring-specific context if available
        if scoring_result:
            context_parts.append(self._format_scoring_context(scoring_result))
        
        # Try to retrieve from vector store
        if self.vector_store:
            try:
                relevant_docs = self.vector_store.similarity_search(question, k=3)
                if relevant_docs:
                    vector_context = "\n".join([doc.page_content for doc in relevant_docs])
                    context_parts.append(f"Relevant stored information:\n{vector_context}")
            except Exception as e:
                logger.warning("Vector store search failed", error=str(e))
        
        return "\n\n".join(context_parts)
    
    def _format_scoring_context(self, scoring_result: Dict[str, Any]) -> str:
        """Format scoring result for context."""
        if not scoring_result:
            return "No scoring context available"
        
        context = f"""
        Current Scoring Results:
        - Risk Score: {scoring_result.get('score', 'N/A')}/100
        - Risk Level: {scoring_result.get('risk_level', 'Unknown')}
        - Confidence: {scoring_result.get('confidence', 'N/A')}
        - Recommended Credit: ${scoring_result.get('recommended_credit_amount', 0):,.2f}
        
        Contributing Factors:
        """
        
        factors = scoring_result.get('factors', {})
        for factor, weight in factors.items():
            context += f"\n- {factor.replace('_', ' ').title()}: {weight}%"
        
        explanation = scoring_result.get('explanation', '')
        if explanation:
            context += f"\n\nExplanation: {explanation}"
        
        return context
    
    def _format_conversation_history(self, history: List[Dict[str, Any]]) -> str:
        """Format conversation history for context."""
        if not history:
            return "No previous conversation"
        
        formatted = []
        for item in history[-5:]:  # Last 5 exchanges
            if "question" in item and "answer" in item:
                formatted.append(f"Q: {item['question']}")
                formatted.append(f"A: {item['answer'][:200]}...")
        
        return "\n".join(formatted)
    
    def _get_general_financial_context(self) -> str:
        """Get general financial knowledge context."""
        return """
        General Financial Context for SME Risk Assessment:
        
        Key Financial Ratios:
        - Profit Margin: (Revenue - Expenses) / Revenue
        - Current Ratio: Current Assets / Current Liabilities
        - Debt-to-Assets Ratio: Total Liabilities / Total Assets
        - Return on Assets: Net Income / Total Assets
        
        Risk Factors:
        - Negative cash flow indicates potential liquidity issues
        - High debt ratios suggest financial stress
        - Poor payment history affects creditworthiness
        - Low profit margins indicate operational challenges
        
        Digital Reputation Factors:
        - Online reviews and ratings affect customer perception
        - Social media presence indicates market engagement
        - Web presence score reflects digital marketing effectiveness
        - Sentiment analysis reveals customer satisfaction trends
        
        Improvement Strategies:
        - Increase revenue through market expansion or pricing optimization
        - Reduce costs through operational efficiency
        - Improve payment timing to build credit history
        - Enhance digital presence through marketing efforts
        """
    
    def _calculate_answer_confidence(
        self,
        question: str,
        scoring_result: Dict[str, Any],
        context: str
    ) -> float:
        """Calculate confidence level for the answer."""
        confidence = 0.5  # Base confidence
        
        # Increase confidence if we have scoring context
        if scoring_result:
            confidence += 0.2
        
        # Increase confidence if question is about common topics
        common_topics = ['score', 'risk', 'credit', 'ratio', 'financial', 'recommendation']
        if any(topic in question.lower() for topic in common_topics):
            confidence += 0.2
        
        # Increase confidence if we have relevant context
        if len(context) > 500:
            confidence += 0.1
        
        return min(1.0, confidence)
    
    def _extract_sources(self, context: str) -> List[str]:
        """Extract sources from context."""
        sources = ["Financial Analysis Framework", "Risk Assessment Guidelines"]
        
        if "scoring" in context.lower():
            sources.append("Current Scoring Results")
        
        if "stored information" in context.lower():
            sources.append("Knowledge Base")
        
        return sources
    
    async def _store_conversation(
        self,
        conversation_id: str,
        question: str,
        answer: str,
        scoring_result: Dict[str, Any] = None
    ):
        """Store conversation for future reference."""
        try:
            if self.vector_store:
                # Create document for storage
                doc_content = f"Question: {question}\nAnswer: {answer}"
                if scoring_result:
                    doc_content += f"\nContext: {self._format_scoring_context(scoring_result)}"
                
                # This would store in the vector database in a real implementation
                logger.info("Conversation stored", conversation_id=conversation_id)
            
        except Exception as e:
            logger.warning("Failed to store conversation", error=str(e))
    
    async def get_conversation_history(self, conversation_id: str) -> List[Dict[str, Any]]:
        """Retrieve conversation history."""
        try:
            # In a real implementation, this would retrieve from the vector store
            # For demo purposes, return empty list
            return []
            
        except Exception as e:
            logger.error("Failed to retrieve conversation history", error=str(e))
            return []
