"""
HOD PORTAL
Management dashboard with AI-powered insights
"""

import streamlit as st
import sys
from datetime import datetime
from pathlib import Path
import pandas as pd
import plotly.express as px

sys.path.append(str(Path(__file__).parent))

import config_demo as config
from database_demo import DemoDatabase
from ai_engine_demo import ProductionAI

# Page config
st.set_page_config(
    page_title=f"{config.APP_NAME} - HOD Portal",
    page_icon="👨‍💼",
    layout="wide"
)

# Custom CSS
st.markdown(f"""
<style>
    .main-header {{
        background: linear-gradient(90deg, {config.PRIMARY_COLOR} 0%, {config.SECONDARY_COLOR} 100%);
        padding: 2rem;
        border-radius: 10px;
        color: white;
        text-align: center;
        margin-bottom: 2rem;
    }}
    .metric-card {{
        background: white;
        padding: 1.5rem;
        border-radius: 10px;
        box-shadow: 0 2px 8px rgba(0,0,0,0.1);
        text-align: center;
    }}
    .priority-high {{
        background-color: {config.DANGER_COLOR}20;
        border-left: 5px solid {config.DANGER_COLOR};
        padding: 1rem;
        margin: 0.5rem 0;
        border-radius: 5px;
    }}
    .priority-medium {{
        background-color: {config.WARNING_COLOR}20;
        border-left: 5px solid {config.WARNING_COLOR};
        padding: 1rem;
        margin: 0.5rem 0;
        border-radius: 5px;
    }}
    .priority-low {{
        background-color: {config.SUCCESS_COLOR}20;
        border-left: 5px solid {config.SUCCESS_COLOR};
        padding: 1rem;
        margin: 0.5rem 0;
        border-radius: 5px;
    }}
    .ai-insight {{
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        color: white;
        padding: 1rem;
        border-radius: 8px;
        margin: 1rem 0;
    }}
    .recognition-badge {{
        display: inline-block;
        padding: 0.5rem 1rem;
        border-radius: 20px;
        font-weight: bold;
        margin: 0.25rem;
    }}
</style>
""", unsafe_allow_html=True)

# Initialize
if 'db' not in st.session_state:
    st.session_state.db = DemoDatabase(config.DATABASE_PATH)

if 'ai' not in st.session_state:
    st.session_state.ai = ProductionAI()

if 'logged_in_hod' not in st.session_state:
    st.session_state.logged_in_hod = None

# Header
st.markdown(f"""
<div class="main-header">
    <h1>👨‍💼 {config.APP_NAME}</h1>
    <h3>HOD Management Portal - AI-Powered Insights</h3>
    <p>{config.COMPANY_NAME}</p>
</div>
""", unsafe_allow_html=True)

# Login
if not st.session_state.logged_in_hod:
    st.subheader("🔐 HOD Login")
    
    col1, col2, col3 = st.columns([1,2,1])
    
    with col2:
        dept_options = {f"{v['name']} - {v['hod_name']}": k for k, v in config.DEPARTMENTS.items()}
        selected = st.selectbox("Select Your Department", options=list(dept_options.keys()))
        
        if st.button("🔐 Login as HOD"):
            dept_code = dept_options[selected]
            st.session_state.logged_in_hod = {
                'dept_code': dept_code,
                'dept_name': config.DEPARTMENTS[dept_code]['name'],
                'hod_name': config.DEPARTMENTS[dept_code]['hod_name'],
                'email': config.DEPARTMENTS[dept_code]['email']
            }
            st.rerun()

