## Risk Monitor Agent

In this project, I am implementing MCP based autonomous Risk Monitoring agent 

## Project Structure (Plan)

```
risk_monitor_agent/
│
├── fetchers/
│   └── news_fetcher.py          # RSS feed ingestion and normalization
│
├── llm/
│   └── evaluator.py             # Transformer-based risk scoring
│
├── policy/
│   └── risk_policy.py           # Deterministic MCP decision rules
│
├── memory/
│   ├── state.json               # Persistent memory store
│   └── memory_store.py          # Duplicate detection logic
│
├── ui/
│   └── app.py                   # Streamlit dashboard
│
├── orchestrator.py              # Central agent control loop
└── requirements.txt             # Python dependencies
```

## Workflow

```
+----------------------------------------------------+
|                LIVE RISK SOURCES                   |
|  (The Hacker News, BleepingComputer RSS Feeds)     |
+---------------------------+------------------------+
                            |
                            v
+----------------------------------------------------+
|                 NEWS FETCHER TOOL                  |
|        - Fetch RSS feeds                           |
|        - Normalize articles                        |
+---------------------------+------------------------+
                            |
                            v
+----------------------------------------------------+
|                PREPROCESSING LAYER                 |
|        - Title + summary merge                     |
|        - Text cleanup                              |
+---------------------------+------------------------+
                            |
                            v
+----------------------------------------------------+
|              ML EVALUATION LAYER                   |
|   Transformer Model (DistilBERT MNLI)              |
|                                                    |
|   Output: Probabilistic Risk Signals               |
|   - critical                                      |
|   - high                                          |
|   - moderate                                      |
|   - informational                                 |
+---------------------------+------------------------+
                            |
                            v
+----------------------------------------------------+
|              MCP POLICY ENGINE                     |
|   Deterministic Rule-Based Control                 |
|                                                    |
|   if critical > 0.75   -> ESCALATE                 |
|   if high > 0.60       -> ALERT                    |
|   if moderate > 0.40   -> LOG                      |
|   else                 -> IGNORE                   |
+---------------------------+------------------------+
                            |
                            v
+---------------------------+------------------------+
|                        DECISION                    |
+-----------+-----------+-----------+----------------+
            |           |           |
            v           v           v
     +-----------+  +-----------+  +-----------+
     | ESCALATE  |  |  ALERT    |  |   LOG     |
     | (Critical)|  | (Medium)  |  | (Low)     |
     +-----------+  +-----------+  +-----------+
            |
            v
+----------------------------------------------------+
|                  MEMORY STORE                      |
|   - Track seen incidents                           |
|   - Suppress duplicates                            |
|   - Reduce alert fatigue                           |
+---------------------------+------------------------+
                            |
                            v
+----------------------------------------------------+
|                STREAMLIT DASHBOARD                 |
|   - Live risk feed                                 |
|   - Decisions & reasons                            |
|   - Probability scores                             |
+----------------------------------------------------+
```

## Tools implemented(till now):

1. **fetch_news**: Fetch latest cybersecurity news from RSS feeds, normalize the fetched articles and returns the list of dictionaries containing each article's data