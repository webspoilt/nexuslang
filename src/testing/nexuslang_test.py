#!/usr/bin/env python3
"""
NexusLang Testing Framework
Comprehensive testing system for NexusLang applications and libraries

Author: zeroday
Date: November 7, 2025
"""

import os
import sys
import time
import json
import traceback
import subprocess
import importlib.util
import inspect
from pathlib import Path
from typing import Dict, List, Optional, Callable, Any, Union
from dataclasses import dataclass, asdict
from enum import Enum
import re
import threading
from concurrent.futures import ThreadPoolExecutor, as_completed
import tempfile
import unittest


class TestStatus(Enum):
    """Test execution status"""
    PASSED = "PASSED"
    FAILED = "FAILED"
    SKIPPED = "SKIPPED"
    ERROR = "ERROR"


class TestType(Enum):
    """Type of test"""
    UNIT = "unit"
    INTEGRATION = "integration"
    PERFORMANCE = "performance"
    QUANTUM = "quantum"
    NEUROMORPHIC = "neuromorphic"
    AI = "ai"
    PROPERTY = "property"


@dataclass
class TestResult:
    """Individual test result"""
    name: str
    status: TestStatus
    duration: float
    message: str = ""
    error: str = ""
    traceback: str = ""
    assertions: int = 0
    metadata: Dict[str, Any] = None


@dataclass
class TestSuite:
    """Test suite containing multiple tests"""
    name: str
    description: str
    tests: List['TestCase']
    setup: Optional[Callable] = None
    teardown: Optional[Callable] = None
    test_type: TestType = TestType.UNIT


@dataclass
class CoverageReport:
    """Code coverage report"""
    total_lines: int
    covered_lines: int
    coverage_percentage: float
    missing_lines: List[int]
    file_coverage: Dict[str, Dict[str, Any]]


class TestAssertionError(Exception):
    """Exception raised when test assertion fails"""
    pass