else:
    # Logged in view
    hod = st.session_state.logged_in_hod
    
    col1, col2 = st.columns([3, 1])
    with col1:
        st.write(f"**Logged in as:** {hod['hod_name']} - {hod['dept_name']} Department")
    with col2:
        if st.button("🚪 Logout"):
            st.session_state.logged_in_hod = None
            st.rerun()
    
    st.divider()
    
    # Get department suggestions
    dept_suggestions = st.session_state.db.get_suggestions_by_dept(hod['dept_code'])
    stats = st.session_state.db.get_statistics(hod['dept_code'])
    
    # Navigation
    menu = st.radio(
        "Menu",
        ["📊 Dashboard", "📋 Review Suggestions", "🔍 Analytics", "🏆 Recognition"],
        horizontal=True
    )
    
    # ============== DASHBOARD ==============
    if menu == "📊 Dashboard":
        st.subheader("📊 Department Overview")
        
        # KPI Metrics
        col1, col2, col3, col4 = st.columns(4)
        
        with col1:
            st.metric("Total Suggestions", stats['total'])
        
        with col2:
            pending = stats['by_status'].get('pending', 0)
            st.metric("⏳ Pending Review", pending, delta="Needs Action" if pending > 0 else None)
        
        with col3:
            high_priority = stats['by_priority'].get('high', 0)
            st.metric("🔴 High Priority", high_priority, delta="Urgent" if high_priority > 0 else None)
        
        with col4:
            vague = stats.get('needs_clarification', 0)
            st.metric("📝 Needs Clarity", vague)
        
        st.divider()
        
        # Charts
        col1, col2 = st.columns(2)
        
        with col1:
            st.write("### Priority Distribution")
            if stats['by_priority']:
                priority_df = pd.DataFrame(list(stats['by_priority'].items()), columns=['Priority', 'Count'])
                fig = px.pie(priority_df, values='Count', names='Priority', 
                            color='Priority',
                            color_discrete_map={'high': '#EF4444', 'medium': '#F59E0B', 'low': '#10B981'})
                st.plotly_chart(fig, use_container_width=True)
        
        with col2:
            st.write("### Status Overview")
            if stats['by_status']:
                status_df = pd.DataFrame(list(stats['by_status'].items()), columns=['Status', 'Count'])
                fig = px.bar(status_df, x='Status', y='Count', color='Count')
                st.plotly_chart(fig, use_container_width=True)
        
        st.divider()
        
        # High Priority Alerts
        high_priority_sugg = dept_suggestions[dept_suggestions['priority'] == 'high']
        
        if not high_priority_sugg.empty:
            st.write("### 🚨 High Priority Alerts")
            
            for _, sugg in high_priority_sugg.head(3).iterrows():
                st.markdown(f"""
                <div class="priority-high">
                    <strong>🔴 {sugg['suggestion_id']}</strong> | 
                    From: {sugg['employee_name']} | 
                    {sugg['submitted_date'][:10]}<br>
                    <strong>Category:</strong> {sugg['category']} | 
                    <strong>Clarity:</strong> {sugg['clarity_level'].title()}<br>
                    <em>{sugg['description'][:200]}...</em>
                </div>
                """, unsafe_allow_html=True)
        
        # Recognition Opportunities
        recognition_sugg = dept_suggestions[dept_suggestions['is_innovative'] == 1]
        
        if not recognition_sugg.empty:
            st.write("### 🏆 Recognition Opportunities")
            st.info(f"**{len(recognition_sugg)}** suggestions flagged for recognition!")
    
    # ============== REVIEW SUGGESTIONS ==============
    elif menu == "📋 Review Suggestions":
        st.subheader("📋 Review Suggestions")
        
        # Filters
        col1, col2, col3 = st.columns(3)
        
        with col1:
            filter_priority = st.multiselect("Priority", ['high', 'medium', 'low'], default=[])
        with col2:
            filter_status = st.multiselect("Status", ['pending', 'in_review', 'approved'], default=['pending'])
        with col3:
            filter_clarity = st.multiselect("Clarity", ['high', 'medium', 'low'], default=[])
        
        # Apply filters
        filtered = dept_suggestions.copy()
        if filter_priority:
            filtered = filtered[filtered['priority'].isin(filter_priority)]
        if filter_status:
            filtered = filtered[filtered['status'].isin(filter_status)]
        if filter_clarity:
            filtered = filtered[filtered['clarity_level'].isin(filter_clarity)]
        
        st.write(f"**Showing {len(filtered)} suggestions**")
        
        # Display suggestions
        for _, sugg in filtered.iterrows():
            priority_class = f"priority-{sugg['priority']}"
            
            with st.expander(f"{sugg['suggestion_id']} - {sugg['employee_name']} ({sugg['priority'].upper()})"):
                # Suggestion Details
                col1, col2 = st.columns([2, 1])
                
                with col1:
                    st.write("### 📝 Suggestion Details")
                    st.write(f"**From:** {sugg['employee_name']} ({sugg['employee_email']})")
                    st.write(f"**Date:** {sugg['submitted_date'][:10]}")
                    st.write(f"**Status:** {sugg['status'].upper()}")
                    
                    st.write("**Description:**")
                    st.write(sugg['description'])
                
                with col2:
                    st.write("### 🤖 AI Analysis")
                    
                    # Priority
                    priority_colors = {'high': '🔴', 'medium': '🟠', 'low': '🟢'}
                    st.write(f"{priority_colors[sugg['priority']]} **Priority:** {sugg['priority'].upper()}")
                    
                    # Sentiment
                    sentiment_emoji = {'positive': '😊', 'negative': '😟', 'neutral': '😐'}
                    st.write(f"{sentiment_emoji.get(sugg['sentiment'], '😐')} **Sentiment:** {sugg['sentiment'].title()}")
                    
                    # Clarity
                    clarity_emoji = {'high': '✅', 'medium': '⚠️', 'low': '❌'}
                    st.write(f"{clarity_emoji.get(sugg['clarity_level'], '⚠️')} **Clarity:** {sugg['clarity_level'].title()} ({sugg['clarity_score']:.2f})")
                    
                    # Category
                    st.write(f"📂 **Category:** {sugg['category']}")
                    
                    st.divider()
                    
                    # Smart Routing
                    st.write("### 🎯 Smart Routing")
                    confidence_pct = int(sugg['recommendation_confidence'] * 100)
                    st.progress(sugg['recommendation_confidence'])
                    st.write(f"**Recommended:** {config.DEPARTMENTS[sugg['recommended_dept']]['name']}")
                    st.write(f"**Confidence:** {confidence_pct}%")
                    
                    if sugg['secondary_depts']:
                        secondary = sugg['secondary_depts'].split(',')
                        if secondary and secondary[0]:
                            st.write(f"**Also relevant:** {', '.join([config.DEPARTMENTS[d]['name'] for d in secondary if d in config.DEPARTMENTS])}")
                    
                    st.divider()
                    
                    # Recognition
                    st.write("### 🏆 Recognition")
                    st.write(f"**Type:** {sugg['recognition_type'].replace('_', ' ').title()}")
                    st.write(f"**Points:** {sugg['recognition_points']}")
                    
                    if sugg['is_innovative']:
                        st.success("🏆 INNOVATIVE")
                    if sugg['is_high_impact']:
                        st.success("💎 HIGH IMPACT")
                    if sugg['is_quick_win']:
                        st.success("⭐ QUICK WIN")
                
                st.divider()
                
                # Actions
                st.write("### ⚡ Actions")
                
                col1, col2, col3, col4 = st.columns(4)
                
                with col1:
                    if st.button("✅ Approve", key=f"approve_{sugg['suggestion_id']}"):
                        st.session_state.db.update_suggestion(sugg['suggestion_id'], {'status': 'approved'})
                        st.success("Approved!")
                        st.rerun()
                
                with col2:
                    if st.button("🔄 Forward", key=f"forward_{sugg['suggestion_id']}"):
                        st.session_state[f"show_forward_{sugg['suggestion_id']}"] = True
                
                with col3:
                    if sugg['is_vague'] or sugg['clarity_score'] < 0.4:
                        if st.button("📝 Request Clarity", key=f"clarity_{sugg['suggestion_id']}"):
                            st.session_state[f"show_clarity_{sugg['suggestion_id']}"] = True
                
                with col4:
                    if st.button("❌ Reject", key=f"reject_{sugg['suggestion_id']}"):
                        st.session_state.db.update_suggestion(sugg['suggestion_id'], {'status': 'rejected'})
                        st.warning("Rejected")
                        st.rerun()
                
                # Forward dialog
                if st.session_state.get(f"show_forward_{sugg['suggestion_id']}", False):
                    st.write("---")
                    st.write("**Forward to Department:**")
                    
                    target_dept = st.selectbox(
                        "Select Department",
                        options=list(config.DEPARTMENTS.keys()),
                        format_func=lambda x: config.DEPARTMENTS[x]['name'],
                        key=f"target_dept_{sugg['suggestion_id']}"
                    )
                    
                    notes = st.text_area("Notes (optional)", key=f"notes_{sugg['suggestion_id']}")
                    
                    col_a, col_b = st.columns(2)
                    with col_a:
                        if st.button("Send", key=f"send_forward_{sugg['suggestion_id']}"):
                            st.session_state.db.forward_suggestion(
                                sugg['suggestion_id'],
                                hod['dept_code'],
                                target_dept,
                                hod['hod_name'],
                                notes
                            )
                            st.success(f"Forwarded to {config.DEPARTMENTS[target_dept]['name']}!")
                            st.rerun()
                    with col_b:
                        if st.button("Cancel", key=f"cancel_forward_{sugg['suggestion_id']}"):
                            st.session_state[f"show_forward_{sugg['suggestion_id']}"] = False
                            st.rerun()
                
                # Clarity dialog
                if st.session_state.get(f"show_clarity_{sugg['suggestion_id']}", False):
                    st.write("---")
                    st.write("**Request Clarification:**")
                    
                    # Show auto-generated message
                    auto_msg = config.EMAIL_TEMPLATES['clarification_needed'].format(
                        employee_name=sugg['employee_name'],
                        suggestion_id=sugg['suggestion_id'],
                        hod_name=hod['hod_name'],
                        department=hod['dept_name']
                    )
                    
                    custom_msg = st.text_area(
                        "Message to Employee",
                        value=auto_msg,
                        height=200,
                        key=f"clarity_msg_{sugg['suggestion_id']}"
                    )
                    
                    col_a, col_b = st.columns(2)
                    with col_a:
                        if st.button("📧 Send Request", key=f"send_clarity_{sugg['suggestion_id']}"):
                            st.session_state.db.send_clarification_request(
                                sugg['suggestion_id'],
                                hod['hod_name'],
                                custom_msg
                            )
                            st.session_state.db.log_email(
                                sugg['employee_email'],
                                hod['email'],
                                f"Clarification Needed - {sugg['suggestion_id']}",
                                custom_msg
                            )
                            st.success("✅ Clarification request sent!")
                            st.rerun()
                    with col_b:
                        if st.button("Cancel", key=f"cancel_clarity_{sugg['suggestion_id']}"):
                            st.session_state[f"show_clarity_{sugg['suggestion_id']}"] = False
                            st.rerun()
    
    # ============== ANALYTICS ==============
    elif menu == "🔍 Analytics":
        st.subheader("🔍 Analytics & Insights")
        
        # Trend over time
        if not dept_suggestions.empty:
            dept_suggestions['date'] = pd.to_datetime(dept_suggestions['submitted_date']).dt.date
            daily_count = dept_suggestions.groupby('date').size().reset_index(name='count')
            
            fig = px.line(daily_count, x='date', y='count', title='Suggestions Over Time')
            st.plotly_chart(fig, use_container_width=True)
            
            # Category breakdown
            category_count = dept_suggestions['category'].value_counts()
            fig2 = px.bar(x=category_count.index, y=category_count.values, 
                         title='Suggestions by Category',
                         labels={'x': 'Category', 'y': 'Count'})
            st.plotly_chart(fig2, use_container_width=True)
    
    # ============== RECOGNITION ==============
    elif menu == "🏆 Recognition":
        st.subheader("🏆 Recognition & Rewards")
        
        leaderboard = st.session_state.db.get_leaderboard()
        
        if not leaderboard.empty:
            # Department-specific contributors
            dept_leaders = leaderboard[leaderboard['department'] == hod['dept_code']]
            
            if not dept_leaders.empty:
                st.write(f"### 🌟 Top Contributors - {hod['dept_name']}")
                
                for idx, (_, leader) in enumerate(dept_leaders.head(5).iterrows(), 1):
                    col1, col2, col3, col4 = st.columns([1, 3, 2, 2])
                    
                    with col1:
                        medal = ['🥇', '🥈', '🥉', '🏅', '🏅'][idx-1]
                        st.markdown(f"<h1 style='text-align: center'>{medal}</h1>", unsafe_allow_html=True)
                    
                    with col2:
                        st.write(f"**{leader['employee_name']}**")
                        st.write(f"{leader['department']}")
                    
                    with col3:
                        st.metric("Suggestions", int(leader['total_suggestions']))
                    
                    with col4:
                        st.metric("Points", int(leader['total_points']))

