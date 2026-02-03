"""
MCP Server for Risk Monitor Agent
Provides filesystem-based tools for decision persistence and reporting
No external APIs required - fully free and deployable
"""

import json
import os
from datetime import datetime
from pathlib import Path
from typing import Any, Dict, List
import csv


class MCPToolkit:
    """MCP-style tools for the Risk Monitor Agent"""
    
    def __init__(self, output_dir: str = "mcp_outputs"):
        """
        Initialize MCP toolkit
        
        Args:
            output_dir: Directory for MCP tool outputs
        """
        self.output_dir = Path(output_dir)
        self.output_dir.mkdir(exist_ok=True)
        
        # Create subdirectories
        (self.output_dir / "reports").mkdir(exist_ok=True)
        (self.output_dir / "alerts").mkdir(exist_ok=True)
        (self.output_dir / "logs").mkdir(exist_ok=True)
    
    def log_decision(self, decision: Dict[str, Any]) -> str:
        """
        MCP Tool: Log decision to persistent storage
        
        Args:
            decision: Decision object from orchestrator
            
        Returns:
            Path to log file
        """
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        log_file = self.output_dir / "logs" / f"decision_{timestamp}.json"
        
        with open(log_file, 'w') as f:
            json.dump(decision, f, indent=2)
        
        return str(log_file)
    
    def create_alert_file(self, decisions: List[Dict[str, Any]], action: str) -> str:
        """
        MCP Tool: Create alert file for escalations/alerts
        
        Args:
            decisions: List of decisions to alert on
            action: Action type (ESCALATE or ALERT)
            
        Returns:
            Path to alert file
        """
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        alert_file = self.output_dir / "alerts" / f"{action.lower()}_{timestamp}.txt"
        
        with open(alert_file, 'w') as f:
            f.write(f"{'='*80}\n")
            f.write(f"RISK MONITOR ALERT - {action}\n")
            f.write(f"Generated: {datetime.now().isoformat()}\n")
            f.write(f"Total Items: {len(decisions)}\n")
            f.write(f"{'='*80}\n\n")
            
            for i, decision in enumerate(decisions, 1):
                f.write(f"{i}. {decision['title']}\n")
                f.write(f"   Source: {decision['source']}\n")
                f.write(f"   Reason: {decision['reason']}\n")
                f.write(f"   Link: {decision['link']}\n")
                f.write(f"   Scores: Critical={decision['scores'].get('critical cybersecurity incident', 0):.2f}, ")
                f.write(f"High={decision['scores'].get('high risk vulnerability', 0):.2f}\n")
                f.write(f"\n")
        
        return str(alert_file)
    
    def generate_csv_report(self, decisions: List[Dict[str, Any]]) -> str:
        """
        MCP Tool: Generate CSV report of all decisions
        
        Args:
            decisions: List of all decisions
            
        Returns:
            Path to CSV file
        """
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        csv_file = self.output_dir / "reports" / f"report_{timestamp}.csv"
        
        with open(csv_file, 'w', newline='', encoding='utf-8') as f:
            fieldnames = [
                'timestamp', 'action', 'title', 'source', 'reason',
                'critical_score', 'high_score', 'moderate_score', 'info_score',
                'is_duplicate', 'link'
            ]
            writer = csv.DictWriter(f, fieldnames=fieldnames)
            writer.writeheader()
            
            for decision in decisions:
                scores = decision['scores']
                writer.writerow({
                    'timestamp': decision['timestamp'],
                    'action': decision['action'],
                    'title': decision['title'],
                    'source': decision['source'],
                    'reason': decision['reason'],
                    'critical_score': scores.get('critical cybersecurity incident', 0),
                    'high_score': scores.get('high risk vulnerability', 0),
                    'moderate_score': scores.get('moderate security issue', 0),
                    'info_score': scores.get('informational news', 0),
                    'is_duplicate': decision['is_duplicate'],
                    'link': decision['link']
                })
        
        return str(csv_file)
    
    def generate_markdown_report(self, decisions: List[Dict[str, Any]]) -> str:
        """
        MCP Tool: Generate markdown report
        
        Args:
            decisions: List of all decisions
            
        Returns:
            Path to markdown file
        """
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        md_file = self.output_dir / "reports" / f"report_{timestamp}.md"
        
        # Organize by action
        organized = {'ESCALATE': [], 'ALERT': [], 'LOG': [], 'IGNORE': []}
        for decision in decisions:
            action = decision['action']
            if action in organized:
                organized[action].append(decision)
        
        with open(md_file, 'w') as f:
            f.write(f"# Risk Monitor Report\n\n")
            f.write(f"**Generated:** {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n\n")
            f.write(f"**Total Decisions:** {len(decisions)}\n\n")
            
            f.write(f"## Summary\n\n")
            f.write(f"- ESCALATE: {len(organized['ESCALATE'])}\n")
            f.write(f"- ALERT: {len(organized['ALERT'])}\n")
            f.write(f"- LOG: {len(organized['LOG'])}\n")
            f.write(f"- IGNORE: {len(organized['IGNORE'])}\n\n")
            
            for action in ['ESCALATE', 'ALERT', 'LOG', 'IGNORE']:
                if organized[action]:
                    icon = {'ESCALATE': '🔴', 'ALERT': '🟠', 'LOG': '🟡', 'IGNORE': '⚪'}[action]
                    f.write(f"## {icon} {action}\n\n")
                    
                    for decision in organized[action]:
                        f.write(f"### {decision['title']}\n\n")
                        f.write(f"**Source:** {decision['source']}\n\n")
                        f.write(f"**Reason:** {decision['reason']}\n\n")
                        f.write(f"**Risk Scores:**\n")
                        for label, score in decision['scores'].items():
                            f.write(f"- {label}: {score:.3f}\n")
                        f.write(f"\n[Read More]({decision['link']})\n\n")
                        f.write(f"---\n\n")
        
        return str(md_file)
    
    def create_json_snapshot(self, decisions: List[Dict[str, Any]], stats: Dict) -> str:
        """
        MCP Tool: Create complete JSON snapshot
        
        Args:
            decisions: List of all decisions
            stats: Memory statistics
            
        Returns:
            Path to JSON file
        """
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        json_file = self.output_dir / "reports" / f"snapshot_{timestamp}.json"
        
        snapshot = {
            'metadata': {
                'generated_at': datetime.now().isoformat(),
                'total_decisions': len(decisions),
                'memory_stats': stats
            },
            'decisions': decisions
        }
        
        with open(json_file, 'w') as f:
            json.dump(snapshot, f, indent=2)
        
        return str(json_file)
    
    def get_output_files(self) -> Dict[str, List[str]]:
        """
        List all MCP-generated files
        
        Returns:
            Dictionary of file types and their paths
        """
        return {
            'reports': [str(f) for f in (self.output_dir / "reports").glob("*")],
            'alerts': [str(f) for f in (self.output_dir / "alerts").glob("*")],
            'logs': [str(f) for f in (self.output_dir / "logs").glob("*")]
        }
    
    def cleanup_old_files(self, days: int = 7):
        """
        Clean up files older than specified days
        
        Args:
            days: Number of days to keep files
        """
        import time
        cutoff = time.time() - (days * 86400)
        
        for category in ['reports', 'alerts', 'logs']:
            for file in (self.output_dir / category).glob("*"):
                if file.stat().st_mtime < cutoff:
                    file.unlink()