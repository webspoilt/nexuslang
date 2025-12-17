"""
NexusLang Example Programs
Demonstrates language features across different domains
"""

# Example 1: Basic arithmetic and functions
SIMPLE_CALC = """
module calculator {
    func add(a: Int, b: Int) -> Int {
        return a + b
    }
    
    func multiply(a: Int, b: Int) -> Int {
        return a * b
    }
    
    func main() -> Void {
        let x = 10
        let y = 5
        let sum = add(x, y)
        let product = multiply(x, y)
        print("Sum:", sum, "Product:", product)
        return sum + product
    }
}
"""

# Example 2: Control flow and loops
LOOP_DEMO = """
module loops {
    func fibonacci(n: Int) -> Int {
        if n <= 1 {
            return n
        }
        return fibonacci(n - 1) + fibonacci(n - 2)
    }
    
    func factorial(n: Int) -> Int {
        if n <= 1 {
            return 1
        }
        return n * factorial(n - 1)
    }
    
    func main() -> Void {
        print("Fibonacci sequence:")
        let i = 0
        while i < 10 {
            print("F(", i, ") =", fibonacci(i))
            i = i + 1
        }
        
        print("\\nFactorial calculation:")
        let num = 5
        let result = factorial(num)
        print(num, "! =", result)
        
        return result
    }
}
"""

# Example 3: Arrays and data structures
ARRAY_DEMO = """
module arrays {
    func main() -> Void {
        let numbers = [1, 2, 3, 4, 5, 6, 7, 8, 9, 10]
        let count = len(numbers)
        let sum = 0
        
        print("Array:", numbers)
        print("Length:", count)
        
        // Calculate sum using for loop
        for n in numbers {
            sum = sum + n
        }
        print("Sum:", sum)
        
        // Calculate average
        let average = sum / count
        print("Average:", average)
        
        // Create doubled array
        let doubled = []
        for n in numbers {
            doubled = doubled + [n * 2]
        }
        print("Doubled:", doubled)
        
        return sum
    }
}
"""

# Example 4: String operations
STRING_DEMO = """
module strings {
    func reverse_string(s: String) -> String {
        let result = ""
        for i in range(len(s)) {
            let char = s[len(s) - 1 - i]
            result = result + char
        }
        return result
    }
    
    func is_palindrome(s: String) -> Bool {
        return s == reverse_string(s)
    }
    
    func main() -> Void {
        let text = "Hello, NexusLang!"
        let reversed = reverse_string(text)
        
        print("Original:", text)
        print("Reversed:", reversed)
        
        let palindrome1 = "racecar"
        let palindrome2 = "hello"
        
        print("'", palindrome1, "' is palindrome:", is_palindrome(palindrome1))
        print("'", palindrome2, "' is palindrome:", is_palindrome(palindrome2))
        
        let combined = text + " Reverse: " + reversed
        print(combined)
        
        return len(combined)
    }
}
"""

# Example 5: Mathematical computations
MATH_DEMO = """
module math {
    func is_prime(n: Int) -> Bool {
        if n < 2 {
            return false
        }
        if n == 2 {
            return true
        }
        if n % 2 == 0 {
            return false
        }
        
        let i = 3
        while i * i <= n {
            if n % i == 0 {
                return false
            }
            i = i + 2
        }
        return true
    }
    
    func prime_numbers(limit: Int) -> Array {
        let primes = []
        for n in range(2, limit + 1) {
            if is_prime(n) {
                primes = primes + [n]
            }
        }
        return primes
    }
    
    func main() -> Void {
        let limit = 50
        let primes = prime_numbers(limit)
        
        print("Prime numbers up to", limit, ":")
        print(primes)
        print("Count:", len(primes))
        
        // Sum of primes
        let sum = 0
        for p in primes {
            sum = sum + p
        }
        print("Sum of primes:", sum)
        
        return sum
    }
}
"""

# Example 6: AI Domain Simulation (Simplified)
AI_DEMO = """
module ai_simulation {
    // Simplified neural network simulation
    func sigmoid(x: Float) -> Float {
        return 1.0 / (1.0 + 2.71828) // Approximation
    }
    
    func dot_product(a: Array, b: Array) -> Float {
        if len(a) != len(b) {
            return 0.0
        }
        
        let sum = 0.0
        for i in range(len(a)) {
            sum = sum + a[i] * b[i]
        }
        return sum
    }
    
    func neural_layer(inputs: Array, weights: Array, bias: Float) -> Float {
        let output = dot_product(inputs, weights) + bias
        return sigmoid(output)
    }
    
    func main() -> Void {
        // Simulate a simple perceptron
        let inputs = [0.5, 0.3, 0.8]
        let weights = [0.7, -0.2, 0.5]
        let bias = 0.1
        
        let output = neural_layer(inputs, weights, bias)
        
        print("Neural Network Simulation:")
        print("Inputs:", inputs)
        print("Weights:", weights)
        print("Bias:", bias)
        print("Output:", output)
        
        // Binary classification
        let prediction = output > 0.5
        print("Prediction (class 1):", prediction)
        
        return output
    }
}
"""

