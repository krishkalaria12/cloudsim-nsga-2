"""
Setup script for Python Cloud Simulation Research Framework.

This package provides NSGA-II based multi-objective VM placement optimization
for cloud computing research.
"""

from setuptools import setup, find_packages

with open("requirements.txt") as f:
    requirements = f.read().splitlines()

with open("README.md", "r", encoding="utf-8") as fh:
    long_description = fh.read()

setup(
    name="cloudsim-python-research",
    version="1.0.0",
    author="Puneet Chandna",
    description="Python Cloud Simulation Research Framework with NSGA-II VM Placement",
    long_description=long_description,
    long_description_content_type="text/markdown",
    packages=find_packages(where="src2/main/python"),
    package_dir={"": "src2/main/python"},
    install_requires=requirements,
    classifiers=[
        "Development Status :: 4 - Beta",
        "Intended Audience :: Science/Research",
        "License :: OSI Approved :: MIT License",
        "Operating System :: OS Independent",
        "Programming Language :: Python :: 3",
        "Programming Language :: Python :: 3.8",
        "Programming Language :: Python :: 3.9",
        "Programming Language :: Python :: 3.10",
        "Programming Language :: Python :: 3.11",
        "Topic :: Scientific/Engineering :: Artificial Intelligence",
    ],
    python_requires=">=3.8",
    entry_points={
        "console_scripts": [
            "cloudsim-research=org.cloud_computing.cloudsimplus.hiippo.App:main",
        ],
    },
)