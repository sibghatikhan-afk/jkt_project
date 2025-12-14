"""
Demo Configuration
Professional theme for VP HR presentation
"""

# Application Settings
APP_NAME = "AI-Powered Suggestion System"
COMPANY_NAME = "Your Organization"

# Theme Colors (Professional Blue)
PRIMARY_COLOR = "#1E3A8A"      # Dark Blue
SECONDARY_COLOR = "#3B82F6"    # Medium Blue
SUCCESS_COLOR = "#10B981"      # Green
WARNING_COLOR = "#F59E0B"      # Orange
DANGER_COLOR = "#EF4444"       # Red
INFO_COLOR = "#06B6D4"         # Cyan

# Departments Configuration
DEPARTMENTS = {
    "HR": {
        "name": "Human Resources",
        "email": "hr.head@company.com",
        "hod_name": "Sarah Johnson"
    },
    "PRODUCTION": {
        "name": "Production",
        "email": "production.head@company.com",
        "hod_name": "Mike Chen"
    },
    "MAINTENANCE": {
        "name": "Maintenance",
        "email": "maintenance.head@company.com",
        "hod_name": "David Wilson"
    },
    "QUALITY": {
        "name": "Quality Assurance",
        "email": "quality.head@company.com",
        "hod_name": "Lisa Brown"
    },
    "SAFETY": {
        "name": "Safety & Compliance",
        "email": "safety.head@company.com",
        "hod_name": "Robert Taylor"
    }
}

# Sample Employees
EMPLOYEES = [
    {"id": "EMP001", "name": "John Smith", "dept": "PRODUCTION", "email": "john.smith@company.com"},
    {"id": "EMP002", "name": "Emma Davis", "dept": "QUALITY", "email": "emma.davis@company.com"},
    {"id": "EMP003", "name": "Alex Kumar", "dept": "MAINTENANCE", "email": "alex.kumar@company.com"},
    {"id": "EMP004", "name": "Maria Garcia", "dept": "HR", "email": "maria.garcia@company.com"},
    {"id": "EMP005", "name": "James Lee", "dept": "SAFETY", "email": "james.lee@company.com"},
]

# AI Thresholds
VAGUENESS_THRESHOLD = 0.4  # Below this = needs clarification
CLARITY_THRESHOLDS = {
    'high': 0.7,    # Clear and actionable
    'medium': 0.4,  # Acceptable
    'low': 0.0      # Needs clarification
}

PRIORITY_THRESHOLDS = {
    'high': 0.7,
    'medium': 0.4,
    'low': 0.0
}

# Recognition Scoring
RECOGNITION_CRITERIA = {
    'innovative': {
        'threshold': 0.75,
        'points': 100,
        'badge': '🏆'
    },
    'high_impact': {
        'threshold': 0.7,
        'points': 85,
        'badge': '💎'
    },
    'quick_win': {
        'threshold': 0.65,
        'points': 70,
        'badge': '⭐'
    },
    'good': {
        'threshold': 0.5,
        'points': 50,
        'badge': '👍'
    }
}

# Email Templates
EMAIL_TEMPLATES = {
    'clarification_needed': """
Dear {employee_name},

Thank you for submitting suggestion #{suggestion_id}.

To help us better evaluate and implement your idea, we need some additional details:

• Could you provide more specific information about the location/process involved?
• What is the current problem or challenge in detail?
• What is your proposed solution?
• What benefits do you expect from this change?

Please reply with these details so we can proceed with your valuable suggestion.

Best regards,
{hod_name}
{department} Department
""",
    
    'accepted': """
Dear {employee_name},

Great news! Your suggestion #{suggestion_id} has been accepted for implementation.

Suggestion: {description}
Status: Approved
Next Steps: {next_steps}

We appreciate your contribution to improving our organization!

Best regards,
{hod_name}
{department} Department
""",
    
    'forwarded': """
Dear {employee_name},

Your suggestion #{suggestion_id} has been forwarded to {forwarded_to} department for review.

They are better positioned to evaluate and implement this improvement.

Best regards,
{hod_name}
{department} Department
"""
}

# Auto-reply suggestions for vague inputs
AUTO_REPLY_SUGGESTIONS = [
    "Could you provide more specific details about the location or process?",
    "What is the current problem you're trying to solve?",
    "What is your proposed solution?",
    "What benefits do you expect from this change?",
    "Are there any resources or budget requirements?",
]

# Database
DATABASE_PATH = "demo_suggestions.db"

# Session timeout (for demo purposes)
SESSION_TIMEOUT = 3600  # 1 hour
