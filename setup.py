#!/usr/bin/env python3
"""
NexusLang Programming Language Setup
"""

from setuptools import setup, find_packages
import os

# Read README for long description
def read_readme():
    with open("README.md", "r", encoding="utf-8") as fh:
        return fh.read()

# Read requirements
def read_requirements():
    requirements = [
        "typing-extensions>=4.0.0",
        "dataclasses-json>=0.5.0",
        "jsonschema>=4.0.0",
    ]
    
    # Add optional dependencies
    try:
        with open("requirements.txt", "r", encoding="utf-8") as f:
            for line in f:
                line = line.strip()
                if line and not line.startswith("#"):
                    requirements.append(line)
    except FileNotFoundError:
        pass
    
    return requirements

setup(
    name="nexuslang",
    version="2.0.0",
    author="zeroday",
    author_email="dev@zeroday-lang.dev",
    description="A universal programming language for AI, embedded systems, quantum computing, and web development",
    long_description=read_readme(),
    long_description_content_type="text/markdown",
    url="https://github.com/zeroday/zeroday-lang",
    packages=find_packages(),
    classifiers=[
        "Development Status :: 4 - Beta",
        "Intended Audience :: Developers",
        "License :: OSI Approved :: MIT License",
        "Operating System :: OS Independent",
        "Programming Language :: Python :: 3",
        "Programming Language :: Python :: 3.8",
        "Programming Language :: Python :: 3.9",
        "Programming Language :: Python :: 3.10",
        "Programming Language :: Python :: 3.11",
        "Programming Language :: Python :: 3.12",
        "Topic :: Software Development :: Interpreters",
        "Topic :: Software Development :: Libraries :: Python Modules",
        "Topic :: Scientific/Engineering :: Artificial Intelligence",
        "Topic :: Software Development :: Code Generators",
    ],
    python_requires=">=3.8",
    install_requires=read_requirements(),
    extras_require={
        "dev": [
            "pytest>=6.0",
            "pytest-cov>=2.0",
            "black>=22.0",
            "flake8>=4.0",
            "mypy>=0.950",
            "pre-commit>=2.0",
        ],
        "ai": [
            "numpy>=1.20.0",
            "scipy>=1.7.0",
            "scikit-learn>=1.0.0",
        ],
        "quantum": [
            "qiskit>=0.40.0",
            "cirq>=1.0.0",
        ],
        "web": [
            "fastapi>=0.68.0",
            "uvicorn>=0.15.0",
            "starlette>=0.14.0",
        ]
    },
    entry_points={
        "console_scripts": [
            "nexuslang=zeroday.cli:main",
        ],
    },
    include_package_data=True,
    package_data={
        "": ["*.md", "*.txt", "*.yml", "*.yaml"],
    },
    keywords="programming-language compiler interpreter ai quantum embedded web cross-platform",
    project_urls={
        "Bug Reports": "https://github.com/webspoilt/nexuslang/issues",
        "Source": "https://github.com/webspoilt/nexuslang",
        "Documentation": "https://github.com/webspoilt/nexuslang#readme",
    },
)