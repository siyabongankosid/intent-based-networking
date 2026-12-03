# AI-Powered Intent-Based Networking (IBN)

## Project Overview

This project implements an AI-powered Intent-Based Networking (IBN) system for a simulated university network.

The system allows a network administrator to manage network access using natural-language instructions instead of manually writing firewall rules.

An AI model interprets the administrator's instruction and converts it into structured network policies. These policies are then validated, presented for human approval, deployed inside a Mininet network, and verified automatically.

The system also monitors network policies for configuration drift and supports recovery when unauthorized or accidental changes are detected.

## Main Features

- **Natural-language intent interpretation:** Convert administrator instructions into structured firewall policies.
- **Multiple AI providers:** DeepSeek as the primary provider, Google Gemini as the secondary provider, and Ollama as the local fallback.
- **Policy validation:** Check generated policies against predefined network rules and allowed hosts.
- **Human approval:** Require administrator approval before deploying network changes.
- **Automated deployment:** Apply firewall rules inside the appropriate Mininet host.
- **Network verification:** Test whether network connectivity matches the intended policy.
- **Drift detection:** Identify differences between the intended policy and the actual firewall configuration.
- **Automatic recovery:** Restore the approved policy after drift is detected and recovery is authorized.
- **Audit logging:** Record important workflow events and deployment results.

## Network Scenario

The project simulates a university network containing four hosts:

| Host | IP address | Role |
|---|---|---|
| Student | `10.0.0.10` | Student workstation |
| Teacher | `10.0.0.20` | Teacher workstation |
| Portal | `10.0.0.30` | University portal |
| Exam | `10.0.0.40` | Examination server |

The main demonstration uses the following administrator instruction:

> Block students from accessing the examination server, but allow teachers and the university portal.

The expected network policy is:

| Source | Destination | Action |
|---|---|---|
| Student | Exam | BLOCK |
| Teacher | Exam | ALLOW |
| Portal | Exam | ALLOW |

Firewall rules are deployed inside the examination server's network namespace.

## System Architecture

The system follows a modular architecture in which each component is responsible for a specific stage of network management.

### Workflow

1. **Intent:** Receive the administrator's natural-language instruction.
2. **AI Interpretation:** Use an AI provider to convert the instruction into structured firewall rules.
3. **Validation:** Check the generated policy for valid hosts, destinations, actions, and contradictions.
4. **Planning:** Generate the firewall commands required to implement the policy.
5. **Human Approval:** Request explicit administrator approval before deployment.
6. **Deployment:** Apply the approved firewall rules inside the examination server's Mininet namespace.
7. **Verification:** Test network connectivity to confirm that the deployed policy behaves as expected.
8. **Audit:** Record the workflow result in the audit log.

### AI Provider Architecture

The system uses a sequential fallback strategy to improve availability:

| Priority | Provider | Model |
|---|---|---|
| Primary | DeepSeek through OrcaRouter | `deepseek/deepseek-v4.1-flash-free` |
| Secondary | Google AI Studio | `gemini-3.5-flash-lite` |
| Final fallback | Ollama | `llama3.2:3b` |

If a provider fails or returns an unusable response, the system attempts the next available provider.

API credentials are stored in a local `.env` file and must not be committed to the repository.

### Safety and Validation

AI-generated policies are not deployed directly.

Before deployment, the system applies deterministic validation to ensure that:

- Only predefined network hosts are used.
- Only supported firewall actions are accepted.
- Policies target the examination server.
- Contradictory or malformed rules are rejected.
- Ambiguous instructions require clarification.
- Human approval is obtained before network changes are applied.

The AI is responsible for interpreting intent; deterministic application logic controls whether the resulting policy can be deployed.

### Drift Detection and Recovery

The system includes a monitoring mechanism that compares the actual firewall configuration with the approved policy.

The administrator can use the following commands:

| Command | Description |
|---|---|
| `check` | Check whether the network configuration matches the approved policy. |
| `break` | Simulate drift by removing the student blocking rule. |
| `fix` | Request recovery of the approved policy. |
| `quit` | Exit the drift monitor. |

Recovery requires administrator approval. After recovery, the system verifies the expected connectivity and records the result in the audit log.

