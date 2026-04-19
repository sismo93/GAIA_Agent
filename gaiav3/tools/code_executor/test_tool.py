#!/usr/bin/env python3
"""
Test script for the Code Executor Tool interface.
"""

import asyncio
import sys
import os

# Add parent directory to path to import the tool
sys.path.append(os.path.dirname(os.path.dirname(__file__)))

from code_executor import CodeExecutorTool


async def test_code_executor():
    """Test the Code Executor tool interface."""
    
    # Set the base URL (adjust if needed)
    os.environ["CODE_EXECUTOR_BASE_URL"] = "http://localhost:9313"
    
    # Create tool instance
    tool = CodeExecutorTool()
    
    print("="*50)
    print("Testing Code Executor Tool Interface")
    print("="*50)
    
    # Test 1: Health Check
    print("\n1. Testing health check...")
    health = await tool.check_health()
    print(f"Health Status: {health}")
    
    # Test 2: Simple Calculation
    print("\n2. Testing simple calculation...")
    result = await tool.calculate("2 ** 10")
    print(f"2^10 = {result}")
    
    # Test 3: Execute Code
    print("\n3. Testing code execution...")
    code = """
import math
radius = 5
area = math.pi * radius ** 2
circumference = 2 * math.pi * radius
print(f"Circle with radius {radius}:")
print(f"Area: {area:.2f}")
print(f"Circumference: {circumference:.2f}")
"""
    result = await tool.execute(code, return_plots=False)
    print(f"Status: {result.get('status')}")
    print(f"Output:\n{result.get('output')}")
    if result.get('variables'):
        print(f"Variables: {list(result.get('variables', {}).keys())}")
    
    # Test 4: Data Analysis
    print("\n4. Testing data analysis...")
    csv_data = """name,age,salary
John,30,50000
Jane,25,45000
Bob,35,60000
Alice,28,52000"""
    
    result = await tool.analyze_data(csv_data, analysis_type="summary")
    print(f"Status: {result.get('status')}")
    print(f"Analysis Output:\n{result.get('output')}")
    
    # Test 5: Plot Generation
    print("\n5. Testing plot generation...")
    result = await tool.generate_plot(
        plot_type="line",
        data={
            'title': 'Sine Wave',
            'xlabel': 'X',
            'ylabel': 'sin(x)'
        }
    )
    print(f"Status: {result.get('status')}")
    if result.get('plots'):
        print(f"Number of plots generated: {len(result['plots'])}")
        print("Plot data available (base64 encoded)")
        
        # Optionally save the plot
        # tool.save_plot(result['plots'][0], 'test_plot.png')
        # print("Plot saved as test_plot.png")
    
    # Test 6: Get Examples
    print("\n6. Testing get examples...")
    examples = await tool.get_examples()
    if examples.get('examples'):
        print(f"Number of examples available: {len(examples['examples'])}")
        for example in examples['examples'][:3]:
            print(f"  - {example['name']}: {example['description']}")
    
    # Test 7: Error Handling
    print("\n7. Testing error handling...")
    code_with_error = """
print("Before error")
x = 1 / 0  # This will cause an error
print("After error")
"""
    result = await tool.execute(code_with_error)
    print(f"Status: {result.get('status')}")
    if result.get('error'):
        print(f"Error caught: {result.get('error')[:100]}...")
    
    print("\n" + "="*50)
    print("All tests completed!")
    print("="*50)


async def test_functional_interface():
    """Test the functional interface."""
    print("\n" + "="*50)
    print("Testing Functional Interface")
    print("="*50)
    
    # Import the functional interface
    import code_executor
    
    # Test simple execution
    print("\n1. Testing functional execute...")
    result = await code_executor.execute("print('Hello from functional interface!')")
    print(f"Result: {result.get('output')}")
    
    # Test calculate
    print("\n2. Testing functional calculate...")
    result = await code_executor.calculate("sum(range(1, 101))")
    print(f"Sum of 1-100: {result}")
    
    print("\nFunctional interface tests completed!")


if __name__ == "__main__":
    # Run the tests
    asyncio.run(test_code_executor())
    
    # Also test the functional interface
    asyncio.run(test_functional_interface())
