#!/usr/bin/env python3
"""
Evaluate RAG Pipeline
Tests all steps from retrieval to generation with golden dataset
"""

import sys
sys.path.insert(0, '.')

import json
import time
from pathlib import Path
from typing import List, Dict, Any, Tuple
from datetime import datetime
from collections import defaultdict

from pymilvus import connections, Collection
from app.utils.embeddings import get_embedding_model
import requests


class RAGPipelineEvaluator:
    """Evaluates complete RAG pipeline from retrieval to generation"""

    def __init__(self):
        self.embed_model = None
        self.collection = None
        self.results = []
        self.metrics = defaultdict(list)

    def setup(self):
        """Initialize components"""
        print("🔧 Setting up evaluation environment...\n")

        # Load embedding model
        print("   Loading embedding model...")
        start = time.time()
        self.embed_model = get_embedding_model()
        print(f"   ✅ Loaded in {time.time() - start:.2f}s\n")

        # Connect to Milvus
        print("   Connecting to Milvus...")
        connections.connect(host="localhost", port="19530")
        self.collection = Collection("finance_emails_100")
        self.collection.load()
        print(f"   ✅ Connected to collection with {self.collection.num_entities} documents\n")

    def evaluate_retrieval(self, query: str, query_metadata: Dict[str, Any]) -> Dict[str, Any]:
        """
        Step 1: Evaluate Retrieval Quality
        Tests if correct documents are retrieved
        """
        start_time = time.time()

        # Generate query embedding
        query_embedding = self.embed_model.get_text_embedding(query)

        # Search vector database
        search_results = self.collection.search(
            data=[query_embedding],
            anns_field="embedding",
            param={"metric_type": "L2", "params": {"nprobe": 10}},
            limit=5,
            output_fields=["id", "email_id", "subject", "sender", "category", "doc_type"]
        )

        retrieval_time = time.time() - start_time

        # Extract results
        retrieved_docs = []
        for hit in search_results[0]:
            retrieved_docs.append({
                "doc_id": hit.entity.get('id'),
                "email_id": hit.entity.get('email_id'),
                "subject": hit.entity.get('subject'),
                "sender": hit.entity.get('sender'),
                "category": hit.entity.get('category'),
                "doc_type": hit.entity.get('doc_type'),
                "distance": hit.distance,
                "score": 1 / (1 + hit.distance)  # Convert L2 distance to similarity score
            })

        # Evaluate retrieval quality
        retrieval_metrics = self._assess_retrieval_quality(retrieved_docs, query_metadata)
        retrieval_metrics["retrieval_time_ms"] = retrieval_time * 1000
        retrieval_metrics["num_docs_retrieved"] = len(retrieved_docs)

        return {
            "retrieved_docs": retrieved_docs,
            "metrics": retrieval_metrics
        }

    def _assess_retrieval_quality(self, retrieved_docs: List[Dict], query_metadata: Dict) -> Dict[str, Any]:
        """Assess quality of retrieved documents"""
        metrics = {}

        # Check if minimum relevant docs retrieved
        expected_metrics = query_metadata.get("retrieval_metrics", {})
        min_docs = expected_metrics.get("min_relevant_docs", 1)
        metrics["meets_min_docs"] = len(retrieved_docs) >= min_docs

        # Check for expected company
        if "expected_company" in expected_metrics:
            company = expected_metrics["expected_company"]
            has_company = any(
                company in doc.get("subject", "") or company in doc.get("category", "")
                for doc in retrieved_docs
            )
            metrics["has_expected_company"] = has_company

        # Check for expected doc types
        if query_metadata.get("expected_doc_types"):
            expected_types = query_metadata["expected_doc_types"]
            retrieved_types = [doc["doc_type"] for doc in retrieved_docs]
            has_expected_type = any(t in retrieved_types for t in expected_types)
            metrics["has_expected_doc_type"] = has_expected_type

        # Check for expected sender domain
        if "expected_sender_domain" in expected_metrics:
            domain = expected_metrics["expected_sender_domain"]
            has_sender = any(domain in doc.get("sender", "") for doc in retrieved_docs)
            metrics["has_expected_sender"] = has_sender

        # Diversity of results
        unique_emails = len(set(doc["email_id"] for doc in retrieved_docs))
        metrics["email_diversity"] = unique_emails

        return metrics

    def evaluate_ranking(self, retrieved_docs: List[Dict], query_metadata: Dict) -> Dict[str, Any]:
        """
        Step 2: Evaluate Ranking Quality
        Tests if most relevant documents are ranked highest
        """
        if not retrieved_docs:
            return {"ranking_quality": "no_results"}

        ranking_metrics = {}

        # Check if top result is highly relevant (low distance)
        top_doc = retrieved_docs[0]
        ranking_metrics["top_distance"] = top_doc["distance"]
        ranking_metrics["top_score"] = top_doc["score"]

        # Check if distances are well-distributed
        distances = [doc["distance"] for doc in retrieved_docs]
        if len(distances) > 1:
            ranking_metrics["distance_variance"] = max(distances) - min(distances)

        # Check if expected keywords appear in top results
        expected_keywords = query_metadata.get("expected_keywords", [])
        top_3_text = " ".join([
            doc.get("subject", "") + " " + doc.get("category", "")
            for doc in retrieved_docs[:3]
        ]).lower()

        keyword_matches = sum(1 for kw in expected_keywords if kw.lower() in top_3_text)
        ranking_metrics["keyword_coverage_top3"] = keyword_matches / len(expected_keywords) if expected_keywords else 0

        return ranking_metrics

    def evaluate_context_generation(self, retrieved_docs: List[Dict]) -> Dict[str, Any]:
        """
        Step 3: Evaluate Context Generation
        Tests quality of context passed to LLM
        """
        # Generate context from retrieved documents
        context_parts = []
        for i, doc in enumerate(retrieved_docs, 1):
            context_parts.append(
                f"[Email {i}]\n"
                f"Subject: {doc['subject']}\n"
                f"From: {doc['sender']}\n"
                f"Category: {doc['category']}\n"
                f"Type: {doc['doc_type']}\n"
                f"Relevance Score: {doc['score']:.3f}\n"
            )

        context = "\n".join(context_parts)

        context_metrics = {
            "context_length": len(context),
            "num_sources": len(retrieved_docs),
            "avg_relevance": sum(doc["score"] for doc in retrieved_docs) / len(retrieved_docs)
        }

        return {
            "context": context,
            "metrics": context_metrics
        }

    def evaluate_generation(self, query: str, context: str, query_metadata: Dict) -> Dict[str, Any]:
        """
        Step 4: Evaluate LLM Generation
        Tests quality of final answer generation
        """
        start_time = time.time()

        # Generate response using Ollama
        full_prompt = f"""Based on the following email context, please answer the question.

Context:
{context}

Question: {query}

Answer:"""

        try:
            response = requests.post(
                "http://localhost:11434/api/generate",
                json={
                    "model": "llama3.2:1b",
                    "prompt": full_prompt,
                    "stream": False
                },
                timeout=60
            )

            if response.status_code == 200:
                answer = response.json().get('response', 'No response generated')
                llm_available = True
            else:
                answer = f"[LLM Error: {response.status_code}]"
                llm_available = False

        except Exception as e:
            answer = f"[LLM Not Available: {str(e)}]"
            llm_available = False

        generation_time = time.time() - start_time

        # Evaluate answer quality
        answer_metrics = self._assess_answer_quality(answer, query_metadata)
        answer_metrics["generation_time_ms"] = generation_time * 1000
        answer_metrics["answer_length"] = len(answer)
        answer_metrics["llm_available"] = llm_available

        return {
            "answer": answer,
            "metrics": answer_metrics
        }

    def _assess_answer_quality(self, answer: str, query_metadata: Dict) -> Dict[str, Any]:
        """Assess quality of generated answer"""
        metrics = {}

        # Check for expected keywords in answer
        expected_keywords = query_metadata.get("expected_keywords", [])
        answer_lower = answer.lower()

        keyword_matches = sum(1 for kw in expected_keywords if kw.lower() in answer_lower)
        metrics["keyword_coverage"] = keyword_matches / len(expected_keywords) if expected_keywords else 0

        # Check answer completeness
        metrics["is_complete"] = len(answer) > 50 and not answer.startswith("[LLM")

        # Check if answer is grounded (references context)
        grounding_indicators = ["according to", "based on", "shows", "indicates", "reports", "from"]
        metrics["appears_grounded"] = any(indicator in answer_lower for indicator in grounding_indicators)

        return metrics

    def run_evaluation(self, query_item: Dict[str, Any]) -> Dict[str, Any]:
        """Run complete evaluation for a single query"""

        query = query_item["query"]
        query_id = query_item["query_id"]

        # Step 1: Retrieval
        retrieval_result = self.evaluate_retrieval(query, query_item)

        # Step 2: Ranking
        ranking_metrics = self.evaluate_ranking(retrieval_result["retrieved_docs"], query_item)

        # Step 3: Context Generation
        context_result = self.evaluate_context_generation(retrieval_result["retrieved_docs"])

        # Step 4: Answer Generation
        generation_result = self.evaluate_generation(query, context_result["context"], query_item)

        # Combine all results
        evaluation_result = {
            "query_id": query_id,
            "query": query,
            "category": query_item["category"],
            "difficulty": query_item["difficulty"],
            "retrieval": {
                "docs": retrieval_result["retrieved_docs"],
                "metrics": retrieval_result["metrics"]
            },
            "ranking": ranking_metrics,
            "context": {
                "text": context_result["context"][:500] + "..." if len(context_result["context"]) > 500 else context_result["context"],
                "metrics": context_result["metrics"]
            },
            "generation": {
                "answer": generation_result["answer"],
                "metrics": generation_result["metrics"]
            },
            "overall_metrics": self._calculate_overall_score(
                retrieval_result["metrics"],
                ranking_metrics,
                context_result["metrics"],
                generation_result["metrics"]
            )
        }

        return evaluation_result

    def _calculate_overall_score(self, retrieval_m, ranking_m, context_m, generation_m) -> Dict[str, Any]:
        """Calculate overall pipeline performance score"""

        scores = {}

        # Retrieval score (0-100)
        retrieval_score = 0
        if retrieval_m.get("meets_min_docs"):
            retrieval_score += 25
        if retrieval_m.get("has_expected_company"):
            retrieval_score += 25
        if retrieval_m.get("has_expected_doc_type"):
            retrieval_score += 25
        if retrieval_m.get("email_diversity", 0) >= 3:
            retrieval_score += 25
        scores["retrieval_score"] = retrieval_score

        # Ranking score (0-100)
        ranking_score = 0
        if ranking_m.get("top_score", 0) > 0.5:
            ranking_score += 50
        ranking_score += int(ranking_m.get("keyword_coverage_top3", 0) * 50)
        scores["ranking_score"] = ranking_score

        # Context score (0-100)
        context_score = 0
        if context_m.get("num_sources", 0) >= 3:
            context_score += 50
        if context_m.get("avg_relevance", 0) > 0.3:
            context_score += 50
        scores["context_score"] = context_score

        # Generation score (0-100)
        generation_score = 0
        if generation_m.get("llm_available"):
            generation_score += 25
        if generation_m.get("is_complete"):
            generation_score += 25
        generation_score += int(generation_m.get("keyword_coverage", 0) * 25)
        if generation_m.get("appears_grounded"):
            generation_score += 25
        scores["generation_score"] = generation_score

        # Overall pipeline score
        scores["overall_score"] = sum(scores.values()) / 4

        return scores

    def generate_report(self, all_results: List[Dict[str, Any]]) -> Dict[str, Any]:
        """Generate comprehensive evaluation report"""

        report = {
            "evaluation_timestamp": datetime.now().isoformat(),
            "total_queries": len(all_results),
            "summary": {},
            "by_category": {},
            "by_difficulty": {},
            "detailed_results": all_results
        }

        # Calculate summary metrics
        avg_retrieval_time = sum(r["retrieval"]["metrics"]["retrieval_time_ms"] for r in all_results) / len(all_results)
        avg_generation_time = sum(r["generation"]["metrics"]["generation_time_ms"] for r in all_results) / len(all_results)
        avg_overall_score = sum(r["overall_metrics"]["overall_score"] for r in all_results) / len(all_results)

        report["summary"] = {
            "avg_retrieval_time_ms": avg_retrieval_time,
            "avg_generation_time_ms": avg_generation_time,
            "avg_total_time_ms": avg_retrieval_time + avg_generation_time,
            "avg_overall_score": avg_overall_score,
            "avg_retrieval_score": sum(r["overall_metrics"]["retrieval_score"] for r in all_results) / len(all_results),
            "avg_ranking_score": sum(r["overall_metrics"]["ranking_score"] for r in all_results) / len(all_results),
            "avg_context_score": sum(r["overall_metrics"]["context_score"] for r in all_results) / len(all_results),
            "avg_generation_score": sum(r["overall_metrics"]["generation_score"] for r in all_results) / len(all_results),
        }

        # Group by category
        by_category = defaultdict(list)
        for result in all_results:
            by_category[result["category"]].append(result["overall_metrics"]["overall_score"])

        report["by_category"] = {
            cat: {
                "count": len(scores),
                "avg_score": sum(scores) / len(scores)
            }
            for cat, scores in by_category.items()
        }

        # Group by difficulty
        by_difficulty = defaultdict(list)
        for result in all_results:
            by_difficulty[result["difficulty"]].append(result["overall_metrics"]["overall_score"])

        report["by_difficulty"] = {
            diff: {
                "count": len(scores),
                "avg_score": sum(scores) / len(scores)
            }
            for diff, scores in by_difficulty.items()
        }

        return report


