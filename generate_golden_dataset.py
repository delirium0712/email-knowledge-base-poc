#!/usr/bin/env python3
"""
Generate Golden Evaluation Dataset
Creates test queries with ground truth for evaluating RAG pipeline
"""

import json
from pathlib import Path
from typing import List, Dict, Any

def create_golden_dataset() -> List[Dict[str, Any]]:
    """Create evaluation dataset with queries and expected answers"""

    golden_dataset = [
        # ============================================================
        # Category 1: BUY Recommendations - Specific Company
        # ============================================================
        {
            "query_id": "Q001",
            "category": "buy_recommendations",
            "query": "What are the latest BUY recommendations for Apple?",
            "expected_keywords": ["AAPL", "BUY", "target price", "recommendation"],
            "expected_doc_types": ["ATTACHMENT", "EMAIL"],
            "ground_truth_answer": "Should find equity research reports with BUY rating for AAPL, including target prices and investment thesis",
            "difficulty": "easy",
            "retrieval_metrics": {
                "min_relevant_docs": 2,
                "expected_company": "AAPL"
            }
        },
        {
            "query_id": "Q002",
            "category": "buy_recommendations",
            "query": "Show me BUY recommendations for Tesla stock",
            "expected_keywords": ["TSLA", "BUY", "rating", "price target"],
            "expected_doc_types": ["ATTACHMENT"],
            "ground_truth_answer": "Should retrieve research reports with positive TSLA ratings and analyst commentary",
            "difficulty": "easy",
            "retrieval_metrics": {
                "min_relevant_docs": 2,
                "expected_company": "TSLA"
            }
        },

        # ============================================================
        # Category 2: Earnings Reports - Time-based
        # ============================================================
        {
            "query_id": "Q003",
            "category": "earnings_reports",
            "query": "Show me earnings reports from Q4 2024",
            "expected_keywords": ["Q4 2024", "earnings", "EPS", "revenue"],
            "expected_doc_types": ["EMAIL"],
            "ground_truth_answer": "Should find Q4 2024 earnings alerts with EPS, revenue, and guidance",
            "difficulty": "medium",
            "retrieval_metrics": {
                "min_relevant_docs": 3,
                "expected_date_range": "2024-10-01 to 2024-12-31"
            }
        },
        {
            "query_id": "Q004",
            "category": "earnings_reports",
            "query": "What were Microsoft's latest earnings results?",
            "expected_keywords": ["MSFT", "earnings", "Q4", "revenue", "EPS"],
            "expected_doc_types": ["EMAIL", "ATTACHMENT"],
            "ground_truth_answer": "Should retrieve MSFT earnings alerts with financial metrics",
            "difficulty": "easy",
            "retrieval_metrics": {
                "min_relevant_docs": 2,
                "expected_company": "MSFT"
            }
        },

        # ============================================================
        # Category 3: Financial Models - Document Type
        # ============================================================
        {
            "query_id": "Q005",
            "category": "financial_models",
            "query": "Find financial models for technology companies",
            "expected_keywords": ["DCF", "valuation", "financial model", "tech"],
            "expected_doc_types": ["ATTACHMENT"],
            "ground_truth_answer": "Should find Excel financial models for AAPL, MSFT, GOOGL, etc. with DCF analysis",
            "difficulty": "medium",
            "retrieval_metrics": {
                "min_relevant_docs": 3,
                "expected_attachment_type": "xlsx"
            }
        },
        {
            "query_id": "Q006",
            "category": "financial_models",
            "query": "Show me DCF valuation models",
            "expected_keywords": ["DCF", "discounted cash flow", "valuation", "WACC"],
            "expected_doc_types": ["ATTACHMENT"],
            "ground_truth_answer": "Should retrieve Excel files with DCF valuation models",
            "difficulty": "easy",
            "retrieval_metrics": {
                "min_relevant_docs": 2,
                "expected_attachment_type": "xlsx"
            }
        },

        # ============================================================
        # Category 4: Market Outlook - Sector-specific
        # ============================================================
        {
            "query_id": "Q007",
            "category": "market_outlook",
            "query": "What is the outlook for technology stocks?",
            "expected_keywords": ["technology", "outlook", "sector", "growth", "valuation"],
            "expected_doc_types": ["ATTACHMENT", "EMAIL"],
            "ground_truth_answer": "Should find sector reports on technology with market outlook and trends",
            "difficulty": "medium",
            "retrieval_metrics": {
                "min_relevant_docs": 3,
                "expected_sector": "Technology"
            }
        },
        {
            "query_id": "Q008",
            "category": "market_outlook",
            "query": "Find market commentary on the energy sector",
            "expected_keywords": ["energy", "sector", "oil", "market", "outlook"],
            "expected_doc_types": ["ATTACHMENT"],
            "ground_truth_answer": "Should retrieve market commentary and sector reports on energy companies",
            "difficulty": "medium",
            "retrieval_metrics": {
                "min_relevant_docs": 2,
                "expected_sector": "Energy"
            }
        },

        # ============================================================
        # Category 5: Analyst Reports - Specific Analyst/Bank
        # ============================================================
        {
            "query_id": "Q009",
            "category": "analyst_reports",
            "query": "Show me reports from Goldman Sachs analysts",
            "expected_keywords": ["Goldman Sachs", "analyst", "research"],
            "expected_doc_types": ["EMAIL", "ATTACHMENT"],
            "ground_truth_answer": "Should find emails from Goldman Sachs analysts with research reports",
            "difficulty": "easy",
            "retrieval_metrics": {
                "min_relevant_docs": 3,
                "expected_sender_domain": "gs.com"
            }
        },
        {
            "query_id": "Q010",
            "category": "analyst_reports",
            "query": "Find Morgan Stanley equity research",
            "expected_keywords": ["Morgan Stanley", "equity research", "analyst"],
            "expected_doc_types": ["EMAIL", "ATTACHMENT"],
            "ground_truth_answer": "Should retrieve Morgan Stanley analyst emails and research attachments",
            "difficulty": "easy",
            "retrieval_metrics": {
                "min_relevant_docs": 3,
                "expected_sender_domain": "morganstanley.com"
            }
        },

        # ============================================================
        # Category 6: Investment Thesis - Complex Reasoning
        # ============================================================
        {
            "query_id": "Q011",
            "category": "investment_thesis",
            "query": "What are the key investment risks for Amazon?",
            "expected_keywords": ["AMZN", "risks", "investment", "challenges"],
            "expected_doc_types": ["ATTACHMENT"],
            "ground_truth_answer": "Should find investment memos or research reports discussing AMZN risks and challenges",
            "difficulty": "hard",
            "retrieval_metrics": {
                "min_relevant_docs": 2,
                "expected_company": "AMZN"
            }
        },
        {
            "query_id": "Q012",
            "category": "investment_thesis",
            "query": "Why should I invest in Nvidia according to analyst reports?",
            "expected_keywords": ["NVDA", "investment thesis", "growth", "AI", "opportunities"],
            "expected_doc_types": ["ATTACHMENT"],
            "ground_truth_answer": "Should retrieve research reports with NVDA investment thesis, growth drivers, and opportunities",
            "difficulty": "hard",
            "retrieval_metrics": {
                "min_relevant_docs": 2,
                "expected_company": "NVDA"
            }
        },

        # ============================================================
        # Category 7: Price Targets - Specific Metrics
        # ============================================================
        {
            "query_id": "Q013",
            "category": "price_targets",
            "query": "What are the price targets for Meta Platforms?",
            "expected_keywords": ["META", "price target", "target price", "valuation"],
            "expected_doc_types": ["ATTACHMENT", "EMAIL"],
            "ground_truth_answer": "Should find research reports with META price targets from analysts",
            "difficulty": "easy",
            "retrieval_metrics": {
                "min_relevant_docs": 2,
                "expected_company": "META"
            }
        },
        {
            "query_id": "Q014",
            "category": "price_targets",
            "query": "Show me analyst price targets above $200",
            "expected_keywords": ["price target", "valuation", "upside"],
            "expected_doc_types": ["ATTACHMENT"],
            "ground_truth_answer": "Should retrieve research reports with price targets >$200 (AAPL, MSFT, GOOGL, etc.)",
            "difficulty": "hard",
            "retrieval_metrics": {
                "min_relevant_docs": 3,
                "requires_numerical_reasoning": True
            }
        },

        # ============================================================
        # Category 8: Portfolio Recommendations - Multi-document
        # ============================================================
        {
            "query_id": "Q015",
            "category": "portfolio_recommendations",
            "query": "Which stocks should I add to my portfolio based on recent recommendations?",
            "expected_keywords": ["BUY", "recommendation", "portfolio", "add"],
            "expected_doc_types": ["ATTACHMENT", "EMAIL"],
            "ground_truth_answer": "Should aggregate BUY recommendations across multiple research reports",
            "difficulty": "hard",
            "retrieval_metrics": {
                "min_relevant_docs": 5,
                "requires_aggregation": True
            }
        },
        {
            "query_id": "Q016",
            "category": "portfolio_recommendations",
            "query": "What are the top rated stocks in the healthcare sector?",
            "expected_keywords": ["healthcare", "BUY", "rating", "recommendation"],
            "expected_doc_types": ["ATTACHMENT"],
            "ground_truth_answer": "Should find research reports on healthcare companies with positive ratings",
            "difficulty": "medium",
            "retrieval_metrics": {
                "min_relevant_docs": 2,
                "expected_sector": "Healthcare"
            }
        },

        # ============================================================
        # Category 9: Regulatory & News - Event-driven
        # ============================================================
        {
            "query_id": "Q017",
            "category": "regulatory_news",
            "query": "Find news about regulatory changes affecting tech companies",
            "expected_keywords": ["regulatory", "regulation", "tech", "compliance"],
            "expected_doc_types": ["EMAIL", "ATTACHMENT"],
            "ground_truth_answer": "Should retrieve market commentary on regulatory impacts to technology sector",
            "difficulty": "medium",
            "retrieval_metrics": {
                "min_relevant_docs": 2,
                "expected_sector": "Technology"
            }
        },
        {
            "query_id": "Q018",
            "category": "regulatory_news",
            "query": "What market events impacted stock prices recently?",
            "expected_keywords": ["market", "impact", "event", "price"],
            "expected_doc_types": ["EMAIL", "ATTACHMENT"],
            "ground_truth_answer": "Should find market commentary and earnings alerts discussing price movements",
            "difficulty": "medium",
            "retrieval_metrics": {
                "min_relevant_docs": 3,
                "requires_temporal_reasoning": True
            }
        },

        # ============================================================
        # Category 10: Comparative Analysis - Cross-document
        # ============================================================
        {
            "query_id": "Q019",
            "category": "comparative_analysis",
            "query": "Compare investment recommendations for Apple vs Microsoft",
            "expected_keywords": ["AAPL", "MSFT", "comparison", "recommendation", "rating"],
            "expected_doc_types": ["ATTACHMENT"],
            "ground_truth_answer": "Should retrieve research reports for both AAPL and MSFT to enable comparison",
            "difficulty": "hard",
            "retrieval_metrics": {
                "min_relevant_docs": 4,
                "expected_companies": ["AAPL", "MSFT"],
                "requires_comparison": True
            }
        },
        {
            "query_id": "Q020",
            "category": "comparative_analysis",
            "query": "Which has better growth prospects: Tesla or traditional automakers?",
            "expected_keywords": ["TSLA", "growth", "automotive", "prospects"],
            "expected_doc_types": ["ATTACHMENT"],
            "ground_truth_answer": "Should find research discussing TSLA growth and competitive positioning",
            "difficulty": "hard",
            "retrieval_metrics": {
                "min_relevant_docs": 2,
                "expected_company": "TSLA",
                "requires_reasoning": True
            }
        },
    ]

    return golden_dataset


