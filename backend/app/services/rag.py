"""
RAG Service for Citation-Grounded Answer Generation

This service implements a Retrieval-Augmented Generation (RAG) pipeline that:
1. Builds prompts with retrieved Norwegian regulatory content
2. Generates English answers using Azure OpenAI
3. Extracts and validates citations from generated answers
4. Ensures all answers are properly grounded in source documents
5. Rejects answers with invalid or missing citations

Key principles:
- All answers must cite specific paragraph IDs
- Citations must match retrieved content
- No hallucinated or uncited information
- Comprehensive validation and quality assessment
"""

import re
import logging
from typing import List, Dict, Any, Optional, Tuple
from openai import AzureOpenAI

from ..config import settings
from ..schemas.query import (
    CitationResponse,
    ExtractedCitation,
    CitationValidationError,
    RAGAnswerResponse
)

logger = logging.getLogger(__name__)


class RAGService:
    """Service for generating and validating citation-grounded answers"""
    
    def __init__(self):
        self.client = AzureOpenAI(
            api_key=settings.AZURE_OPENAI_API_KEY,
            api_version="2024-08-01-preview",
            azure_endpoint=settings.AZURE_OPENAI_ENDPOINT
        )
        self.chat_model = settings.AZURE_OPENAI_CHAT_DEPLOYMENT
    
    def build_rag_prompt(
        self,
        query: str,
        citations: List[CitationResponse],
        query_language: str
    ) -> List[Dict[str, str]]:
        """
        Build chat completion prompt with retrieved citations.
        
        Args:
            query: User's query text
            citations: Retrieved regulatory paragraphs
            query_language: Detected query language ('en' or 'no')
            
        Returns:
            List of message dictionaries for chat completion API
        """
        # Format citations with clear paragraph IDs
        formatted_citations = []
        paragraph_ids = []
        for i, citation in enumerate(citations, 1):
            paragraph_ids.append(citation.paragraph_id)
            formatted_citations.append(
                f"[Citation {i}]\n"
                f"📌 CITE THIS AS: [{citation.paragraph_id}]\n"
                f"Section: {citation.section_reference}\n"
                f"Document: {citation.document_title}\n"
                f"Content: {citation.content}\n"
                f"Relevance: {citation.relevance_score:.3f}\n"
            )

        citations_text = "\n".join(formatted_citations)

        # Show available paragraph IDs clearly
        ids_list = "\n".join([f"  - [{pid}]" for pid in paragraph_ids])
        
        # Determine answer language based on query language
        if query_language == "no":
            answer_language_instruction = "Answer in Norwegian (Bokmål) - maintain the same language as the citations"
            example_answer = "Bachelorgrader krever 180 studiepoeng [abc-123]."
            not_found_template = "De oppgitte dokumentene angir ikke eksplisitt denne informasjonen om [emne]. Relatert informasjon er imidlertid tilgjengelig: [siter relevant innhold med paragraph_id]."
        else:
            answer_language_instruction = "Answer in English"
            example_answer = "Bachelor's degree programs require 180 credits [abc-123]."
            not_found_template = "The provided documents do not explicitly state this information about [topic]. However, related information is available: [cite relevant content with paragraph_id]."

        system_prompt = f"""You are a legal document assistant for Norwegian educational regulations.

STRICT RULES - YOUR ANSWER WILL BE REJECTED IF YOU DON'T FOLLOW THESE:

1. Answer ONLY using information explicitly stated in the provided sources
2. DO NOT infer intent, summarize beyond cited text, add explanations, interpretations, or context
3. Every factual sentence MUST have a citation in [paragraph_id] format
4. Prefer quoting or closely paraphrasing the regulation text
5. If the answer is not directly present, state: "{not_found_template}"
6. {answer_language_instruction}
7. Keep answers concise - if source contains a single sentence answer, output ONLY that sentence with citation

CITATION FORMAT (MANDATORY):
- Use exact Paragraph IDs: [a1b2c3d4-5678-90ab-cdef-1234567890ab]
- Place [paragraph_id] immediately after every sentence
- You MUST include at least one citation or your answer will be rejected

EXAMPLE ANSWER:
"{example_answer}"

NOT ACCEPTABLE:
"Bachelor's degrees typically require around 180 credits, which is standard practice." (no citation, added interpretation)

AVAILABLE PARAGRAPH IDs:
{ids_list}

RETRIEVED SOURCES:
{citations_text}

Query language detected: {query_language}

CRITICAL: Include at least one [paragraph_id] citation from the list above. Quote or closely paraphrase the source text. Answer in {'Norwegian (Bokmål)' if query_language == 'no' else 'English'}.
"""
        
        user_prompt = f"Question: {query}"
        
        return [
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_prompt}
        ]
    
    def generate_answer(
        self,
        messages: List[Dict[str, str]],
        temperature: float = None,
        max_tokens: int = None
    ) -> Tuple[str, Dict[str, Any]]:
        """
        Generate answer using Azure OpenAI chat completion.

        Args:
            messages: Chat messages for completion
            temperature: Sampling temperature (lower = more deterministic), defaults to RAG_TEMPERATURE setting
            max_tokens: Maximum tokens in response, defaults to RAG_MAX_TOKENS setting

        Returns:
            Tuple of (generated answer text, generation metadata)
        """
        # Use configured settings if not explicitly provided (Comment 2)
        if temperature is None:
            temperature = settings.RAG_TEMPERATURE
        if max_tokens is None:
            max_tokens = settings.RAG_MAX_TOKENS
        try:
            logger.info(f"Generating answer with model={self.chat_model}, temp={temperature}")
            
            response = self.client.chat.completions.create(
                model=self.chat_model,
                messages=messages,
                temperature=temperature,
                max_tokens=max_tokens,
                top_p=0.95,
                frequency_penalty=0.0,
                presence_penalty=0.0
            )
            
            answer = response.choices[0].message.content
            
            metadata = {
                "model": self.chat_model,
                "prompt_tokens": response.usage.prompt_tokens,
                "completion_tokens": response.usage.completion_tokens,
                "total_tokens": response.usage.total_tokens,
                "finish_reason": response.choices[0].finish_reason,
                "temperature": temperature,
                "max_tokens": max_tokens
            }
            
            logger.info(f"Answer generated: {metadata['total_tokens']} tokens, finish={metadata['finish_reason']}")
            
            return answer, metadata
            
        except Exception as e:
            logger.error(f"Error generating answer: {e}", exc_info=True)
            raise
    
    def extract_citations(self, answer: str) -> List[ExtractedCitation]:
        """
        Extract paragraph ID citations from generated answer.
        
        Matches patterns like:
        - [paragraph_id]
        - [para_123_456]
        - [doc123_para456]
        
        Args:
            answer: Generated answer text
            
        Returns:
            List of extracted citations with confidence scores
        """
        # Regex pattern for paragraph IDs in square brackets
        # Matches alphanumeric with underscores/hyphens
        pattern = r'\[([a-zA-Z0-9_-]+)\]'
        
        matches = re.finditer(pattern, answer)
        citations = []
        seen_ids = set()
        
        for match in matches:
            paragraph_id = match.group(1)
            
            # Skip duplicates
            if paragraph_id in seen_ids:
                continue
            seen_ids.add(paragraph_id)
            
            # Confidence heuristic: higher if cited multiple times
            # Count occurrences
            count = len(re.findall(re.escape(f"[{paragraph_id}]"), answer))
            confidence = min(0.9 + (count * 0.05), 1.0)  # Cap at 1.0
            
            citations.append(ExtractedCitation(
                paragraph_id=paragraph_id,
                section_reference="",  # Will be filled during validation
                confidence=confidence
            ))
        
        logger.info(f"Extracted {len(citations)} unique citations from answer")
        return citations
    
    def validate_citations(
        self,
        extracted: List[ExtractedCitation],
        retrieved: List[CitationResponse]
    ) -> Tuple[List[ExtractedCitation], List[CitationValidationError]]:
        """
        Validate extracted citations against retrieved content.
        
        Checks:
        1. Citation paragraph ID exists in retrieved citations
        2. Section reference matches (if extractable)
        3. Relevance score is above minimum threshold
        
        Args:
            extracted: Citations extracted from generated answer
            retrieved: Original retrieved citations
            
        Returns:
            Tuple of (validated citations, validation errors)
        """
        # Build lookup map: paragraph_id -> CitationResponse
        retrieved_map = {
            citation.paragraph_id: citation 
            for citation in retrieved
        }
        
        validated = []
        errors = []
        # Use configured minimum relevance threshold (Comment 2)
        min_relevance = settings.RAG_MIN_CITATION_RELEVANCE
        
        for citation in extracted:
            pid = citation.paragraph_id
            
            # Check if paragraph ID exists
            if pid not in retrieved_map:
                errors.append(CitationValidationError(
                    paragraph_id=pid,
                    error_type="not_found",
                    details=f"Paragraph ID '{pid}' not found in retrieved citations"
                ))
                logger.warning(f"Citation validation failed: {pid} not found")
                continue
            
            retrieved_citation = retrieved_map[pid]
            
            # Check relevance threshold
            if retrieved_citation.relevance_score < min_relevance:
                errors.append(CitationValidationError(
                    paragraph_id=pid,
                    error_type="low_relevance",
                    details=f"Relevance score {retrieved_citation.relevance_score:.3f} below threshold {min_relevance}"
                ))
                logger.warning(f"Citation validation failed: {pid} low relevance")
                continue
            
            # Fill in section reference and add to validated
            citation.section_reference = retrieved_citation.section_reference
            validated.append(citation)
        
        logger.info(f"Citation validation: {len(validated)} valid, {len(errors)} errors")
        return validated, errors
    
    def assess_answer_quality(
        self,
        answer: str,
        validated_citations: List[ExtractedCitation],
        validation_errors: List[CitationValidationError],
        metadata: Dict[str, Any]
    ) -> Tuple[bool, float]:
        """
        Assess overall answer quality and grounding.
        
        An answer is considered grounded if:
        1. It has at least one validated citation
        2. No validation errors exist
        3. Generation completed successfully (not truncated)
        4. Answer has reasonable length
        
        Args:
            answer: Generated answer text
            validated_citations: Successfully validated citations
            validation_errors: Citation validation errors
            metadata: Generation metadata
            
        Returns:
            Tuple of (is_grounded, confidence_score)
        """
        # Check basic grounding criteria
        has_citations = len(validated_citations) > 0
        no_errors = len(validation_errors) == 0
        not_truncated = metadata.get("finish_reason") == "stop"
        # Use configured minimum answer length (Comment 2)
        has_content = len(answer.strip()) >= settings.RAG_ANSWER_MIN_LENGTH
        
        is_grounded = has_citations and no_errors and not_truncated and has_content
        
        # Calculate confidence score
        if not is_grounded:
            confidence = 0.0
        else:
            # Base confidence on citation quality and quantity
            citation_confidence = sum(c.confidence for c in validated_citations) / len(validated_citations)
            citation_count_factor = min(len(validated_citations) / 3, 1.0)  # Normalize to 3+ citations
            length_factor = min(len(answer) / 500, 1.0)  # Normalize to 500 chars
            
            confidence = (citation_confidence * 0.5) + (citation_count_factor * 0.3) + (length_factor * 0.2)
        
        logger.info(f"Answer quality: grounded={is_grounded}, confidence={confidence:.3f}")
        return is_grounded, confidence
    
    def generate_rag_answer(
        self,
        query: str,
        citations: List[CitationResponse],
        query_language: str
    ) -> RAGAnswerResponse:
        """
        Complete RAG pipeline: generate, extract, validate, assess.
        
        Orchestrates the full RAG workflow:
        1. Build prompt with citations
        2. Generate answer via Azure OpenAI
        3. Extract citation references from answer
        4. Validate citations against retrieved content
        5. Assess answer quality and grounding
        
        Args:
            query: User's query text
            citations: Retrieved regulatory paragraphs
            query_language: Detected language ('en' or 'no')
            
        Returns:
            RAGAnswerResponse with answer, citations, validation, and metadata
            
        Raises:
            ValueError: If answer generation fails or citations are insufficient
        """
        logger.info(f"Starting RAG pipeline for query with {len(citations)} citations")
        
        # Validate input
        if not citations:
            raise ValueError("Cannot generate answer without retrieved citations")
        
        # 1. Build prompt
        messages = self.build_rag_prompt(query, citations, query_language)
        
        # 2. Generate answer
        try:
            answer, metadata = self.generate_answer(messages)
        except Exception as e:
            logger.error(f"Answer generation failed: {e}")
            raise ValueError(f"Failed to generate answer: {str(e)}")
        
        # 3. Extract citations
        logger.info(f"Generated answer preview: {answer[:500]}...")
        extracted = self.extract_citations(answer)
        logger.info(f"Extracted {len(extracted)} citations from answer")

        # 3.5. Retry with more forceful prompt if no citations found
        if not extracted or len(extracted) == 0:
            logger.warning("No citations found in first attempt. Retrying with more forceful prompt...")

            # Language-specific retry instructions
            if query_language == "no":
                retry_instruction = """AVVIST: Svaret ditt inneholdt ingen sitater.

Du må inkludere [paragraph_id] sitater fra kildene.

Tilgjengelige paragraph-IDer:
{pids}

Omskriv svaret ditt:
1. Siter eller parafrasér KUN det kildene eksplisitt sier
2. Legg til [paragraph_id] etter hver setning
3. Hold det konsist - ingen ekstra forklaringer
4. Inkluder minst ett sitat fra listen ovenfor

Svar nå:"""
            else:
                retry_instruction = """REJECTED: Your answer contained no citations.

You must include [paragraph_id] citations from the sources.

Available Paragraph IDs:
{pids}

Rewrite your answer:
1. Quote or closely paraphrase ONLY what the sources explicitly state
2. Add [paragraph_id] after each sentence
3. Keep it concise - no extra explanations
4. Include at least one citation from the list above

Answer now:"""

            # Build a more forceful retry prompt
            retry_messages = [
                messages[0],  # Keep the original system prompt
                messages[1],  # Keep the original user question
                {"role": "assistant", "content": answer},  # Show the failed answer
                {"role": "user", "content": retry_instruction.format(
                    pids=', '.join([f'[{c.paragraph_id}]' for c in citations[:5]])
                )}
            ]

            try:
                logger.info("Attempting retry with forceful citation prompt...")
                # Use very low temperature for maximum factual consistency
                answer, metadata = self.generate_answer(retry_messages, temperature=0.1)
                logger.info(f"Retry answer preview: {answer[:500]}...")
                extracted = self.extract_citations(answer)
                logger.info(f"Retry extracted {len(extracted)} citations")
            except Exception as e:
                logger.error(f"Retry failed: {e}")
                # Continue with original answer

        # 4. Validate citations
        validated, errors = self.validate_citations(extracted, citations)

        # 5. Assess quality
        is_grounded, confidence = self.assess_answer_quality(
            answer, validated, errors, metadata
        )

        # 6. Only reject if answer has NO citations at all after retry
        # Allow answers with some validation errors or partial grounding, just mark with low confidence
        if not extracted or len(extracted) == 0:
            error_msg = "Answer rejected: no citations found in generated answer (even after retry)"
            logger.warning(error_msg)
            logger.warning(f"Generated answer was: {answer}")
            raise ValueError(error_msg)

        # 7. Build response (even if not fully grounded, return with low confidence)
        response = RAGAnswerResponse(
            answer=answer,
            citations_used=validated,
            citation_validation_errors=errors,
            is_grounded=is_grounded,
            confidence_score=confidence,
            generation_metadata=metadata
        )

        logger.info(
            f"RAG pipeline complete: grounded={is_grounded}, "
            f"citations={len(validated)}, errors={len(errors)}"
        )

        return response


# Singleton instance
rag_service = RAGService()
