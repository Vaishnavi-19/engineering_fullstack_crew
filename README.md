# Engineering Team Fullstack Agent

This project is a CrewAI-based multi-agent workflow that turns a plain-English feature request into a small, working Python deliverable set:

- a backend module
- a design document
- a simple Gradio frontend
- a test module

The current default scenario generates an account management system for a trading simulation platform. The crew takes a requirements block from the main entry point, passes it through a sequence of specialized agents, and writes the results into the `output/` directory.

## What This Project Does

The workflow is intentionally simple and sequential.

1. The engineering lead writes the implementation design.
2. The backend engineer turns that design into a Python module.
3. The frontend engineer creates a small Gradio app for the generated backend.
4. The test engineer writes tests against the generated module.

With the current defaults in `main.py`, the crew produces these artifacts:

- `output/accounts.py_design.md`
- `output/accounts.py`
- `output/app.py`
- `output/test_accounts.py`

## Architecture

```mermaid
flowchart LR
	A[Requirements in main.py] --> B[EngineeringTeam Crew]
	B --> C[Engineering Lead]
	C --> D[Design Document]
	D --> E[Backend Engineer]
	E --> F[Python Backend Module]
	F --> G[Frontend Engineer]
	F --> H[Test Engineer]
	G --> I[Gradio Demo App]
	H --> J[Unit Tests]
```

The crew is defined in `src/engineering_team_fullstack_agent/crew.py` and uses `Process.sequential`, so each task runs in order and later tasks consume earlier outputs.

## Execution Flow

```mermaid
sequenceDiagram
	participant User
	participant Main as main.py
	participant Crew as CrewAI Crew
	participant Lead as engineering_lead
	participant Backend as backend_engineer
	participant Frontend as frontend_engineer
	participant Test as test_engineer

	User->>Main: Run project
	Main->>Crew: kickoff(inputs)
	Crew->>Lead: design_task
	Lead-->>Crew: accounts.py_design.md
	Crew->>Backend: code_task + design context
	Backend-->>Crew: accounts.py
	Crew->>Frontend: frontend_task + code context
	Frontend-->>Crew: app.py
	Crew->>Test: test_task + code context
	Test-->>Crew: test_accounts.py
```

## Repository Layout

```text
engineering_team_fullstack_agent/
|-- knowledge/                     Supplemental project knowledge
|-- output/                        Generated artifacts from crew runs
|-- src/engineering_team_fullstack_agent/
|   |-- config/agents.yaml         Agent definitions and prompts
|   |-- config/tasks.yaml          Task definitions, context, and output files
|   |-- crew.py                    Crew orchestration and agent construction
|   `-- main.py                    Entry point and runtime inputs
|-- tests/                         Reserved for project-level tests
|-- .env                           API keys and local configuration
|-- pyproject.toml                 Dependencies and CrewAI project metadata
`-- README.md
```

## Agents And Responsibilities

### Engineering Lead

Reads the high-level business requirements and produces a design-oriented markdown specification. This becomes the contract for the implementation step.

### Backend Engineer

Implements the backend module in a single Python file. In the current setup, the expected target is `accounts.py` and the main class name is `Account`.

### Frontend Engineer

Builds a minimal Gradio interface in `app.py` that demonstrates the generated backend module.

### Test Engineer

Writes a Python test module for the generated backend implementation.

## Task Pipeline

```mermaid
graph TD
	T1[design_task] --> T2[code_task]
	T2 --> T3[frontend_task]
	T2 --> T4[test_task]
```

The task dependency model comes from `src/engineering_team_fullstack_agent/config/tasks.yaml`:

- `design_task` writes the design markdown.
- `code_task` consumes the design and writes the backend module.
- `frontend_task` consumes the backend output and writes the Gradio app.
- `test_task` consumes the backend output and writes the test file.

## Prerequisites

- Python `>=3.10,<3.14`
- [uv](https://docs.astral.sh/uv/)
- An Anthropic API key because the configured agents use `anthropic/claude-sonnet-4-6`
- Optional: Docker, if you want CrewAI code execution enabled for the backend and test agents

## Setup

Install `uv` if needed:

```bash
pip install uv
```

Install project dependencies from the project root:

```bash
uv sync
```

Create a `.env` file and provide your Anthropic key:

```env
ANTHROPIC_API_KEY=your_key_here
```

## Run The Crew

From the project root, run:

```bash
uv run crewai run
```

You can also use the package entry point:

```bash
uv run engineering_team_fullstack_agent
```

On execution, the script in `src/engineering_team_fullstack_agent/main.py` creates the `output/` directory if needed, defines the default requirements payload, and starts the crew.

## Generated Outputs

After a successful run, check the `output/` directory.

| File | Purpose |
| --- | --- |
| `output/accounts.py_design.md` | Design and method-level breakdown created by the engineering lead |
| `output/accounts.py` | Generated backend implementation |
| `output/app.py` | Simple Gradio interface for demonstration |
| `output/test_accounts.py` | Generated tests for the backend module |

## Customization

There are three main places to customize behavior.

### 1. Change The Product Requirements

Edit `src/engineering_team_fullstack_agent/main.py` to change:

- `requirements`
- `module_name`
- `class_name`

This is the fastest way to repurpose the crew for a different backend problem.

### 2. Change Agent Behavior

Edit `src/engineering_team_fullstack_agent/config/agents.yaml` to adjust:

- role definitions
- goals
- backstories
- model selection

### 3. Change Task Outputs And Flow

Edit `src/engineering_team_fullstack_agent/config/tasks.yaml` to adjust:

- task instructions
- expected outputs
- task dependencies
- output file locations

## Runtime Notes

The crew includes a Docker-aware helper in `crew.py`. If Docker is available on the machine, code execution is enabled for the backend and test agents in safe mode. If Docker is not installed, the crew still runs, but without those code-execution settings.

This design avoids hard-failing on machines that do not have Docker configured.

## Typical Use Cases

- bootstrap a prototype backend from a product brief
- generate a design-first implementation workflow
- create a quick demo UI around generated backend code
- produce companion tests for AI-generated code

## Troubleshooting

### Missing API Key

If the run fails before agents start, verify that `.env` contains a valid `ANTHROPIC_API_KEY`.

### Docker Not Installed

Docker is optional in this repository. The crew disables code execution settings automatically when Docker is unavailable.

### Running From The Wrong Folder

Run commands from the project root, which is the directory containing `pyproject.toml`. Running from the parent workspace can cause tool resolution problems.

## Summary

This repository is a focused example of an engineering handoff pipeline implemented with CrewAI. It starts with business requirements, passes them through role-specific agents, and produces code, UI, tests, and design artifacts in a single run.