# Example 7: Quantum Computing Simulation (Conceptual)
QUANTUM_DEMO = """
module quantum {
    // Conceptual quantum operations
    func hadamard_gate(qubit: Float) -> Array {
        // Simplified H-gate simulation
        let zero = (qubit + 1.0) / 2.0
        let one = (1.0 - qubit) / 2.0
        return [zero, one]
    }
    
    func cnot_gate(control: Array, target: Array) -> Array {
        // Simplified CNOT gate
        return [control[0], control[0] * target[1] + control[1] * target[0]]
    }
    
    func quantum_search(items: Array, target: Int) -> Int {
        // Simplified Grover's algorithm concept
        let n = len(items)
        let iterations = 0
        
        // Mark target
        for i in range(n) {
            if items[i] == target {
                iterations = i
                break
            }
        }
        
        return iterations
    }
    
    func main() -> Void {
        print("Quantum Computing Simulation:")
        
        // Qubit state
        let qubit = 0.0
        let superposition = hadamard_gate(qubit)
        print("Qubit superposition:", superposition)
        
        // Multi-qubit system
        let qubits = [0.0, 0.0, 0.0]
        let final_state = qubits
        
        for i in range(len(qubits)) {
            final_state[i] = hadamard_gate(qubits[i])[0]
        }
        print("3-qubit state:", final_state)
        
        // Quantum search simulation
        let database = [1, 2, 3, 4, 5, 6, 7, 8]
        let target = 6
        let steps = quantum_search(database, target)
        
        print("Searching for", target, "in database:", database)
        print("Found in", steps + 1, "iterations")
        
        return steps
    }
}
"""

# Example 8: Embedded Systems Simulation
EMBEDDED_DEMO = """
module embedded {
    // Simulated hardware interface
    func read_sensor() -> Int {
        // Simulate sensor reading
        return 42
    }
    
    func control_servo(angle: Int) -> Void {
        print("Servo moved to", angle, "degrees")
    }
    
    func led_control(state: Bool) -> Void {
        if state {
            print("LED: ON")
        } else {
            print("LED: OFF")
        }
    }
    
    func pwm_write(pin: Int, value: Int) -> Void {
        let percentage = (value * 100) / 255
        print("PWM pin", pin, ":", percentage, "%")
    }
    
    func main() -> Void {
        print("Embedded Systems Simulation:")
        print("System initialization...")
        
        // Read sensor
        let sensor_value = read_sensor()
        print("Sensor value:", sensor_value)
        
        // Control LED based on sensor
        let led_state = sensor_value > 50
        led_control(led_state)
        
        // Servo control
        control_servo(90)
        
        // PWM output
        pwm_write(9, 128)  // 50% duty cycle
        
        // Simple control loop
        let threshold = 30
        let count = 0
        while count < 5 {
            let reading = read_sensor()
            let servo_angle = reading
            control_servo(servo_angle)
            count = count + 1
        }
        
        print("System shutdown")
        return sensor_value
    }
}
"""

# Example 9: Web Component Simulation
WEB_DEMO = """
module web_component {
    // Simulated web component
    func create_counter(initial: Int) -> Array {
        return [initial, 0] // [count, clicks]
    }
    
    func increment_counter(counter: Array) -> Array {
        return [counter[0] + 1, counter[1] + 1]
    }
    
    func reset_counter(counter: Array) -> Array {
        return [0, counter[1]]
    }
    
    func render_html(counter: Array) -> String {
        let count = counter[0]
        let clicks = counter[1]
        return "<div><h1>Count: " + str(count) + "</h1><p>Clicks: " + str(clicks) + "</p></div>"
    }
    
    func handle_event(counter: Array, event: String) -> Array {
        if event == "click" {
            return increment_counter(counter)
        } else if event == "reset" {
            return reset_counter(counter)
        } else {
            return counter
        }
    }
    
    func main() -> Void {
        print("Web Component Simulation:")
        
        let counter = create_counter(0)
        print("Initial state:", counter)
        
        // Simulate user interactions
        let events = ["click", "click", "click", "reset", "click"]
        
        for event in events {
            counter = handle_event(counter, event)
            let html = render_html(counter)
            print("Event:", event, "->", html)
        }
        
        return counter[0]
    }
}
"""

