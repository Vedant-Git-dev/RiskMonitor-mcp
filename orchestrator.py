"""
Agent Orchestrator
Central control loop that coordinates all components
"""

from typing import List, Dict
from fetchers.news_fetcher import NewsFetcher
from llm.evaluator import RiskEvaluator
from policy.risk_policy import RiskPolicy
from memory.memory_store import MemoryStore
from mcp.mcp_toolkit import MCPToolkit
from datetime import datetime


class RiskMonitorAgent:
    """Autonomous agent for real-time cybersecurity risk monitoring"""
    
    def __init__(self, enable_mcp: bool = True):
        """
        Initialize all agent components
        
        Args:
            enable_mcp: Enable MCP toolkit for persistence and reporting
        """
        print("Initializing Risk Monitor Agent...")
        
        self.fetcher = NewsFetcher(max_articles=15)
        self.evaluator = RiskEvaluator()
        self.policy = RiskPolicy()
        self.memory = MemoryStore()
        
        # Initialize MCP toolkit
        self.enable_mcp = enable_mcp
        if self.enable_mcp:
            self.mcp = MCPToolkit()
            print("MCP toolkit enabled")
        
        print("Agent initialization complete")
    
    def run_monitoring_cycle(self) -> List[Dict]:
        """
        Execute one complete monitoring cycle
        This is the main agent loop
        
        Returns:
            List of decision objects with full context
        """
        print(f"\n[{datetime.now().strftime('%Y-%m-%d %H:%M:%S')}] Starting monitoring cycle...")
        
        print("Fetching live news feeds...")
        articles = self.fetcher.fetch_all()
        print(f"Retrieved {len(articles)} articles")
        
        decisions = []
        
        for i, article in enumerate(articles, 1):
            print(f"Processing article {i}/{len(articles)}: {article['title'][:50]}...")
            
            is_duplicate = self.memory.is_duplicate(article['title'])
            
            text = self.fetcher.get_article_text(article)
            
            scores = self.evaluator.evaluate(text)
            
            action, reason = self.policy.decide(scores, is_duplicate)
            
            self.memory.add_title(article['title'])
            
            decision = {
                'title': article['title'],
                'summary': article['summary'][:200] + '...',
                'source': article['source'],
                'link': article['link'],
                'action': action,
                'reason': reason,
                'scores': scores,
                'is_duplicate': is_duplicate,
                'timestamp': datetime.now().isoformat()
            }
            
            decisions.append(decision)
            
            # MCP Tool: Log individual decision
            if self.enable_mcp:
                self.mcp.log_decision(decision)
        
        # MCP Tool: Generate reports after cycle
        if self.enable_mcp and decisions:
            self._execute_mcp_tools(decisions)
        
        print(f"Monitoring cycle complete. Processed {len(decisions)} items.\n")
        return decisions
    
    def _execute_mcp_tools(self, decisions: List[Dict]):
        """
        Execute MCP tools for reporting and alerting
        
        Args:
            decisions: List of all decisions from this cycle
        """
        print("\nExecuting MCP tools...")
        
        # Organize decisions
        organized = self.get_decisions_by_action(decisions)
        
        # Create alert files for critical items
        if organized['ESCALATE']:
            alert_path = self.mcp.create_alert_file(organized['ESCALATE'], 'ESCALATE')
            print(f"Created escalation alert: {alert_path}")
        
        if organized['ALERT']:
            alert_path = self.mcp.create_alert_file(organized['ALERT'], 'ALERT')
            print(f"Created high-priority alert: {alert_path}")
        
        # Generate reports
        csv_path = self.mcp.generate_csv_report(decisions)
        print(f"Generated CSV report: {csv_path}")
        
        md_path = self.mcp.generate_markdown_report(decisions)
        print(f"Generated Markdown report: {md_path}")
        
        snapshot_path = self.mcp.create_json_snapshot(decisions, self.memory.get_stats())
        print(f"Created JSON snapshot: {snapshot_path}")
        
        print("MCP tools execution complete\n")
    
    def get_decisions_by_action(self, decisions: List[Dict]) -> Dict[str, List[Dict]]:
        """
        Organize decisions by action type for UI display
        
        Args:
            decisions: List of decision objects
            
        Returns:
            Dictionary mapping actions to their decisions
        """
        organized = {
            'ESCALATE': [],
            'ALERT': [],
            'LOG': [],
            'IGNORE': []
        }
        
        for decision in decisions:
            action = decision['action']
            if action in organized:
                organized[action].append(decision)
        
        return organized
    
    def get_memory_stats(self) -> dict:
        """Get current memory statistics"""
        return self.memory.get_stats()
    
    def get_mcp_files(self) -> Dict[str, List[str]]:
        """
        Get all MCP-generated files
        
        Returns:
            Dictionary of file categories and paths
        """
        if self.enable_mcp:
            return self.mcp.get_output_files()
        return {}