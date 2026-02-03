# Real-Time Risk Monitor Agent with MCP Tools

**An autonomous AI agent system for cybersecurity risk assessment**

[![Python 3.10+](https://img.shields.io/badge/python-3.10+-blue.svg)](https://www.python.org/downloads/)
[![Streamlit](https://img.shields.io/badge/Streamlit-1.31-FF4B4B.svg)](https://streamlit.io)

---

## Overview
This is an autonomous decision-making agent that:
- Monitors live cybersecurity news feeds
- Evaluates risk using machine learning
- Applies deterministic control logic (MCP-style)
- Uses MCP tools for persistence, reporting, and alerting
- Presents actionable decisions through a real-time dashboard

---

### MCP Integration

**Filesystem-based MCP tools** that work on free hosting (Render):
- ✅ **Decision Logging**: Every decision persisted to JSON
- ✅ **Alert Files**: Automatic escalation/alert file generation
- ✅ **CSV Reports**: Exportable spreadsheet format
- ✅ **Markdown Reports**: Human-readable documentation
- ✅ **JSON Snapshots**: Complete state capture
- ✅ **No External APIs**: 100% free and deployable

---

## MCP Tools Architecture

```mermaid
graph TB
    subgraph Agent[Risk Monitor Agent Core]
        Fetch[Fetch News]
        Eval[ML Evaluation]
        Policy[Policy Decision]
        Memory[Memory Check]
    end
    
    subgraph MCP[MCP Toolkit]
        Log[Decision Logger]
        Alert[Alert Generator]
        CSV[CSV Report]
        MD[Markdown Report]
        JSON[JSON Snapshot]
    end
    
    subgraph Storage[Filesystem Storage]
        Logs[mcp_outputs/logs/]
        Alerts[mcp_outputs/alerts/]
        Reports[mcp_outputs/reports/]
    end
    
    Fetch --> Eval
    Eval --> Policy
    Policy --> Memory
    Memory --> Log
    Memory --> Alert
    Memory --> CSV
    Memory --> MD
    Memory --> JSON
    
    Log --> Logs
    Alert --> Alerts
    CSV --> Reports
    MD --> Reports
    JSON --> Reports
    
    Logs --> UI[Streamlit UI]
    Alerts --> UI
    Reports --> UI
    
    style MCP fill:#ffe1e1
    style Storage fill:#e1f0ff
    style UI fill:#e1f5e1
```

---

## Updated Project Structure

```
risk_monitor_agent/
│
├── fetchers/
│   └── news_fetcher.py          # RSS feed ingestion
│
├── llm/
│   └── evaluator.py             # ML risk scoring
│
├── policy/
│   └── risk_policy.py           # MCP-style decision rules
│
├── memory/
│   ├── state.json               # Persistent memory
│   └── memory_store.py          # Duplicate detection
│
├── mcp/                         # NEW: MCP TOOLKIT
│   └── mcp_toolkit.py          # Filesystem-based tools
│
├── mcp_outputs/                 # NEW: MCP OUTPUTS
│   ├── logs/                    # Decision logs (JSON)
│   ├── alerts/                  # Alert files (TXT)
│   └── reports/                 # Reports (CSV, MD, JSON)
│
├── ui/
│   └── app.py                   # Streamlit dashboard
│
├── orchestrator.py              # Agent control loop
├── start.sh                     # Render deployment
└── requirements.txt
```

---

## MCP Tools Explained

### 1. Decision Logger

**Purpose**: Persist every decision to disk
**Format**: JSON
**Location**: `mcp_outputs/logs/decision_TIMESTAMP.json`

```json
{
  "title": "Critical Zero-Day in Windows Kernel",
  "action": "ESCALATE",
  "reason": "Critical incident detected (score: 0.89)",
  "scores": {...},
  "timestamp": "2025-01-31T10:30:45"
}
```

### 2. Alert Generator

**Purpose**: Create text files for critical/high priority items
**Format**: Plain text
**Location**: `mcp_outputs/alerts/escalate_TIMESTAMP.txt`

```
================================================================================
RISK MONITOR ALERT - ESCALATE
Generated: 2025-01-31T10:30:45
Total Items: 3
================================================================================

1. Critical Zero-Day in Windows Kernel
   Source: The Hacker News
   Reason: Critical incident detected (score: 0.89)
   Link: https://...
```

### 3. CSV Report

**Purpose**: Export all decisions to spreadsheet format
**Format**: CSV
**Location**: `mcp_outputs/reports/report_TIMESTAMP.csv`

Columns: timestamp, action, title, source, reason, scores, link

### 4. Markdown Report

**Purpose**: Human-readable documentation
**Format**: Markdown
**Location**: `mcp_outputs/reports/report_TIMESTAMP.md`

Organized by priority level with full context.

### 5. JSON Snapshot

**Purpose**: Complete state capture with metadata
**Format**: JSON
**Location**: `mcp_outputs/reports/snapshot_TIMESTAMP.json`

Includes all decisions + memory statistics.

---

## Using MCP Tools

### Automatic Execution

MCP tools run automatically after each monitoring cycle:

1. Click "Fetch Live Risk Feed"
2. Agent processes articles
3. MCP tools execute automatically:
   - Individual decisions logged
   - Alert files created for ESCALATE/ALERT
   - Reports generated (CSV, Markdown, JSON)

### Viewing MCP Files

Access the **MCP Files** tab in the Streamlit UI:

- **Reports**: Download CSV, Markdown, or JSON snapshots
- **Alerts**: View/download escalation and alert files
- **Logs**: Browse individual decision logs

### Manual Tool Execution

```python
from mcp.mcp_toolkit import MCPToolkit

mcp = MCPToolkit()

# Generate specific reports
csv_path = mcp.generate_csv_report(decisions)
md_path = mcp.generate_markdown_report(decisions)

# Create alert file
alert_path = mcp.create_alert_file(critical_decisions, 'ESCALATE')
```

---

## Deployment on Render (Free Tier)

### Step 1: Prepare Repository

```bash
chmod +x start.sh
```

### Step 2: Create Render Web Service

1. Go to [Render Dashboard](https://dashboard.render.com/)
2. Click **New** → **Web Service**
3. Connect your Git repository
4. Configure:
   - **Name**: risk-monitor-agent
   - **Environment**: Python 3
   - **Build Command**: `pip install -r requirements.txt`
   - **Start Command**: `./start.sh`
   - **Instance Type**: Free

### Step 3: Persistent Disk (Optional)

For persistent MCP files across deployments:

1. In Render service settings → **Disks**
2. Add disk: `/opt/render/project/src/mcp_outputs`
3. Size: 1GB (free tier)

**Note**: Without persistent disk, MCP files reset on each deployment. They still work for session-based monitoring.

---

## How It Works

### Agent Loop with MCP

```
FETCH → EVALUATE → DECIDE → REMEMBER → MCP TOOLS → PRESENT
```

**New MCP Stage**:
- Logs each decision individually
- Generates alert files for critical items
- Creates comprehensive reports
- All outputs available via UI

### Why These MCP Tools?

**Filesystem-based = Free & Deployable**:
- No API costs (unlike Slack, email services)
- No authentication required
- Works on Render free tier
- Portable between environments

**Production Benefits**:
- Audit trail (every decision logged)
- Export capability (CSV for analysis)
- Alert documentation (sharable text files)
- State snapshots (JSON for backup)

---

## MCP Tool Configuration

### Change Output Directory

```python
# In orchestrator.py
agent = RiskMonitorAgent(enable_mcp=True)

# Custom output directory
from mcp.mcp_toolkit import MCPToolkit
agent.mcp = MCPToolkit(output_dir="custom_outputs")
```

### Cleanup Old Files

```python
# Remove files older than 7 days
agent.mcp.cleanup_old_files(days=7)
```

### Disable MCP Tools

```python
# Initialize without MCP
agent = RiskMonitorAgent(enable_mcp=False)
```

---

## Technology Stack

| Component | Technology | Purpose |
|-----------|-----------|---------|
| **UI Framework** | Streamlit | Real-time dashboard |
| **ML Model** | DistilBERT-MNLI | Zero-shot classification |
| **Data Sources** | RSS Feeds | Live cybersecurity news |
| **Policy Engine** | Python | Deterministic decisions |
| **Memory** | JSON file | Persistent state |
| **MCP Tools** | Filesystem | Reports, alerts, logs |
| **Deployment** | Render | Free-tier hosting |

---

## MCP vs Traditional Agent Frameworks

| Feature | This Agent | LangChain | AutoGPT |
|---------|-----------|-----------|---------|
| **Control** | Code-based rules | Prompt-based | Prompt-based |
| **Tools** | Filesystem MCP | API-heavy | API-heavy |
| **Cost** | $0 | $$ (APIs) | $$$ (APIs) |
| **Determinism** | 100% | ~60% | ~40% |
| **Explainability** | Full trace | Limited | Black box |
| **Deployment** | Free tier | Requires paid | Requires paid |

---

## Limitations

- **Filesystem-only**: No cloud storage integration (by design for free deployment)
- **No real-time notifications**: Files generated, not pushed
- **Manual download**: Users must download reports from UI
- **Session-based without persistent disk**: Files reset on redeploy (unless using Render disk)

---

## Contributing

Fork and adapt for your needs.**

---

## Acknowledgments

- **Hugging Face**: Transformers library
- **Streamlit**: UI framework
- **The Hacker News & Bleeping Computer**: RSS feeds
- **MCP Community**: Inspiration for tool design

---