# Example 10: Complex Algorithm Implementation
COMPLEX_ALGO = """
module algorithms {
    func quicksort(arr: Array) -> Array {
        if len(arr) <= 1 {
            return arr
        }
        
        let pivot = arr[0]
        let left = []
        let right = []
        
        for i in range(1, len(arr)) {
            if arr[i] < pivot {
                left = left + [arr[i]]
            } else {
                right = right + [arr[i]]
            }
        }
        
        return quicksort(left) + [pivot] + quicksort(right)
    }
    
    func binary_search(arr: Array, target: Int) -> Int {
        let left = 0
        let right = len(arr) - 1
        
        while left <= right {
            let mid = (left + right) / 2
            if arr[mid] == target {
                return mid
            } else if arr[mid] < target {
                left = mid + 1
            } else {
                right = mid - 1
            }
        }
        
        return -1
    }
    
    func fibonacci_iterative(n: Int) -> Int {
        if n <= 1 {
            return n
        }
        
        let prev = 0
        let curr = 1
        
        let i = 2
        while i <= n {
            let temp = curr
            curr = curr + prev
            prev = temp
            i = i + 1
        }
        
        return curr
    }
    
    func main() -> Void {
        print("Complex Algorithm Demonstration:");
        
        // Sorting algorithm
        let unsorted = [64, 34, 25, 12, 22, 11, 90]
        let sorted = quicksort(unsorted)
        print("Original:", unsorted)
        print("Sorted:", sorted)
        
        // Search algorithm
        let target = 25
        let index = binary_search(sorted, target)
        print("Found", target, "at index:", index)
        
        // Fibonacci
        let fib_n = 10
        let fib_result = fibonacci_iterative(fib_n)
        print("Fibonacci(", fib_n, "):", fib_result)
        
        return sorted[len(sorted) - 1] // Return largest element
    }
}
"""


# Example 11: Domain-Agnostic Hello World
HELLO_WORLD = """
module hello_world {
    func greet(name: String) -> String {
        return "Hello, " + name + "!"
    }
    
    func main() -> Void {
        let names = ["Alice", "Bob", "Charlie", "NexusLang"]
        
        print("🌍 Hello World from NexusLang!")
        print("Multi-domain universal programming language")
        print()
        
        for name in names {
            let greeting = greet(name)
            print(greeting)
        }
        
        print()
        print("✨ Features demonstrated:")
        print("  - Functions and return values")
        print("  - String operations and concatenation")
        print("  - Array iteration")
        print("  - Control flow")
        print("  - Type inference")
        
        return len(names)
    }
}
"""


EXAMPLE_PROGRAMS = {
    "01_hello_world": HELLO_WORLD,
    "02_simple_calc": SIMPLE_CALC,
    "03_loops": LOOP_DEMO,
    "04_arrays": ARRAY_DEMO,
    "05_strings": STRING_DEMO,
    "06_math": MATH_DEMO,
    "07_ai": AI_DEMO,
    "08_quantum": QUANTUM_DEMO,
    "09_embedded": EMBEDDED_DEMO,
    "10_web": WEB_DEMO,
    "11_complex": COMPLEX_ALGO,
}


def create_example_file(name: str, source: str, filename: str) -> str:
    """Create an example file with the given source code"""
    with open(filename, 'w') as f:
        f.write(source)
    return filename


def create_all_examples():
    """Create all example files in the examples directory"""
    import os
    
    os.makedirs('/workspace/nexuslang/examples', exist_ok=True)
    
    created_files = []
    for name, source in EXAMPLE_PROGRAMS.items():
        filename = f'/workspace/nexuslang/examples/{name}.nx'
        create_example_file(name, source, filename)
        created_files.append(filename)
        print(f"Created {filename}")
    
    return created_files


if __name__ == "__main__":
    print("Creating NexusLang example programs...")
    created_files = create_all_examples()
    print(f"\nCreated {len(created_files)} example files in /workspace/nexuslang/examples/")
    
    print("\nExample programs:")
    for filename in created_files:
        print(f"  - {filename}")
    
    print("\nTo run an example:")
    print("  python -m src.nexuslang examples/01_hello_world.nx")