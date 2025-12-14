"""
Sample Data for Demo
Pre-populated suggestions for impressive presentation
"""

from datetime import datetime, timedelta
import random

# Sample suggestions with varied types
SAMPLE_SUGGESTIONS = [
    {
        "employee_id": "EMP001",
        "employee_name": "John Smith",
        "department": "PRODUCTION",
        "description": "Install additional safety guards on press machine #3 to prevent operator injuries. Current guards are insufficient and pose serious risk.",
        "days_ago": 5,
        "status": "pending"
    },
    {
        "employee_id": "EMP002",
        "employee_name": "Emma Davis",
        "department": "QUALITY",
        "description": "Implement automated quality inspection using cameras to reduce defects. This could save 20% inspection time and improve accuracy.",
        "days_ago": 3,
        "status": "pending"
    },
    {
        "employee_id": "EMP003",
        "employee_name": "Alex Kumar",
        "department": "MAINTENANCE",
        "description": "something about machines",
        "days_ago": 2,
        "status": "pending"
    },
    {
        "employee_id": "EMP004",
        "employee_name": "Maria Garcia",
        "department": "HR",
        "description": "Create monthly team building activities to improve employee morale and collaboration. Suggested activities include workshops, outdoor events, and skill-sharing sessions.",
        "days_ago": 1,
        "status": "pending"
    },
    {
        "employee_id": "EMP005",
        "employee_name": "James Lee",
        "department": "SAFETY",
        "description": "Update fire evacuation procedures and conduct quarterly drills. Current procedures are outdated and need revision per new safety standards.",
        "days_ago": 4,
        "status": "pending"
    },
    {
        "employee_id": "EMP001",
        "employee_name": "John Smith",
        "department": "PRODUCTION",
        "description": "Introduce lean manufacturing principles to reduce waste in production line A. This can eliminate 15% material waste and improve efficiency by 10%.",
        "days_ago": 7,
        "status": "in_review"
    },
    {
        "employee_id": "EMP002",
        "employee_name": "Emma Davis",
        "department": "QUALITY",
        "description": "Develop a digital checklist mobile app for quality inspectors to use on the floor, replacing paper forms and improving data accuracy.",
        "days_ago": 10,
        "status": "in_review"
    },
    {
        "employee_id": "EMP003",
        "employee_name": "Alex Kumar",
        "department": "MAINTENANCE",
        "description": "Set up predictive maintenance system using IoT sensors on critical equipment to prevent breakdowns before they occur. Expected 30% reduction in downtime.",
        "days_ago": 12,
        "status": "approved"
    },
    {
        "employee_id": "EMP004",
        "employee_name": "Maria Garcia",
        "department": "HR",
        "description": "Implement flexible work hours policy to improve work-life balance. Employee survey shows 80% interest in flexible scheduling.",
        "days_ago": 15,
        "status": "approved"
    },
    {
        "employee_id": "EMP005",
        "employee_name": "James Lee",
        "department": "SAFETY",
        "description": "Install emergency stop buttons at 5 additional locations in the factory floor for better emergency response coverage.",
        "days_ago": 8,
        "status": "implemented"
    },
    {
        "employee_id": "EMP001",
        "employee_name": "John Smith",
        "department": "PRODUCTION",
        "description": "Replace old conveyor belt in section B with faster model to increase throughput by 25%. Current belt frequently jams causing delays.",
        "days_ago": 6,
        "status": "pending"
    },
    {
        "employee_id": "EMP002",
        "employee_name": "Emma Davis",
        "department": "QUALITY",
        "description": "need improvement",
        "days_ago": 1,
        "status": "pending"
    },
]

def generate_suggestion_id():
    """Generate unique suggestion ID"""
    timestamp = datetime.now().strftime("%Y%m%d%H%M%S")
    random_suffix = random.randint(100, 999)
    return f"SUG{timestamp}{random_suffix}"

def get_sample_data_with_ai_analysis(ai_engine):
    """
    Generate sample suggestions with AI analysis
    Returns list of fully analyzed suggestions ready for database
    """
    suggestions = []
    
    for sample in SAMPLE_SUGGESTIONS:
        # Generate suggestion ID
        suggestion_id = generate_suggestion_id()
        
        # Calculate submission date
        submitted_date = (datetime.now() - timedelta(days=sample['days_ago'])).isoformat()
        
        # Get employee details
        employee = next((e for e in [
            {"id": "EMP001", "name": "John Smith", "dept": "PRODUCTION", "email": "john.smith@company.com"},
            {"id": "EMP002", "name": "Emma Davis", "dept": "QUALITY", "email": "emma.davis@company.com"},
            {"id": "EMP003", "name": "Alex Kumar", "dept": "MAINTENANCE", "email": "alex.kumar@company.com"},
            {"id": "EMP004", "name": "Maria Garcia", "dept": "HR", "email": "maria.garcia@company.com"},
            {"id": "EMP005", "name": "James Lee", "dept": "SAFETY", "email": "james.lee@company.com"},
        ] if e['id'] == sample['employee_id']), None)
        
        # Run AI analysis
        analysis = ai_engine.analyze_suggestion(
            sample['description'],
            sample['department'],
            sample['employee_name']
        )
        
        # Build complete suggestion record
        suggestion_data = {
            'suggestion_id': suggestion_id,
            'employee_id': sample['employee_id'],
            'employee_name': sample['employee_name'],
            'employee_email': employee['email'],
            'department': sample['department'],
            'description': sample['description'],
            'submitted_date': submitted_date,
            
            # AI Analysis
            'category': analysis['category'],
            'priority': analysis['priority'],
            'priority_score': analysis['priority_score'],
            'sentiment': analysis['sentiment'],
            'sentiment_score': analysis['sentiment_score'],
            'clarity_score': analysis['clarity_score'],
            'clarity_level': analysis['clarity_level'],
            'is_vague': analysis['is_vague'],
            
            # Smart Routing
            'recommended_dept': analysis['recommended_dept'],
            'recommendation_confidence': analysis['recommendation_confidence'],
            'secondary_depts': ','.join(analysis['secondary_depts']),
            
            # Recognition
            'recognition_type': analysis['recognition_type'],
            'recognition_points': analysis['recognition_points'],
            'is_innovative': analysis.get('is_innovative', 0),
            'is_high_impact': analysis.get('is_high_impact', 0),
            'is_quick_win': analysis.get('is_quick_win', 0),
            
            # Status & Assignment
            'status': sample['status'],
            'assigned_to_dept': analysis['recommended_dept'],
            'assigned_to_hod': None,  # Will be set when HOD reviews
            'current_owner': analysis['recommended_dept'],
            
            # Actions
            'needs_clarification': analysis['is_vague'],
            'clarification_sent': 0,
            
            # Full AI JSON
            'ai_analysis_json': analysis
        }
        
        suggestions.append(suggestion_data)
    
    return suggestions

