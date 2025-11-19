"""Setup script for WifOR Value Factors package."""

from setuptools import setup, find_packages

with open("README.md", "r", encoding="utf-8") as fh:
    long_description = fh.read()

with open("requirements.txt", "r", encoding="utf-8") as fh:
    requirements = [line.strip() for line in fh if line.strip() and not line.startswith("#")]

setup(
    name="wifor-value-factors",
    version="1.0.0",
    author="WifOR GmbH",
    author_email="contact@wifor.com",
    description="Python scripts for calculating environmental and social value factors for the WifOR Economic Impact model",
    long_description=long_description,
    long_description_content_type="text/markdown",
    url="https://github.com/wifor/value-factors",  # Update with actual repository URL
    packages=find_packages(),
    classifiers=[
        "Development Status :: 4 - Beta",
        "Intended Audience :: Science/Research",
        "License :: OSI Approved :: Apache Software License",
        "Operating System :: OS Independent",
        "Programming Language :: Python :: 3",
        "Programming Language :: Python :: 3.8",
        "Programming Language :: Python :: 3.9",
        "Programming Language :: Python :: 3.10",
        "Programming Language :: Python :: 3.11",
        "Topic :: Scientific/Engineering :: Information Analysis",
        "Topic :: Office/Business :: Financial",
    ],
    python_requires=">=3.8",
    install_requires=requirements,
    extras_require={
        "dev": [
            "pytest>=6.0.0",
            "black>=21.0.0",
            "flake8>=3.8.0",
            "mypy>=0.812",
            "bandit>=1.7.0",
        ],
    },
    entry_points={
        "console_scripts": [
            # Add console scripts here if needed
            # "wifor-prepare=wifor_value_factors.cli:main",
        ],
    },
    include_package_data=True,
    package_data={
        "": ["*.yaml", "*.yml", "*.txt"],
    },
    zip_safe=False,
    keywords="economics, environmental, social, value, factors, monetization, impact",
    project_urls={
        "Bug Reports": "https://github.com/wifor/value-factors/issues",
        "Source": "https://github.com/wifor/value-factors",
        "Documentation": "https://github.com/wifor/value-factors/blob/main/README.md",
    },
)