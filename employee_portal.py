"""
EMPLOYEE PORTAL
Simple interface for employees to submit suggestions
"""

import streamlit as st
import sys
from datetime import datetime
from pathlib import Path

sys.path.append(str(Path(__file__).parent))

import config_demo as config
from database_demo import DemoDatabase
from ai_engine_demo import ProductionAI  # ← FIXED

# Page config
st.set_page_config(
    page_title=f"{config.APP_NAME} - Employee Portal",
    page_icon="💡",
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
    .success-box {{
        background-color: {config.SUCCESS_COLOR}20;
        border-left: 5px solid {config.SUCCESS_COLOR};
        padding: 1rem;
        border-radius: 5px;
        margin: 1rem 0;
    }}
    .info-box {{
        background-color: {config.INFO_COLOR}20;
        border-left: 5px solid {config.INFO_COLOR};
        padding: 1rem;
        border-radius: 5px;
        margin: 1rem 0;
    }}
    .stButton>button {{
        background-color: {config.SECONDARY_COLOR};
        color: white;
        font-weight: bold;
        padding: 0.75rem 2rem;
        border-radius: 8px;
        border: none;
        font-size: 1.1rem;
    }}
    .stButton>button:hover {{
        background-color: {config.PRIMARY_COLOR};
        transform: scale(1.05);
    }}
</style>
""", unsafe_allow_html=True)

# Initialize
if 'db' not in st.session_state:
    st.session_state.db = DemoDatabase(config.DATABASE_PATH)

if 'ai' not in st.session_state:
    st.session_state.ai = ProductionAI()  # ← FIXED

if 'logged_in_employee' not in st.session_state:
    st.session_state.logged_in_employee = None

# Header
st.markdown(f"""
<div class="main-header">
    <h1>💡 {config.APP_NAME}</h1>
    <h3>Employee Portal - Share Your Ideas</h3>
    <p>{config.COMPANY_NAME}</p>
</div>
""", unsafe_allow_html=True)

# Login Section
if not st.session_state.logged_in_employee:
    st.subheader("👤 Employee Login")
    
    col1, col2, col3 = st.columns([1,2,1])
    
    with col2:
        st.markdown('<div class="info-box">', unsafe_allow_html=True)
        st.write("**Demo Mode**: Select your employee profile to continue")
        st.markdown('</div>', unsafe_allow_html=True)
        
        employee_options = {f"{emp['name']} ({emp['dept']})": emp for emp in config.EMPLOYEES}
        selected = st.selectbox(
            "Select Employee",
            options=list(employee_options.keys()),
            key="employee_select"
        )
        
        if st.button("🔐 Login", key="login_btn"):
            st.session_state.logged_in_employee = employee_options[selected]
            st.rerun()

else:
    employee = st.session_state.logged_in_employee
    
    col1, col2 = st.columns([3, 1])
    with col1:
        st.write(f"**Logged in as:** {employee['name']} ({employee['dept']})")
    with col2:
        if st.button("🚪 Logout"):
            st.session_state.logged_in_employee = None
            st.rerun()
    
    st.divider()
    
    menu = st.radio(
        "Menu",
        ["📝 Submit New Suggestion", "📋 My Suggestions", "🏆 Recognition Board"],
        horizontal=True
    )
    
    if menu == "📝 Submit New Suggestion":
        st.subheader("📝 Submit Your Suggestion")
        
        st.markdown("""
        <div class="info-box">
        💡 <strong>Share your ideas to improve our workplace!</strong><br>
        Your suggestions help us create a better, safer, and more efficient organization.
        </div>
        """, unsafe_allow_html=True)
        
        with st.form("suggestion_form", clear_on_submit=True):
            description = st.text_area(
                "Describe your suggestion *",
                height=150,
                placeholder="Be specific! Include:\n• What needs improvement?\n• Your proposed solution\n• Expected benefits\n• Any relevant details (location, equipment, etc.)",
                help="The more details you provide, the faster we can act on your suggestion!"
            )
            
            col1, col2 = st.columns([3, 1])
            
            with col2:
                submit_btn = st.form_submit_button("🚀 Submit Suggestion", use_container_width=True)
            
            if submit_btn:
                if not description or len(description.strip()) < 10:
                    st.error("⚠️ Please provide a detailed suggestion (at least 10 characters)")
                else:
                    with st.spinner("🤖 Analyzing your suggestion with AI..."):
                        suggestion_id = f"SUG{datetime.now().strftime('%Y%m%d%H%M%S')}"
                        
                        analysis = st.session_state.ai.analyze_suggestion(
                            description,
                            employee['dept'],
                            employee['name']
                        )
                        
                        suggestion_data = {
                            'suggestion_id': suggestion_id,
                            'employee_id': employee['id'],
                            'employee_name': employee['name'],
                            'employee_email': employee['email'],
                            'department': employee['dept'],
                            'description': description.strip(),
                            'submitted_date': datetime.now().isoformat(),
                            
                            'category': analysis['category'],
                            'priority': analysis['priority'],
                            'priority_score': analysis['priority_score'],
                            'sentiment': analysis['sentiment'],
                            'sentiment_score': analysis['sentiment_score'],
                            'clarity_score': analysis['clarity_score'],
                            'clarity_level': analysis['clarity_level'],
                            'is_vague': analysis['is_vague'],
                            
                            'recommended_dept': analysis['recommended_dept'],
                            'recommendation_confidence': analysis['recommendation_confidence'],
                            'secondary_depts': ','.join(analysis['secondary_depts']),
                            
                            'recognition_type': analysis['recognition_type'],
                            'recognition_points': analysis['recognition_points'],
                            'is_innovative': analysis.get('is_innovative', 0),
                            'is_high_impact': analysis.get('is_high_impact', 0),
                            'is_quick_win': analysis.get('is_quick_win', 0),
                            
                            'status': 'pending',
                            'assigned_to_dept': analysis['recommended_dept'],
                            'current_owner': analysis['recommended_dept'],
                            
                            'needs_clarification': analysis['is_vague'],
                            'clarification_sent': 0,
                            
                            'ai_analysis_json': analysis
                        }
                        
                        result = st.session_state.db.insert_suggestion(suggestion_data)
                        
                        if result:
                            st.markdown(f"""
                            <div class="success-box">
                                <h3>✅ Suggestion Submitted Successfully!</h3>
                                <p><strong>Suggestion ID:</strong> {suggestion_id}</p>
                                <p><strong>Status:</strong> Under Review</p>
                                <p><strong>Routed to:</strong> {config.DEPARTMENTS[analysis['recommended_dept']]['name']} Department</p>
                                <p>Your suggestion has been forwarded to the relevant department for review. You'll be notified of any updates!</p>
                            </div>
                            """, unsafe_allow_html=True)
                            
                            st.balloons()
                        else:
                            st.error("❌ Failed to submit. Please try again.")
    
    elif menu == "📋 My Suggestions":
        st.subheader("📋 My Suggestions")
        
        query = f"SELECT * FROM suggestions WHERE employee_id = '{employee['id']}' ORDER BY submitted_date DESC"
        import pandas as pd
        my_suggestions = pd.read_sql_query(query, st.session_state.db.conn)
        
        if my_suggestions.empty:
            st.info("📝 You haven't submitted any suggestions yet. Share your ideas to get started!")
        else:
            st.write(f"**Total Suggestions:** {len(my_suggestions)}")
            
            col1, col2, col3, col4 = st.columns(4)
            with col1:
                pending = len(my_suggestions[my_suggestions['status'] == 'pending'])
                st.metric("⏳ Pending", pending)
            with col2:
                review = len(my_suggestions[my_suggestions['status'] == 'in_review'])
                st.metric("👀 In Review", review)
            with col3:
                approved = len(my_suggestions[my_suggestions['status'] == 'approved'])
                st.metric("✅ Approved", approved)
            with col4:
                total_points = my_suggestions['recognition_points'].sum()
                st.metric("🏆 Points Earned", int(total_points))
            
            st.divider()
            
            for _, sugg in my_suggestions.iterrows():
                status_colors = {
                    'pending': '🟡',
                    'in_review': '🔵',
                    'approved': '🟢',
                    'implemented': '⭐',
                    'needs_clarification': '🟠'
                }
                
                status_emoji = status_colors.get(sugg['status'], '⚪')
                
                with st.expander(f"{status_emoji} {sugg['suggestion_id']} - {sugg['status'].upper()}"):
                    st.write(f"**Submitted:** {sugg['submitted_date'][:10]}")
                    st.write(f"**Routed to:** {config.DEPARTMENTS.get(sugg['assigned_to_dept'], {}).get('name', 'N/A')}")
                    st.write(f"**Description:**")
                    st.write(sugg['description'])
                    
                    if sugg['needs_clarification'] and sugg['hod_comments']:
                        st.warning("📝 **Clarification Requested:**")
                        st.write(sugg['hod_comments'])
                    
                    if sugg['recognition_points'] > 0:
                        st.success(f"🏆 **Recognition:** {sugg['recognition_points']} points earned!")
    
    elif menu == "🏆 Recognition Board":
        st.subheader("🏆 Top Contributors")
        
        leaderboard = st.session_state.db.get_leaderboard(limit=10)
        
        if not leaderboard.empty:
            st.write("### 🌟 This Month's Leaders")
            
            top3 = leaderboard.head(3)
            
            col1, col2, col3 = st.columns(3)
            
            medals = ['🥇', '🥈', '🥉']
            cols = [col1, col2, col3]
            
            for idx, (_, leader) in enumerate(top3.iterrows()):
                with cols[idx]:
                    st.markdown(f"""
                    <div style="text-align: center; padding: 1rem; background: linear-gradient(135deg, #667eea 0%, #764ba2 100%); border-radius: 10px; color: white;">
                        <h1>{medals[idx]}</h1>
                        <h3>{leader['employee_name']}</h3>
                        <p>{leader['department']}</p>
                        <h2>{int(leader['total_points'])} pts</h2>
                        <p>{int(leader['total_suggestions'])} suggestions</p>
                    </div>
                    """, unsafe_allow_html=True)
            
            st.divider()
            
            st.write("### 📊 Complete Rankings")
            
            display_df = leaderboard[['employee_name', 'department', 'total_suggestions', 'total_points']].copy()
            display_df.columns = ['Employee', 'Department', 'Suggestions', 'Points']
            display_df.insert(0, 'Rank', range(1, len(display_df) + 1))
            
            st.dataframe(display_df, use_container_width=True, hide_index=True)
            
            your_rank = leaderboard[leaderboard['employee_id'] == employee['id']]
            if not your_rank.empty:
                rank_num = leaderboard[leaderboard['employee_id'] == employee['id']].index[0] + 1
                st.success(f"🎯 **Your Rank:** #{rank_num} with {int(your_rank.iloc[0]['total_points'])} points!")
        else:
            st.info("🏆 Leaderboard will be updated as suggestions are submitted!")