def main():
    print("\n" + "╔" + "═" * 78 + "╗")
    print("║" + " " * 78 + "║")
    print("║" + "RAG PIPELINE EVALUATION - GOLDEN DATASET".center(78) + "║")
    print("║" + "Testing: Retrieval → Ranking → Context → Generation".center(78) + "║")
    print("║" + " " * 78 + "║")
    print("╚" + "═" * 78 + "╝\n")

    # Load golden dataset
    golden_dir = Path("golden_dataset")
    if not golden_dir.exists():
        print("❌ Golden dataset not found!")
        print("   Please run: ./venv/bin/python3 generate_golden_dataset.py")
        sys.exit(1)

    print("=" * 80)
    print("STEP 1: Load Golden Dataset")
    print("=" * 80 + "\n")

    with open(golden_dir / "evaluation_queries.json", "r") as f:
        golden_dataset = json.load(f)

    print(f"✅ Loaded {len(golden_dataset)} evaluation queries\n")

    # Initialize evaluator
    print("=" * 80)
    print("STEP 2: Initialize RAG Pipeline")
    print("=" * 80 + "\n")

    evaluator = RAGPipelineEvaluator()
    evaluator.setup()

    # Run evaluations
    print("=" * 80)
    print("STEP 3: Run Evaluations (All Pipeline Steps)")
    print("=" * 80 + "\n")

    all_results = []
    for i, query_item in enumerate(golden_dataset, 1):
        print(f"[{i:2d}/{len(golden_dataset)}] Query: {query_item['query'][:60]}...")

        result = evaluator.run_evaluation(query_item)
        all_results.append(result)

        # Print quick metrics
        metrics = result["overall_metrics"]
        print(f"         Overall: {metrics['overall_score']:.1f}/100 | "
              f"Retrieval: {metrics['retrieval_score']}/100 | "
              f"Ranking: {metrics['ranking_score']}/100 | "
              f"Generation: {metrics['generation_score']}/100")
        print()

        # Show sample answer for first 3 queries
        if i <= 3:
            answer = result["generation"]["answer"][:200]
            print(f"         Answer: {answer}{'...' if len(result['generation']['answer']) > 200 else ''}")
            print()

    # Generate report
    print("=" * 80)
    print("STEP 4: Generate Evaluation Report")
    print("=" * 80 + "\n")

    report = evaluator.generate_report(all_results)

    # Save report
    output_dir = Path("evaluation_results")
    output_dir.mkdir(exist_ok=True)

    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    report_file = output_dir / f"rag_evaluation_{timestamp}.json"

    with open(report_file, "w") as f:
        json.dump(report, f, indent=2)

    print(f"✅ Report saved to: {report_file}\n")

    # Print summary
    print("=" * 80)
    print("EVALUATION SUMMARY")
    print("=" * 80 + "\n")

    summary = report["summary"]

    print("📊 PERFORMANCE METRICS:\n")
    print(f"   Average Retrieval Time: {summary['avg_retrieval_time_ms']:.1f}ms")
    print(f"   Average Generation Time: {summary['avg_generation_time_ms']:.1f}ms")
    print(f"   Average Total Time: {summary['avg_total_time_ms']:.1f}ms")
    print()

    print("🎯 QUALITY SCORES (0-100):\n")
    print(f"   Overall Pipeline Score: {summary['avg_overall_score']:.1f}/100")
    print(f"   ├─ Retrieval Quality: {summary['avg_retrieval_score']:.1f}/100")
    print(f"   ├─ Ranking Quality: {summary['avg_ranking_score']:.1f}/100")
    print(f"   ├─ Context Quality: {summary['avg_context_score']:.1f}/100")
    print(f"   └─ Generation Quality: {summary['avg_generation_score']:.1f}/100")
    print()

    print("📂 SCORES BY CATEGORY:\n")
    for category, data in sorted(report["by_category"].items()):
        print(f"   • {category}: {data['avg_score']:.1f}/100 ({data['count']} queries)")
    print()

    print("📊 SCORES BY DIFFICULTY:\n")
    for difficulty in ["easy", "medium", "hard"]:
        if difficulty in report["by_difficulty"]:
            data = report["by_difficulty"][difficulty]
            print(f"   • {difficulty.capitalize()}: {data['avg_score']:.1f}/100 ({data['count']} queries)")
    print()

    # Final assessment
    print("=" * 80)
    print("FINAL ASSESSMENT")
    print("=" * 80 + "\n")

    overall = summary['avg_overall_score']
    if overall >= 80:
        grade = "A - Excellent"
        assessment = "RAG pipeline performs excellently across all stages"
    elif overall >= 70:
        grade = "B - Good"
        assessment = "RAG pipeline performs well with minor improvements needed"
    elif overall >= 60:
        grade = "C - Satisfactory"
        assessment = "RAG pipeline works but needs optimization"
    else:
        grade = "D - Needs Improvement"
        assessment = "RAG pipeline requires significant improvements"

    print(f"   Overall Grade: {grade}")
    print(f"   Assessment: {assessment}")
    print()

    # Recommendations
    print("💡 RECOMMENDATIONS:\n")

    if summary['avg_retrieval_score'] < 70:
        print("   ⚠️  Improve retrieval: Consider fine-tuning embeddings or adjusting search parameters")

    if summary['avg_ranking_score'] < 70:
        print("   ⚠️  Improve ranking: Review similarity metrics and re-ranking strategies")

    if summary['avg_generation_score'] < 70:
        print("   ⚠️  Improve generation: Consider using a larger LLM or better prompts")

    if summary['avg_overall_score'] >= 70:
        print("   ✅ Pipeline is performing well! Consider scaling tests.")

    print()

    print("\n" + "╔" + "═" * 78 + "╗")
    print("║" + " " * 78 + "║")
    print("║" + "RAG PIPELINE EVALUATION COMPLETE".center(78) + "║")
    print("║" + " " * 78 + "║")
    print("╚" + "═" * 78 + "╝\n")

    print(f"📁 Full report: {report_file}")
    print()


if __name__ == "__main__":
    main()
