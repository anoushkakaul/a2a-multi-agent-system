# Google A2A Multi-Agent System

A multi-agent system built using Google's Agent-to-Agent (A2A) protocol, enabling intelligent communication and collaboration between specialized agents for task planning, service orchestration, and workflow execution.

## Overview

This project demonstrates how multiple AI agents can interact through the A2A protocol to solve tasks collaboratively. The system consists of specialized agents that communicate through an orchestrator, allowing tasks to be delegated, processed, and combined into a final response.

The implementation showcases core concepts of Agentic AI, including agent communication, workflow orchestration, task decomposition, and service coordination.

## Features

* Multi-agent architecture using Google's A2A protocol
* Agent-to-agent communication
* Task planning and delegation
* Centralized orchestration layer
* Weather service agent
* Planning service agent
* Transcript-based workflow execution
* JSON-based agent capability definitions
* Modular and extensible design

## Architecture

```text
User Request
      │
      ▼
Orchestrator Agent
      │
 ┌────┴────┐
 ▼         ▼
Planner   Weather
 Agent     Agent
 └────┬────┘
      ▼
Final Response
```

## Project Structure

```text
google-a2a-multi-agent-system/
│
├── orchestrator_client.py      # Coordinates agent interactions
├── planner_service.py          # Planning agent implementation
├── weather_service.py          # Weather agent implementation
│
├── agent_card_planner.json     # Planner agent metadata
├── agent_card_weather.json     # Weather agent metadata
│
├── transcripts/                # Sample interaction transcripts
├── batch_transcripts.json      # Batch execution examples
│
├── planner.log                 # Planner execution logs
├── weather.log                 # Weather execution logs
│
└── README.md
```

## Technologies Used

* Python
* Google A2A Protocol
* JSON
* Agentic AI Concepts
* Multi-Agent Systems

## Use Cases

* Intelligent task delegation
* Service orchestration
* Workflow automation
* Agent collaboration research
* Agent communication experiments
* Agentic AI prototyping

## Key Concepts Demonstrated

* Agent Discovery
* Agent Communication
* Task Routing
* Workflow Orchestration
* Multi-Agent Coordination
* Service Abstraction
* Modular Agent Design

## Future Improvements

* Integration with Large Language Models (LLMs)
* Memory-enabled agents
* Dynamic agent discovery
* Additional specialized agents
* Monitoring dashboard
* Distributed deployment

## Author

Anoushka Kaul

B.Tech CSE (Data Science) | AI/ML Engineer

Interested in Generative AI, Agentic AI, Multi-Agent Systems, and Computer Vision.
