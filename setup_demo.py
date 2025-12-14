"""
Setup Demo Database
Initializes database and pre-populates with sample data
"""

from database_demo import DemoDatabase
from ai_engine_demo import ProductionAI  # ← FIXED: Changed from DemoAI to ProductionAI
import config_demo as config

def setup_demo():
    """Initialize demo database with sample data"""
    print("🚀 Setting up demo database...")
    
    # Initialize
    db = DemoDatabase(config.DATABASE_PATH)
    ai = ProductionAI()  # ← FIXED: Changed from DemoAI() to ProductionAI()
    
    # Get sample suggestions with AI analysis
    print("🤖 Generating sample suggestions with AI analysis...")
    from demo_data import get_sample_data_with_ai_analysis
    sample_suggestions = get_sample_data_with_ai_analysis(ai)
    
    # Insert into database
    print(f"📥 Inserting {len(sample_suggestions)} sample suggestions...")
    for suggestion in sample_suggestions:
        result = db.insert_suggestion(suggestion)
        if result:
            print(f"  ✅ {suggestion['suggestion_id']}")
        else:
            print(f"  ⚠️  {suggestion['suggestion_id']} already exists")
    
    # Display statistics
    print("\n📊 Database Statistics:")
    stats = db.get_statistics()
    print(f"  Total Suggestions: {stats['total']}")
    print(f"  By Priority: {stats['by_priority']}")
    print(f"  By Status: {stats['by_status']}")
    print(f"  Needs Clarification: {stats.get('needs_clarification', 0)}")
    
    print("\n✅ Demo database setup complete!")
    print(f"📁 Database location: {config.DATABASE_PATH}")
    
    db.close()

if __name__ == "__main__":
    setup_demo()
