#!/usr/bin/env python3
"""
Test file for the Rank Data tool.

This module contains test cases for the rank_data functionality,
including the examples moved from rank_data_tool.py.
"""

import json
import asyncio
from typing import Any

# Import the modules to test
from rank_data import rank_data


async def test_thailand_cities_ranking():
    """Test case for ranking Thai cities from web snippets."""
    print("=== Test 1: Thailand Cities Ranking ===")
    
    # Example: User wants to find top cities in Thailand from a list of search snippets
    example_prompt_for_task = """
From the provided SOURCE CONTEXT DATA (which are snippets from web pages),
please identify all mentions of city names located in Thailand.
Once you have a list of unique Thai city names, rank them to determine the top 3 best cities for tourists.
If no explicit scoring is available in the source data for tourists, use your general knowledge to infer scores.
"""

    example_source_context_data = [
        {"snippet_id": 1, "content": "Discover Bangkok, a city of contrasts with vibrant street life and serene temples. Many tourists also love Chiang Mai for its mountains and culture."},
        {"snippet_id": 2, "content": "Phuket offers stunning beaches and is a top destination. Pattaya is known for its nightlife, but may not be for everyone. Krabi is great for nature lovers."},
        {"snippet_id": 3, "content": "Considering a trip to Thailand? Don't miss Bangkok's Grand Palace. For a quieter experience, Hua Hin is a popular beach resort town."},
        {"snippet_id": 4, "content": "The best Thai islands include Koh Samui and Koh Lanta. For cities, Chiang Rai offers a unique experience near the Golden Triangle."}
    ]

    example_ranking_criteria = {
        "factors_for_tourists": [
            {"factor": "cultural attractions", "weight": 0.4},
            {"factor": "natural beauty_and_beaches", "weight": 0.3},
            {"factor": "accessibility_and_amenities", "weight": 0.2},
            {"factor": "safety_and_friendliness", "weight": 0.1}
        ],
        "note": "Rank higher for cities with a good balance of these factors. Aim for a top 3 list."
    }

    # Rank the data using the function interface
    result = await rank_data(
        prompt=example_prompt_for_task,
        input_data=example_source_context_data,
        criteria=example_ranking_criteria
    )

    print("Rank Data Tool (Standardized Output Format):")
    print(f"Status: {result['status']}")
    print(f"Tool: {result['tool_name']}")
    print(f"Request ID: {result['request_id']}")
    print(f"Execution Time: {result['execution_time']:.2f} seconds")

    if result["status"] == "success":
        print("\n--- LLM Task Execution Details ---")
        print(f"User Prompt for Task: {result['metadata']['user_prompt_for_task'].strip()}")
        print(f"Criteria Applied by LLM: {result['metadata']['criteria_applied_summary_by_llm']}")
        print(f"Ranking Method by LLM: {result['metadata']['ranking_method_summary_by_llm']}")

        print("\n--- Identified and Ranked Items ---")
        print(f"Items Identified for Ranking by LLM: {result['data']['items_identified_for_ranking']}")
        print(f"Overall Ranking Summary by LLM: {result['data']['overall_ranking_summary']}")

        print("\nTop Ranked Items:")
        for i, item_detail in enumerate(result["data"]["ranked_items"], 1):
            print(f"{i}. Item: {item_detail.get('item')}")
            print(f"   Rank: {item_detail.get('rank')}, Score: {item_detail.get('score')}")
            print(f"   Explanation: {item_detail.get('explanation')}")
            if i >= 3 and result['metadata']['ranked_items_count'] > 3: # Show top 3 if more
                print(f"   ... and {result['metadata']['ranked_items_count'] - 3} more ranked items.")
                break

    elif result["status"] == "error":
        print(f"\nError Message: {result['error']['message']}")
        if 'details' in result['error']:
            print(f"Error Details: {result['error']['details']}")

    # Save the full result to a file for inspection
    output_filename = 'test_1_thailand_cities_output.json'
    with open(output_filename, 'w', encoding='utf-8') as f:
        json.dump(result, f, indent=2, ensure_ascii=False)
    print(f"\nFull result saved to '{output_filename}'")

    return result