class TestCase:
    """Base test case class for NexusLang testing"""
    
    def __init__(self, name: str, test_func: Callable, test_type: TestType = TestType.UNIT):
        self.name = name
        self.test_func = test_func
        self.test_type = test_type
        self.setup_called = False
        self.teardown_called = False
        self._assertions = []
        self._captured_output = []
        self._start_time = None
        self._end_time = None
    
    def setUp(self):
        """Setup method called before each test"""
        pass
    
    def tearDown(self):
        """Teardown method called after each test"""
        pass
    
    def assertEqual(self, actual, expected, message: str = ""):
        """Assert that two values are equal"""
        if actual != expected:
            raise TestAssertionError(
                f"Expected {expected!r}, got {actual!r}" + (f": {message}" if message else "")
            )
        self._assertions.append(("assertEqual", actual, expected))
    
    def assertNotEqual(self, actual, expected, message: str = ""):
        """Assert that two values are not equal"""
        if actual == expected:
            raise TestAssertionError(
                f"Expected values to differ, but both are {actual!r}" + (f": {message}" if message else "")
            )
        self._assertions.append(("assertNotEqual", actual, expected))
    
    def assertTrue(self, actual, message: str = ""):
        """Assert that value is truthy"""
        if not actual:
            raise TestAssertionError(f"Expected truthy value, got {actual!r}" + (f": {message}" if message else ""))
        self._assertions.append(("assertTrue", actual, None))
    
    def assertFalse(self, actual, message: str = ""):
        """Assert that value is falsy"""
        if actual:
            raise TestAssertionError(f"Expected falsy value, got {actual!r}" + (f": {message}" if message else ""))
        self._assertions.append(("assertFalse", actual, None))
    
    def assertIsNone(self, actual, message: str = ""):
        """Assert that value is None"""
        if actual is not None:
            raise TestAssertionError(f"Expected None, got {actual!r}" + (f": {message}" if message else ""))
        self._assertions.append(("assertIsNone", actual, None))
    
    def assertIsNotNone(self, actual, message: str = ""):
        """Assert that value is not None"""
        if actual is None:
            raise TestAssertionError(f"Expected non-None value" + (f": {message}" if message else ""))
        self._assertions.append(("assertIsNotNone", actual, None))
    
    def assertIn(self, item, container, message: str = ""):
        """Assert that item is in container"""
        if item not in container:
            raise TestAssertionError(
                f"Expected {item!r} to be in {container!r}" + (f": {message}" if message else "")
            )
        self._assertions.append(("assertIn", item, container))
    
    def assertNotIn(self, item, container, message: str = ""):
        """Assert that item is not in container"""
        if item in container:
            raise TestAssertionError(
                f"Expected {item!r} not to be in {container!r}" + (f": {message}" if message else "")
            )
        self._assertions.append(("assertNotIn", item, container))
    
    def assertGreater(self, actual, expected, message: str = ""):
        """Assert that actual is greater than expected"""
        if actual <= expected:
            raise TestAssertionError(
                f"Expected {actual} > {expected}" + (f": {message}" if message else "")
            )
        self._assertions.append(("assertGreater", actual, expected))
    
    def assertLess(self, actual, expected, message: str = ""):
        """Assert that actual is less than expected"""
        if actual >= expected:
            raise TestAssertionError(
                f"Expected {actual} < {expected}" + (f": {message}" if message else "")
            )
        self._assertions.append(("assertLess", actual, expected))
    
    def assertAlmostEqual(self, actual, expected, places: int = 7, message: str = ""):
        """Assert that actual and expected are approximately equal"""
        if round(actual - expected, places) != 0:
            raise TestAssertionError(
                f"Expected {actual} ≈ {expected} (within {places} decimal places)" + 
                (f": {message}" if message else "")
            )
        self._assertions.append(("assertAlmostEqual", actual, expected))
    
    def assertRaises(self, exception_class, func: Callable, *args, **kwargs):
        """Assert that calling func raises the specified exception"""
        try:
            result = func(*args, **kwargs)
            raise TestAssertionError(f"Expected {exception_class.__name__}, but no exception was raised")
        except exception_class:
            self._assertions.append(("assertRaises", exception_class, func))
        except Exception as e:
            raise TestAssertionError(
                f"Expected {exception_class.__name__}, got {type(e).__name__}: {e}"
            )
    
    def assertQuantumCircuit(self, circuit, expected_qubits: int, message: str = ""):
        """Assert that quantum circuit has expected number of qubits"""
        try:
            actual_qubits = getattr(circuit, 'num_qubits', 0)
            if actual_qubits != expected_qubits:
                raise TestAssertionError(
                    f"Expected {expected_qubits} qubits, got {actual_qubits}" + 
                    (f": {message}" if message else "")
                )
            self._assertions.append(("assertQuantumCircuit", circuit, expected_qubits))
        except AttributeError:
            raise TestAssertionError(f"Object is not a valid quantum circuit" + 
                                   (f": {message}" if message else ""))
    
    def assertNeuromorphicNetwork(self, network, expected_neurons: int, message: str = ""):
        """Assert that neuromorphic network has expected number of neurons"""
        try:
            actual_neurons = getattr(network, 'num_neurons', 0)
            if actual_neurons != expected_neurons:
                raise TestAssertionError(
                    f"Expected {expected_neurons} neurons, got {actual_neurons}" + 
                    (f": {message}" if message else "")
                )
            self._assertions.append(("assertNeuromorphicNetwork", network, expected_neurons))
        except AttributeError:
            raise TestAssertionError(f"Object is not a valid neuromorphic network" + 
                                   (f": {message}" if message else ""))
    
    def assertPerformance(self, func: Callable, max_time: float, *args, **kwargs):
        """Assert that function executes within specified time limit"""
        start_time = time.time()
        result = func(*args, **kwargs)
        execution_time = time.time() - start_time
        
        if execution_time > max_time:
            raise TestAssertionError(
                f"Function took {execution_time:.4f}s, expected ≤ {max_time}s"
            )
        
        return result
    
    def run(self) -> TestResult:
        """Run the test case and return result"""
        self._start_time = time.time()
        result = TestResult(
            name=self.name,
            status=TestStatus.PASSED,
            duration=0.0,
            message="",
            error="",
            traceback="",
            assertions=0,
            metadata={"test_type": self.test_type.value}
        )
        
        try:
            # Setup
            self.setUp()
            self.setup_called = True
            
            # Run test
            self.test_func(self)
            
            # Teardown
            self.tearDown()
            self.teardown_called = True
            
            result.assertions = len(self._assertions)
            
        except TestAssertionError as e:
            result.status = TestStatus.FAILED
            result.error = str(e)
            
        except Exception as e:
            result.status = TestStatus.ERROR
            result.error = f"{type(e).__name__}: {e}"
            result.traceback = traceback.format_exc()
            
        finally:
            self._end_time = time.time()
            result.duration = self._end_time - self._start_time
            
        return result


