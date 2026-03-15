"""Nox configuration for automated testing across Python versions."""

import nox
from nox.sessions import Session

# Supported Python versions
PYTHON_VERSIONS = ["3.9", "3.10", "3.11", "3.12"]

# Test dependencies
TEST_DEPS = [
    "pytest>=7.0",
    "pytest-cov>=4.0",
    "python-dotenv>=1.0",
]

# Lint/type-check dependencies (same as dev requirements)
LINT_DEPS = [
    "mypy>=1.0",
    "ruff>=0.1.0",
    "black>=23.0",
]


@nox.session(python=PYTHON_VERSIONS)
def tests(session: Session) -> None:
    """Run test suite with coverage."""
    session.install("-e", ".")  # Install package in editable mode
    session.install(*TEST_DEPS)

    # Run pytest with coverage
    session.run(
        "pytest",
        "--cov=reddit_monitor",
        "--cov-report=term-missing",
        "--cov-report=xml",
        "-v",
        *session.posargs,
    )


@nox.session(python=PYTHON_VERSIONS[0])  # Run on latest only for linting
def lint(session: Session) -> None:
    """Run linting and type checking."""
    session.install(*LINT_DEPS)
    session.install("black>=23.0")  # Ensure black is available

    # Run black in check mode
    session.run("black", "--check", "--line-length=88", ".")

    # Run ruff
    session.run("ruff", "check", ".")


@nox.session(python=PYTHON_VERSIONS[0])
def typecheck(session: Session) -> None:
    """Run mypy type checking."""
    session.install("mypy>=1.0")
    session.install("-e", ".")  # Install package for type checking

    session.run("mypy", "reddit_monitor")


@nox.session
def safety(session: Session) -> None:
    """Run safety checks (optional, requires pip install safety)."""
    session.install("safety")
    session.run("safety", "check", "--full-report")


@nox.session
def clean(session: Session) -> None:
    """Clean build artifacts."""
    import shutil

    dirs_to_remove = [
        ".nox",
        "dist",
        "build",
        "*.egg-info",
        ".coverage",
        "htmlcov",
        ".mypy_cache",
        ".ruff_cache",
    ]
    for pattern in dirs_to_remove:
        for path in Path().glob(pattern):
            if path.is_dir():
                shutil.rmtree(path)
            else:
                path.unlink()
    session.log("Cleaned build artifacts")


@nox.session
def build(session: Session) -> None:
    """Build package distributions."""
    session.install("build", "twine")
    session.run("python", "-m", "build", "--sdist", "--wheel", "--outdir", "dist")
    session.log("Built distributions in dist/")

    # Optional: run twine check
    session.run("twine", "check", "dist/*")


@nox.session
def publish(session: Session) -> None:
    """Publish package to PyPI (requires TWINE_USERNAME and TWINE_PASSWORD)."""
    session.install("build", "twine")
    session.run("python", "-m", "build", "--sdist", "--wheel", "--outdir", "dist")
    session.run("twine", "upload", "dist/*")
