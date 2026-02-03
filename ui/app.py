"""
Streamlit User Interface
Displays agent decisions in real-time
Not a chat interface - purely decision monitoring
NOW WITH MCP TOOL INTEGRATION
"""

import streamlit as st
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))

from orchestrator import RiskMonitorAgent


st.set_page_config(
    page_title="Risk Monitor Agent",
    page_icon="shield",
    layout="wide"
)


def initialize_agent():
    """Initialize agent with caching"""
    if 'agent' not in st.session_state:
        st.session_state.agent = RiskMonitorAgent(enable_mcp=True)
        st.session_state.decisions = []


def display_decision_card(decision: dict, color: str, icon: str):
    """Display a single decision in a card format"""
    with st.container():
        st.markdown(f"### {icon} {decision['title']}")
        
        col1, col2 = st.columns([3, 1])
        
        with col1:
            st.markdown(f"**Source:** {decision['source']}")
            st.markdown(f"**Decision:** {decision['action']}")
            st.markdown(f"**Reason:** {decision['reason']}")
            
            if decision['is_duplicate']:
                st.warning("Duplicate detected - severity downgraded")
            
            st.markdown(f"*{decision['summary']}*")
        
        with col2:
            st.markdown("**Risk Scores:**")
            for label, score in decision['scores'].items():
                label_short = label.replace("cybersecurity incident", "incident").replace("security issue", "issue")
                st.progress(score, text=f"{label_short}: {score:.2f}")
        
        st.markdown(f"[Read Full Article]({decision['link']})")
        st.divider()


def display_mcp_files():
    """Display MCP-generated files"""
    files = st.session_state.agent.get_mcp_files()
    
    if not any(files.values()):
        st.info("No MCP files generated yet. Run a monitoring cycle to create reports.")
        return
    
    st.subheader("MCP Generated Files")
    
    tab1, tab2, tab3 = st.tabs(["Reports", "Alerts", "Logs"])
    
    with tab1:
        if files.get('reports'):
            st.markdown("**Generated Reports:**")
            for file_path in sorted(files['reports'], reverse=True)[:10]:
                file_name = Path(file_path).name
                with open(file_path, 'r') as f:
                    content = f.read()
                
                with st.expander(f"📄 {file_name}"):
                    if file_name.endswith('.json'):
                        st.json(content)
                    elif file_name.endswith('.csv'):
                        st.code(content, language='csv')
                    elif file_name.endswith('.md'):
                        st.markdown(content)
                    
                    st.download_button(
                        label="Download",
                        data=content,
                        file_name=file_name,
                        key=f"download_{file_name}"
                    )
        else:
            st.info("No reports available")
    
    with tab2:
        if files.get('alerts'):
            st.markdown("**Generated Alerts:**")
            for file_path in sorted(files['alerts'], reverse=True)[:10]:
                file_name = Path(file_path).name
                with open(file_path, 'r') as f:
                    content = f.read()
                
                icon = "🔴" if "escalate" in file_name else "🟠"
                with st.expander(f"{icon} {file_name}"):
                    st.text(content)
                    st.download_button(
                        label="Download",
                        data=content,
                        file_name=file_name,
                        key=f"download_{file_name}"
                    )
        else:
            st.info("No alerts generated")
    
    with tab3:
        if files.get('logs'):
            st.markdown("**Decision Logs:**")
            for file_path in sorted(files['logs'], reverse=True)[:20]:
                file_name = Path(file_path).name
                with open(file_path, 'r') as f:
                    content = f.read()
                
                with st.expander(f"📝 {file_name}"):
                    st.json(content)
        else:
            st.info("No logs available")


def main():
    """Main Streamlit application"""
    
    initialize_agent()
    
    st.title("Risk Monitor Agent")
    st.markdown("**Autonomous cybersecurity risk assessment with MCP tools**")
    st.markdown("---")
    
    with st.sidebar:
        st.header("Agent Control")
        
        if st.button("Fetch Live Risk Feed", type="primary", use_container_width=True):
            with st.spinner("Agent running monitoring cycle..."):
                st.session_state.decisions = st.session_state.agent.run_monitoring_cycle()
            st.success("Monitoring cycle complete")
            st.rerun()
        
        st.markdown("---")
        
        st.subheader("Memory Statistics")
        stats = st.session_state.agent.get_memory_stats()
        st.metric("Total Seen", stats['total_seen'])
        st.metric("Total Processed", stats['total_processed'])
        if stats['last_updated']:
            st.text(f"Last Updated:\n{stats['last_updated'][:19]}")
        
        st.markdown("---")
        
        st.subheader("System Info")
        st.text("Model: distilbert-mnli")
        st.text("Mode: CPU-only")
        st.text("Type: Autonomous Agent")
        st.text("MCP: Enabled")
        
        st.markdown("---")
        
        # MCP file management
        files = st.session_state.agent.get_mcp_files()
        total_files = sum(len(f) for f in files.values())
        st.metric("MCP Files", total_files)
    
    # Main tabs
    tab1, tab2 = st.tabs(["Live Decisions", "MCP Files"])
    
    with tab1:
        if not st.session_state.decisions:
            st.info("Click 'Fetch Live Risk Feed' to start monitoring")
            
            st.markdown("### How This Agent Works")
            st.markdown("""
            1. **Fetch**: Retrieves live news from cybersecurity RSS feeds
            2. **Evaluate**: ML model scores content for risk levels
            3. **Decide**: Deterministic policy applies control rules
            4. **Remember**: Memory prevents duplicate alerts
            5. **MCP Tools**: Generate reports, alerts, and logs
            6. **Present**: Structured decisions displayed below
            """)
        
        else:
            organized = st.session_state.agent.get_decisions_by_action(st.session_state.decisions)
            
            col1, col2, col3, col4 = st.columns(4)
            with col1:
                st.metric("ESCALATE", len(organized['ESCALATE']), delta=None, delta_color="inverse")
            with col2:
                st.metric("ALERT", len(organized['ALERT']))
            with col3:
                st.metric("LOG", len(organized['LOG']))
            with col4:
                st.metric("IGNORE", len(organized['IGNORE']))
            
            st.markdown("---")
            
            if organized['ESCALATE']:
                st.header("Critical - ESCALATE")
                for decision in organized['ESCALATE']:
                    display_decision_card(decision, "red", "🔴")
            
            if organized['ALERT']:
                st.header("High Priority - ALERT")
                for decision in organized['ALERT']:
                    display_decision_card(decision, "orange", "🟠")
            
            if organized['LOG']:
                st.header("Medium Priority - LOG")
                for decision in organized['LOG']:
                    display_decision_card(decision, "yellow", "🟡")
            
            if organized['IGNORE']:
                with st.expander(f"Low Priority - IGNORE ({len(organized['IGNORE'])} items)"):
                    for decision in organized['IGNORE']:
                        display_decision_card(decision, "gray", "⚪")
    
    with tab2:
        display_mcp_files()


if __name__ == "__main__":
    main()