class TestRunner:
    """Test execution engine"""
    
    def __init__(self, parallel: bool = False, max_workers: int = 4):
        self.parallel = parallel
        self.max_workers = max_workers
        self.results: List[TestResult] = []
        self.start_time = None
        self.end_time = None
    
    def run_test_cases(self, test_cases: List[TestCase], verbose: bool = True) -> List[TestResult]:
        """Run a list of test cases"""
        self.start_time = time.time()
        
        if self.parallel and len(test_cases) > 1:
            results = self._run_parallel(test_cases)
        else:
            results = self._run_sequential(test_cases)
        
        self.end_time = time.time()
        self.results = results
        return results
    
    def _run_sequential(self, test_cases: List[TestCase]) -> List[TestResult]:
        """Run test cases sequentially"""
        results = []
        for i, test_case in enumerate(test_cases):
            if hasattr(test_case, 'suite') and test_case.suite.setup:
                test_case.suite.setup()
            
            result = test_case.run()
            results.append(result)
            
            if hasattr(test_case, 'suite') and test_case.suite.teardown:
                test_case.suite.teardown()
            
            if verbose:
                status_symbol = {"PASSED": "✅", "FAILED": "❌", "ERROR": "💥", "SKIPPED": "⏭️"}[result.status.value]
                print(f"{status_symbol} {result.name} ({result.duration:.4f}s)")
                if result.error and verbose:
                    print(f"   Error: {result.error}")
        
        return results
    
    def _run_parallel(self, test_cases: List[TestCase]) -> List[TestResult]:
        """Run test cases in parallel"""
        results = []
        
        with ThreadPoolExecutor(max_workers=self.max_workers) as executor:
            # Submit all test cases
            future_to_test = {executor.submit(self._run_single_test, tc): tc for tc in test_cases}
            
            # Collect results as they complete
            for future in as_completed(future_to_test):
                try:
                    result = future.result()
                    results.append(result)
                    
                    if verbose:
                        status_symbol = {"PASSED": "✅", "FAILED": "❌", "ERROR": "💥", "SKIPPED": "⏭️"}[result.status.value]
                        print(f"{status_symbol} {result.name} ({result.duration:.4f}s)")
                        
                except Exception as e:
                    test_case = future_to_test[future]
                    results.append(TestResult(
                        name=test_case.name,
                        status=TestStatus.ERROR,
                        duration=0.0,
                        error=f"Parallel execution error: {e}"
                    ))
        
        return results
    
    def _run_single_test(self, test_case: TestCase) -> TestResult:
        """Run a single test case"""
        return test_case.run()


