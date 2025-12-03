# Contributing

Thanks for wanting to help out! Here's how to get started.

## Setup

1. Fork the repo and clone your fork
2. Set up a virtual environment: `python -m venv .venv`
3. Activate it: `source .venv/bin/activate` (Windows: `.venv\Scripts\activate`)
4. Install dependencies: `pip install -r requirements.txt`
5. Copy `.env.example` to `.env` and add your API keys
6. Run the tests to make sure everything works: `pytest`

## Making changes

1. Create a branch: `git checkout -b feature/my-cool-feature`
2. Make your changes
3. Run tests: `pytest` (make sure they pass!)
4. Commit: `git commit -m "Add feature: what I did"`
5. Push: `git push origin feature/my-cool-feature`
6. Open a pull request on GitHub

## Code style

- Type hints are nice but not required everywhere
- Docstrings help - especially for public functions
- Keep functions small and focused
- Add comments when the logic gets tricky

Don't worry about being perfect - we can always iterate on PRs. The main thing is that tests pass and the code makes sense.
