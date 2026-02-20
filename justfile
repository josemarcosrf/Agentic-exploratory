# Justfile for agentic-exploratory

# List available commands
default:
    @just --list

# Set up the project (create venv and install dependencies)
setup:
    @echo "Setting up virtual environment with UV..."
    @echo "Installing dependencies..."
    uv sync --all-groups --dev
    @echo "Setup complete! Activate with: source .venv/bin/activate"

# Format code with Ruff
format:
    @echo "Formatting code with Ruff..."
    ruff format src/ tests/

# Lint code with Ruff
lint:
    @echo "Linting code with Ruff..."
    ruff check src/ tests/

# Run format and lint checks
check:
    @echo "Running format check..."
    ruff format --check src/ tests/
    @echo "Running lint check..."
    ruff check src/ tests/

# Fix linting issues automatically
fix:
    @echo "Fixing linting issues..."
    ruff check --fix src/ tests/

# Launch IPython shell with venv activated
shell:
    @echo "Launching IPython shell..."
    ipython

# Launch Jupyter Lab
jupyter:
    @echo "Launching Jupyter Lab..."
    jupyter lab notebooks/

# Launch Jupyter Notebook
notebook:
    @echo "Launching Jupyter Notebook..."
    jupyter notebook notebooks/

# Run tests
test:
    @echo "Running tests..."
    pytest tests/

# Clean up generated files
clean:
    @echo "Cleaning up..."
    find . -type d -name "__pycache__" -exec rm -rf {} + 2>/dev/null || true
    find . -type d -name ".pytest_cache" -exec rm -rf {} + 2>/dev/null || true
    find . -type d -name ".ruff_cache" -exec rm -rf {} + 2>/dev/null || true
    find . -type d -name "*.egg-info" -exec rm -rf {} + 2>/dev/null || true