class TestReporter:
    """Generate test reports in various formats"""
    
    def __init__(self, results: List[TestResult]):
        self.results = results
    
    def generate_console_report(self, verbose: bool = True):
        """Generate console report"""
        total = len(self.results)
        passed = len([r for r in self.results if r.status == TestStatus.PASSED])
        failed = len([r for r in self.results if r.status == TestStatus.FAILED])
        errors = len([r for r in self.results if r.status == TestStatus.ERROR])
        skipped = len([r for r in self.results if r.status == TestStatus.SKIPPED])
        
        total_time = sum(r.duration for r in self.results)
        
        print("\n" + "="*60)
        print("🧪 NEXUSLANG TEST RESULTS")
        print("="*60)
        print(f"Total Tests: {total}")
        print(f"✅ Passed: {passed}")
        print(f"❌ Failed: {failed}")
        print(f"💥 Errors: {errors}")
        print(f"⏭️  Skipped: {skipped}")
        print(f"⏱️  Total Time: {total_time:.4f}s")
        print(f"📊 Success Rate: {(passed/total*100):.1f}%" if total > 0 else "📊 Success Rate: N/A")
        print("="*60)
        
        if verbose and (failed or errors):
            print("\n📋 DETAILED FAILURES:")
            for result in self.results:
                if result.status in [TestStatus.FAILED, TestStatus.ERROR]:
                    print(f"\n❌ {result.name}")
                    print(f"   Status: {result.status.value}")
                    print(f"   Time: {result.duration:.4f}s")
                    print(f"   Error: {result.error}")
                    if result.traceback:
                        print(f"   Traceback:\n{result.traceback}")
        
        if verbose:
            print("\n📈 ASSERTION SUMMARY:")
            total_assertions = sum(r.assertions for r in self.results)
            print(f"Total Assertions: {total_assertions}")
            print(f"Average per test: {total_assertions/total:.1f}" if total > 0 else "N/A")
    
    def generate_json_report(self, output_file: str):
        """Generate JSON report"""
        report = {
            "summary": {
                "total": len(self.results),
                "passed": len([r for r in self.results if r.status == TestStatus.PASSED]),
                "failed": len([r for r in self.results if r.status == TestStatus.FAILED]),
                "errors": len([r for r in self.results if r.status == TestStatus.ERROR]),
                "skipped": len([r for r in self.results if r.status == TestStatus.SKIPPED]),
                "total_time": sum(r.duration for r in self.results)
            },
            "tests": [asdict(result) for result in self.results]
        }
        
        with open(output_file, 'w') as f:
            json.dump(report, f, indent=2, default=str)
        
        print(f"📄 JSON report saved to: {output_file}")
    
    def generate_html_report(self, output_file: str):
        """Generate HTML report"""
        html_content = self._generate_html_template()
        
        with open(output_file, 'w') as f:
            f.write(html_content)
        
        print(f"🌐 HTML report saved to: {output_file}")
    
    def _generate_html_template(self) -> str:
        """Generate HTML report template"""
        total = len(self.results)
        passed = len([r for r in self.results if r.status == TestStatus.PASSED])
        failed = len([r for r in self.results if r.status == TestStatus.FAILED])
        errors = len([r for r in self.results if r.status == TestStatus.ERROR])
        
        # Generate test rows
        test_rows = ""
        for result in self.results:
            status_class = {
                TestStatus.PASSED: "status-passed",
                TestStatus.FAILED: "status-failed", 
                TestStatus.ERROR: "status-error",
                TestStatus.SKIPPED: "status-skipped"
            }[result.status]
            
            status_symbol = {
                TestStatus.PASSED: "✅",
                TestStatus.FAILED: "❌",
                TestStatus.ERROR: "💥",
                TestStatus.SKIPPED: "⏭️"
            }[result.status]
            
            test_rows += f"""
            <tr class="{status_class}">
                <td>{status_symbol} {result.name}</td>
                <td>{result.status.value}</td>
                <td>{result.duration:.4f}s</td>
                <td>{result.assertions}</td>
                <td>{result.error if result.error else "-"}</td>
            </tr>
            """
        
        html_template = f"""
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>NexusLang Test Report</title>
    <style>
        body {{ font-family: Arial, sans-serif; margin: 20px; background: #f5f5f5; }}
        .container {{ max-width: 1200px; margin: 0 auto; background: white; padding: 20px; border-radius: 8px; box-shadow: 0 2px 10px rgba(0,0,0,0.1); }}
        .header {{ text-align: center; margin-bottom: 30px; }}
        .summary {{ display: flex; justify-content: space-around; margin-bottom: 30px; }}
        .summary-item {{ text-align: center; padding: 15px; background: #f8f9fa; border-radius: 6px; }}
        .summary-number {{ font-size: 24px; font-weight: bold; color: #333; }}
        .summary-label {{ font-size: 14px; color: #666; margin-top: 5px; }}
        table {{ width: 100%; border-collapse: collapse; margin-top: 20px; }}
        th, td {{ padding: 12px; text-align: left; border-bottom: 1px solid #ddd; }}
        th {{ background: #f8f9fa; font-weight: bold; }}
        .status-passed {{ background-color: #d4edda; }}
        .status-failed {{ background-color: #f8d7da; }}
        .status-error {{ background-color: #f5c6cb; }}
        .status-skipped {{ background-color: #fff3cd; }}
    </style>
</head>
<body>
    <div class="container">
        <div class="header">
            <h1>🧪 NexusLang Test Report</h1>
            <p>Generated on {time.strftime('%Y-%m-%d %H:%M:%S')}</p>
        </div>
        
        <div class="summary">
            <div class="summary-item">
                <div class="summary-number">{total}</div>
                <div class="summary-label">Total Tests</div>
            </div>
            <div class="summary-item">
                <div class="summary-number" style="color: #28a745;">{passed}</div>
                <div class="summary-label">Passed</div>
            </div>
            <div class="summary-item">
                <div class="summary-number" style="color: #dc3545;">{failed}</div>
                <div class="summary-label">Failed</div>
            </div>
            <div class="summary-item">
                <div class="summary-number" style="color: #dc3545;">{errors}</div>
                <div class="summary-label">Errors</div>
            </div>
        </div>
        
        <table>
            <thead>
                <tr>
                    <th>Test Name</th>
                    <th>Status</th>
                    <th>Duration</th>
                    <th>Assertions</th>
                    <th>Error</th>
                </tr>
            </thead>
            <tbody>
                {test_rows}
            </tbody>
        </table>
    </div>
</body>
</html>
        """
        return html_template


