"""
AutoClip AI - Multi-Agent AI Video Production Pipeline
Copyright (c) 2026 AutoClip AI Team
Licensed under MIT License
"""

from setuptools import setup, find_packages

with open("README.md", "r", encoding="utf-8") as fh:
    long_description = fh.read()

setup(
    name="autoclip-ai",
    version="1.0.0",
    author="AutoClip AI Team",
    description="Multi-Agent AI Video Production Pipeline - From Idea to Published Video",
    long_description=long_description,
    long_description_content_type="text/markdown",
    url="https://github.com/your-username/autoclip-ai",
    packages=find_packages(where="src"),
    package_dir={"": "src"},
    classifiers=[
        "Development Status :: 4 - Beta",
        "Intended Audience :: Developers",
        "Intended Audience :: End Users/Desktop",
        "Topic :: Multimedia :: Video",
        "Topic :: Scientific/Engineering :: Artificial Intelligence",
        "License :: OSI Approved :: MIT License",
        "Programming Language :: Python :: 3.10",
        "Programming Language :: Python :: 3.11",
        "Programming Language :: Python :: 3.12",
        "Operating System :: OS Independent",
    ],
    python_requires=">=3.10",
    install_requires=[
        "openai>=1.0.0",
        "langchain>=0.3.0",
        "langgraph>=0.2.0",
        "fastapi>=0.115.0",
        "uvicorn>=0.30.0",
        "pydantic>=2.0.0",
        "pydantic-settings>=2.0.0",
        "httpx>=0.27.0",
        "aiofiles>=24.0.0",
        "python-multipart>=0.0.9",
        "jinja2>=3.1.0",
        "pillow>=10.0.0",
        "opencv-python>=4.9.0",
        "moviepy>=2.0.0",
        "pydub>=0.25.0",
        "whisper>=1.1.0",
        "yt-dlp>=2024.0.0",
        "rich>=13.0.0",
        "typer>=0.12.0",
        "loguru>=0.7.0",
        "redis>=5.0.0",
        "celery>=5.3.0",
        "sqlalchemy>=2.0.0",
        "alembic>=1.13.0",
        "apscheduler>=3.10.0",
        "python-dotenv>=1.0.0",
    ],
    extras_require={
        "dev": [
            "pytest>=8.0.0",
            "pytest-asyncio>=0.23.0",
            "pytest-cov>=5.0.0",
            "black>=24.0.0",
            "ruff>=0.4.0",
            "mypy>=1.10.0",
            "pre-commit>=3.7.0",
        ],
        "gpu": [
            "torch>=2.3.0",
            "torchvision>=0.18.0",
            "torchaudio>=2.3.0",
            "xformers>=0.0.26",
        ],
    },
    entry_points={
        "console_scripts": [
            "autoclip=autoclip.cli:main",
        ],
    },
)