def generate_dataset_statistics(dataset: List[Dict[str, Any]]) -> Dict[str, Any]:
    """Generate statistics about the evaluation dataset"""

    categories = {}
    difficulty_levels = {"easy": 0, "medium": 0, "hard": 0}

    for item in dataset:
        # Count by category
        category = item["category"]
        categories[category] = categories.get(category, 0) + 1

        # Count by difficulty
        difficulty = item["difficulty"]
        difficulty_levels[difficulty] += 1

    stats = {
        "total_queries": len(dataset),
        "categories": categories,
        "difficulty_distribution": difficulty_levels,
        "evaluation_dimensions": [
            "Retrieval Accuracy (Are correct documents retrieved?)",
            "Ranking Quality (Are most relevant docs ranked highest?)",
            "Answer Quality (Is LLM response accurate and grounded?)",
            "Keyword Coverage (Does response include expected keywords?)",
            "Document Type Coverage (Are correct doc types retrieved?)",
            "Semantic Understanding (Does system understand query intent?)"
        ]
    }

    return stats


def save_golden_dataset():
    """Save golden dataset to file"""

    print("=" * 80)
    print("GENERATING GOLDEN EVALUATION DATASET")
    print("=" * 80 + "\n")

    # Create dataset
    dataset = create_golden_dataset()
    stats = generate_dataset_statistics(dataset)

    # Create output directory
    output_dir = Path("golden_dataset")
    output_dir.mkdir(exist_ok=True)

    # Save dataset
    dataset_file = output_dir / "evaluation_queries.json"
    with open(dataset_file, "w") as f:
        json.dump(dataset, f, indent=2)

    # Save statistics
    stats_file = output_dir / "dataset_statistics.json"
    with open(stats_file, "w") as f:
        json.dump(stats, f, indent=2)

    # Print summary
    print("✅ Golden Dataset Created!\n")
    print(f"📊 DATASET STATISTICS:")
    print(f"   Total queries: {stats['total_queries']}")
    print()

    print(f"   Queries by Category:")
    for category, count in sorted(stats['categories'].items()):
        print(f"      • {category}: {count}")
    print()

    print(f"   Queries by Difficulty:")
    for difficulty, count in sorted(stats['difficulty_distribution'].items()):
        print(f"      • {difficulty.capitalize()}: {count}")
    print()

    print(f"   Evaluation Dimensions:")
    for dimension in stats['evaluation_dimensions']:
        print(f"      ✓ {dimension}")
    print()

    print(f"📁 Files saved:")
    print(f"   • {dataset_file}")
    print(f"   • {stats_file}")
    print()

    # Print sample queries
    print("=" * 80)
    print("SAMPLE EVALUATION QUERIES")
    print("=" * 80 + "\n")

    for item in dataset[:5]:
        print(f"Query ID: {item['query_id']}")
        print(f"Category: {item['category']}")
        print(f"Difficulty: {item['difficulty']}")
        print(f"Query: \"{item['query']}\"")
        print(f"Expected Keywords: {', '.join(item['expected_keywords'][:3])}")
        print(f"Ground Truth: {item['ground_truth_answer']}")
        print()

    print(f"... and {len(dataset) - 5} more queries")
    print()

    print("=" * 80)
    print("✅ Golden dataset ready for RAG pipeline evaluation!")
    print("=" * 80)
    print()

    print("Next step:")
    print("  Run evaluation: ./venv/bin/python3 evaluate_rag_pipeline.py")
    print()


if __name__ == "__main__":
    save_golden_dataset()
