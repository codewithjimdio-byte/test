# Simple Calculator

A simple command-line calculator written in Python that performs basic arithmetic operations.

## Features

- Addition
- Subtraction
- Multiplication
- Division (with zero-division error handling)
- Interactive menu-driven interface

## Usage

Run the calculator:

```bash
python3 calculator.py
```

Follow the on-screen prompts to:
1. Select an operation (1-4)
2. Enter two numbers
3. View the result
4. Exit when done (option 5)

## Functions

- `add(a, b)` - Returns the sum of a and b
- `subtract(a, b)` - Returns a minus b
- `multiply(a, b)` - Returns the product of a and b
- `divide(a, b)` - Returns a divided by b (raises ValueError if b is 0)

## Example

```
==========================================
Simple Calculator
==========================================

Operations:
1. Add
2. Subtract
3. Multiply
4. Divide
5. Exit

Enter choice (1-5): 1
Enter first number: 10
Enter second number: 5

10.0 + 5.0 = 15.0
```