class NexusLangTestFramework:
    """Main testing framework interface"""
    
    def __init__(self):
        self.test_suites: List[TestSuite] = []
        self.discovered_tests: List[TestCase] = []
        self.runner = TestRunner()
    
    def create_test_suite(self, name: str, description: str, 
                         test_type: TestType = TestType.UNIT) -> TestSuite:
        """Create a new test suite"""
        suite = TestSuite(
            name=name,
            description=description,
            tests=[],
            test_type=test_type
        )
        self.test_suites.append(suite)
        return suite
    
    def add_test(self, suite: TestSuite, name: str, test_func: Callable, 
                test_type: TestType = None):
        """Add a test to a suite"""
        if test_type is None:
            test_type = suite.test_type
        
        test_case = TestCase(name, test_func, test_type)
        test_case.suite = suite
        suite.tests.append(test_case)
        self.discovered_tests.append(test_case)
    
    def discover_tests(self, directory: str, pattern: str = "test_*.py"):
        """Discover tests in a directory"""
        directory_path = Path(directory)
        if not directory_path.exists():
            print(f"❌ Test directory not found: {directory}")
            return
        
        test_files = list(directory_path.glob(pattern))
        print(f"🔍 Discovered {len(test_files)} test files")
        
        for test_file in test_files:
            self._load_test_file(test_file)
    
    def _load_test_file(self, test_file: Path):
        """Load tests from a Python file"""
        try:
            spec = importlib.util.spec_from_file_location(test_file.stem, test_file)
            if spec and spec.loader:
                module = importlib.util.module_from_spec(spec)
                spec.loader.exec_module(module)
                
                # Find test classes and functions
                for name, obj in inspect.getmembers(module):
                    if (inspect.isclass(obj) and name.endswith('Test') or 
                        inspect.isfunction(obj) and name.startswith('test_')):
                        print(f"   Found: {name}")
                        
        except Exception as e:
            print(f"❌ Error loading test file {test_file}: {e}")
    
    def run_tests(self, suite_name: str = None, verbose: bool = True,
                 parallel: bool = False, output_format: str = "console") -> List[TestResult]:
        """Run tests"""
        if suite_name:
            suites = [s for s in self.test_suites if s.name == suite_name]
            if not suites:
                print(f"❌ Test suite '{suite_name}' not found")
                return []
            
            target_tests = [t for s in suites for t in s.tests]
        else:
            target_tests = self.discovered_tests
        
        if not target_tests:
            print("❌ No tests to run")
            return []
        
        print(f"🧪 Running {len(target_tests)} tests...")
        results = self.runner.run_test_cases(target_tests, verbose)
        
        # Generate report
        reporter = TestReporter(results)
        if output_format == "console":
            reporter.generate_console_report(verbose)
        elif output_format == "json":
            reporter.generate_json_report("test-results.json")
        elif output_format == "html":
            reporter.generate_html_report("test-results.html")
        
        return results
    
    def run_benchmark(self, func: Callable, iterations: int = 1000) -> Dict[str, float]:
        """Run performance benchmark"""
        print(f"🏃 Running benchmark: {func.__name__} ({iterations} iterations)")
        
        # Warmup
        for _ in range(10):
            func()
        
        # Actual benchmark
        times = []
        for _ in range(iterations):
            start = time.time()
            func()
            end = time.time()
            times.append(end - start)
        
        stats = {
            "min": min(times),
            "max": max(times),
            "mean": sum(times) / len(times),
            "median": sorted(times)[len(times) // 2],
            "iterations": iterations
        }
        
        print(f"   Min: {stats['min']:.6f}s")
        print(f"   Max: {stats['max']:.6f}s")
        print(f"   Mean: {stats['mean']:.6f}s")
        print(f"   Median: {stats['median']:.6f}s")
        
        return stats


# Quick test helper functions
def test_function(name: str, test_type: TestType = TestType.UNIT):
    """Decorator to mark a function as a test"""
    def decorator(func):
        func._is_test = True
        func._test_name = name
        func._test_type = test_type
        return func
    return decorator


# Example test cases for demonstration
def example_quantum_test(test_case: TestCase):
    """Example quantum computing test"""
    # Mock quantum circuit
    class MockQuantumCircuit:
        def __init__(self, num_qubits):
            self.num_qubits = num_qubits
            self.gates = []
    
    circuit = MockQuantumCircuit(2)
    test_case.assertQuantumCircuit(circuit, 2)
    test_case.assertEqual(circuit.num_qubits, 2)


def example_neuromorphic_test(test_case: TestCase):
    """Example neuromorphic computing test"""
    # Mock neuromorphic network
    class MockNeuromorphicNetwork:
        def __init__(self, num_neurons):
            self.num_neurons = num_neurons
            self.synapses = []
    
    network = MockNeuromorphicNetwork(100)
    test_case.assertNeuromorphicNetwork(network, 100)
    test_case.assertGreater(network.num_neurons, 50)


def example_performance_test(test_case: TestCase):
    """Example performance test"""
    def slow_function():
        time.sleep(0.01)
        return "done"
    
    result = test_case.assertPerformance(slow_function, 0.05)
    test_case.assertEqual(result, "done")


if __name__ == "__main__":
    # Demo usage
    framework = NexusLangTestFramework()
    
    # Create test suite
    suite = framework.create_test_suite("Demo Suite", "Demonstration tests", TestType.UNIT)
    
    # Add tests
    framework.add_test(suite, "Quantum Circuit Test", example_quantum_test, TestType.QUANTUM)
    framework.add_test(suite, "Neuromorphic Network Test", example_neuromorphic_test, TestType.NEUROMORPHIC)
    framework.add_test(suite, "Performance Test", example_performance_test, TestType.PERFORMANCE)
    
    # Run tests
    results = framework.run_tests()
    print(f"\n🎯 Tests completed: {len([r for r in results if r.status == TestStatus.PASSED])}/{len(results)} passed")
