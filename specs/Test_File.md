"What is a list comprehension in Python?"

A list comprehension is a concise way to create lists in Python. Instead of writing a loop, you can write the expression and condition in a single line: squares = [x**2 for x in range(10)]. This creates a list of squares from 0 to 81.

"Can you show filtering with a list comprehension?"

Sure! You can add an if clause to filter elements: even_squares = [x**2 for x in range(10) if x % 2 == 0]. Only even numbers are squared and included in the result.

"What about nested list comprehensions?"

Nested list comprehensions let you flatten or combine multiple iterables. The outer loop comes first, then the inner loop.