## Project Structure

```text
intent-based-networking/
├── agent/
│   ├── audit_logger.py
│   ├── deployment_manager.py
│   ├── drift_detector.py
│   ├── ibn_graph.py
│   ├── intent_parser.py
│   ├── main.py
│   ├── mininet_deployer.py
│   ├── policy_validator.py
│   └── verifier.py
├── logs/
│   └── audit.jsonl
├── network/
│   └── university_topology.py
├── policies/
│   ├── manual_baseline.md
│   └── manual_baseline.sh
├── tests/
├── .env.example
├── .gitignore
├── README.md
└── requirements.txt
```

## Installation and Setup

### Prerequisites

The project was developed and tested in an Ubuntu 22.04 environment with Python 3.10.

Required system components:

- Python 3.10 or later
- Mininet
- Open vSwitch
- Git
- An active network connection for cloud AI providers

Install the system dependencies:

```bash
sudo apt update
sudo apt install mininet openvswitch-switch python3-venv python3-pip git
```

### Clone the Repository

```bash
git clone https://github.com/siyabongankosid/intent-based-networking.git
cd intent-based-networking
```

### Create the Virtual Environment

Mininet is installed at the Ubuntu system level. The virtual environment must therefore be created with access to system-installed Python packages.

```bash
python3 -m venv --system-site-packages .venv
source .venv/bin/activate
```

### Install Python Dependencies

```bash
pip install -r requirements.txt
```

### Configure API Credentials

Create a `.env` file in the project root:

```bash
nano .env
```

Add your provider credentials:

```env
ORCAROUTER_API_KEY=your_orcarouter_api_key
GOOGLE_API_KEY=your_google_api_key
```

Replace the example values with your own API keys. Do not commit `.env` to Git.

### Configure Ollama (Optional Fallback)

The final fallback uses Ollama running on the Windows host.

The current configuration expects:

- Model: `llama3.2:3b`
- Host address: `192.168.119.1`
- Port: `11434`

Ensure Ollama is running, the model is available, and the Ubuntu VM can reach the Windows host at the configured address.

If using a different environment, update the Ollama URL in `agent/intent_parser.py`.

## Running the Project

Start the main workflow from the project root:

```bash
sudo .venv/bin/python agent/ibn_graph.py --deploy
```

The system will:

1. Receive the administrator's natural-language instruction.
2. Interpret it using the available AI providers.
3. Validate the generated policy.
4. Generate the required firewall commands.
5. Request administrator approval.
6. Deploy the approved rules inside Mininet.
7. Verify network connectivity.
8. Record the result in the audit log.

After successful deployment, the drift monitoring interface allows the administrator to check, simulate, and recover from configuration drift.

## Testing

The `tests/` directory contains tests covering:

- Intent clarity and validation.
- Firewall deployment and rollback.
- Network access verification.
- Mininet namespace isolation.
- Drift detection and recovery safety.

Tests can be run individually from the project root using Python. Tests that interact with Mininet or network namespaces may require root privileges.

## Audit Logging

Workflow events and deployment results are recorded in:

```text
logs/audit.jsonl
```

The audit log uses JSON Lines format, with each line representing an individual event.

## Security Considerations

- AI-generated policies are validated before deployment.
- Human approval is required before network changes.
- Firewall commands are restricted to predefined hosts and supported actions.
- Deployment failures trigger restoration mechanisms.
- Unexpected firewall rules are not silently overwritten during drift recovery.
- API credentials must remain in the local `.env` file.

## Technologies Used

- **Python:** Main implementation language.
- **LangGraph:** Workflow orchestration.
- **LangChain:** Integration with AI providers.
- **DeepSeek:** Primary natural-language interpretation model.
- **Google Gemini:** Secondary AI provider.
- **Ollama:** Local fallback model.
- **Mininet:** Network emulation.
- **Open vSwitch:** Virtual network switching.
- **iptables:** Firewall policy enforcement.
- **Ubuntu:** Development and execution environment.

## Author

Developed as a Master's project in Intelligent Systems Engineering (Ingénierie des Systèmes Intelligents) by Siyabonga Nkosi Daka.