async def test_programming_languages_ranking():
    """Test case for ranking programming languages based on different criteria."""
    print("\n=== Test 2: Programming Languages Ranking ===")
    
    prompt = """
From the provided SOURCE CONTEXT DATA (which contains information about programming languages),
identify all programming language names mentioned.
Once you have the list of programming languages, rank them based on their suitability for beginners.
"""

    context_data = [
        {"source": "article1", "content": "Python is widely regarded as beginner-friendly due to its simple syntax. Java is also popular but has more complex syntax rules."},
        {"source": "article2", "content": "JavaScript is essential for web development but can be tricky for newcomers. C++ offers great performance but has a steep learning curve."},
        {"source": "article3", "content": "Rust provides memory safety but is quite complex. Go was designed to be simple and efficient for modern development."},
        {"source": "tutorial", "content": "Many coding bootcamps start with HTML/CSS, then move to JavaScript. Python is often recommended for data science beginners."}
    ]

    criteria = """
Rank based on beginner-friendliness considering:
- Syntax simplicity and readability
- Learning resources availability
- Community support
- Practical applications for beginners
- Error handling and debugging ease
"""

    result = await rank_data(prompt, context_data, criteria)

    print(f"Status: {result['status']}")
    print(f"Execution Time: {result['execution_time']:.2f} seconds")

    if result["status"] == "success":
        print(f"\nIdentified Languages: {result['data']['items_identified_for_ranking']}")
        print(f"Overall Summary: {result['data']['overall_ranking_summary']}")

        print("\nRanking Results:")
        for item in result["data"]["ranked_items"]:
            print(f"  {item['rank']}. {item['item']} (Score: {item['score']})")
            print(f"     {item['explanation']}")

    output_filename = 'test_2_programming_languages_output.json'
    with open(output_filename, 'w', encoding='utf-8') as f:
        json.dump(result, f, indent=2, ensure_ascii=False)
    print(f"\nFull result saved to '{output_filename}'")

    return result


async def test_simple_list_ranking():
    """Test case with a simple list of items."""
    print("\n=== Test 3: Simple Fruits Ranking ===")
    
    prompt = """
From the provided list of fruits, identify all the fruits mentioned.
Then rank them based on their nutritional value and health benefits.
"""

    context_data = [
        "apple", "banana", "orange", "strawberry", "blueberry", 
        "avocado", "spinach", "carrot", "broccoli", "chocolate"
    ]

    criteria = {
        "nutritional_factors": [
            {"factor": "vitamin_content", "weight": 0.3},
            {"factor": "antioxidants", "weight": 0.3},
            {"factor": "fiber_content", "weight": 0.2},
            {"factor": "mineral_content", "weight": 0.2}
        ],
        "note": "Focus on fruits only, exclude non-fruit items"
    }

    result = await rank_data(prompt, context_data, criteria)

    print(f"Status: {result['status']}")
    
    if result["status"] == "success":
        print(f"Identified Items: {result['data']['items_identified_for_ranking']}")
        print("\nTop 5 Ranked Items:")
        for i, item in enumerate(result["data"]["ranked_items"][:5], 1):
            print(f"  {i}. {item['item']} - Score: {item['score']}")



    return result


async def run_all_tests():
    """Run all test cases."""
    print("Starting Rank Data Tool Tests...\n")
    
    test_results = {
        "test_1_thailand_cities": None,
        "test_2_programming_languages": None,
        "test_3_fruits_ranking": None
    }

    # Run all tests
    test_results["test_1_thailand_cities"] = await test_thailand_cities_ranking()
    test_results["test_2_programming_languages"] = await test_programming_languages_ranking()
    test_results["test_3_fruits_ranking"] = await test_simple_list_ranking()

    # Summary
    print("\n" + "="*50)
    print("TEST SUMMARY")
    print("="*50)
    
    for test_name, result in test_results.items():
        if result and result.get("status") == "success":
            status = "PASSED"
        else:
            status = "FAILED"
        print(f"{test_name}: {status}")

    return test_results


if __name__ == "__main__":
    # Run the tests
    asyncio.run(run_all_tests())
