"""
Demo Database Handler - FIXED VERSION
"""

import sqlite3
import json
from datetime import datetime
import pandas as pd

class DemoDatabase:
    def __init__(self, db_path="demo_suggestions.db"):
        self.db_path = db_path
        self.conn = sqlite3.connect(db_path, check_same_thread=False)
        self.create_tables()
        
    def create_tables(self):
        """Create all necessary tables"""
        cursor = self.conn.cursor()
        
        # Suggestions table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS suggestions (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                suggestion_id TEXT UNIQUE,
                employee_id TEXT,
                employee_name TEXT,
                employee_email TEXT,
                department TEXT,
                description TEXT,
                submitted_date TEXT,
                
                -- AI Analysis
                category TEXT,
                priority TEXT,
                priority_score REAL,
                sentiment TEXT,
                sentiment_score REAL,
                clarity_score REAL,
                clarity_level TEXT,
                is_vague INTEGER DEFAULT 0,
                
                -- Smart Routing
                recommended_dept TEXT,
                recommendation_confidence REAL,
                secondary_depts TEXT,
                
                -- Recognition
                recognition_type TEXT,
                recognition_points INTEGER DEFAULT 0,
                is_innovative INTEGER DEFAULT 0,
                is_high_impact INTEGER DEFAULT 0,
                is_quick_win INTEGER DEFAULT 0,
                
                -- Status & Assignment
                status TEXT DEFAULT 'pending',
                assigned_to_dept TEXT,
                assigned_to_hod TEXT,
                current_owner TEXT,
                
                -- Actions
                needs_clarification INTEGER DEFAULT 0,
                clarification_sent INTEGER DEFAULT 0,
                employee_response TEXT,
                hod_comments TEXT,
                
                -- Tracking
                forwarded_to TEXT,
                forwarded_count INTEGER DEFAULT 0,
                viewed_by TEXT,
                action_taken TEXT,
                
                -- Full AI JSON
                ai_analysis_json TEXT,
                
                created_at TEXT,
                updated_at TEXT
            )
        ''')
        
        # Activity log
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS activity_log (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                suggestion_id TEXT,
                action_type TEXT,
                action_by TEXT,
                action_details TEXT,
                timestamp TEXT
            )
        ''')
        
        # Email log (mock)
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS email_log (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                to_email TEXT,
                from_email TEXT,
                subject TEXT,
                body TEXT,
                sent_at TEXT
            )
        ''')
        
        # Recognition leaderboard
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS leaderboard (
                employee_id TEXT PRIMARY KEY,
                employee_name TEXT,
                department TEXT,
                total_suggestions INTEGER DEFAULT 0,
                total_points INTEGER DEFAULT 0,
                gold_badges INTEGER DEFAULT 0,
                silver_badges INTEGER DEFAULT 0,
                bronze_badges INTEGER DEFAULT 0,
                innovative_count INTEGER DEFAULT 0,
                high_impact_count INTEGER DEFAULT 0,
                quick_win_count INTEGER DEFAULT 0,
                last_updated TEXT
            )
        ''')
        
        self.conn.commit()
    
    def insert_suggestion(self, suggestion_data):
        """Insert new suggestion"""
        cursor = self.conn.cursor()
        
        now = datetime.now().isoformat()
        suggestion_data['created_at'] = now
        suggestion_data['updated_at'] = now
        
        # Convert ai_analysis to JSON if dict
        if 'ai_analysis_json' in suggestion_data and isinstance(suggestion_data['ai_analysis_json'], dict):
            suggestion_data['ai_analysis_json'] = json.dumps(suggestion_data['ai_analysis_json'])
        
        columns = ', '.join(suggestion_data.keys())
        placeholders = ', '.join(['?' for _ in suggestion_data])
        values = tuple(suggestion_data.values())
        
        query = f"INSERT INTO suggestions ({columns}) VALUES ({placeholders})"
        
        try:
            cursor.execute(query, values)
            self.conn.commit()
            
            # Update leaderboard
            self.update_leaderboard(
                suggestion_data.get('employee_id'),
                suggestion_data.get('employee_name'),
                suggestion_data.get('department'),
                suggestion_data.get('recognition_points', 0),
                suggestion_data.get('recognition_type')
            )
            
            return cursor.lastrowid
        except sqlite3.IntegrityError:
            return None
    
    def get_suggestions_by_dept(self, department, status=None):
        """Get suggestions for a specific department"""
        query = """
            SELECT * FROM suggestions 
            WHERE assigned_to_dept = ? OR recommended_dept = ?
        """
        params = [department, department]
        
        if status:
            query += " AND status = ?"
            params.append(status)
        
        query += " ORDER BY priority_score DESC, submitted_date DESC"
        
        df = pd.read_sql_query(query, self.conn, params=params)
        return df
    
    def get_suggestion_by_id(self, suggestion_id):
        """Get single suggestion"""
        query = "SELECT * FROM suggestions WHERE suggestion_id = ?"
        df = pd.read_sql_query(query, self.conn, params=(suggestion_id,))
        return df.iloc[0] if not df.empty else None
    
    def update_suggestion(self, suggestion_id, update_data):
        """Update suggestion"""
        cursor = self.conn.cursor()
        
        update_data['updated_at'] = datetime.now().isoformat()
        
        set_clause = ', '.join([f"{key} = ?" for key in update_data.keys()])
        values = tuple(update_data.values()) + (suggestion_id,)
        
        query = f"UPDATE suggestions SET {set_clause} WHERE suggestion_id = ?"
        cursor.execute(query, values)
        self.conn.commit()
    
    def forward_suggestion(self, suggestion_id, from_dept, to_dept, hod_name, notes=""):
        """Forward suggestion to another department"""
        # Get current forward count
        cursor = self.conn.cursor()
        cursor.execute("SELECT forwarded_count FROM suggestions WHERE suggestion_id = ?", (suggestion_id,))
        result = cursor.fetchone()
        current_count = result[0] if result else 0
        
        # Update suggestion
        self.update_suggestion(suggestion_id, {
            'forwarded_to': to_dept,
            'forwarded_count': current_count + 1,
            'assigned_to_dept': to_dept,
            'status': 'forwarded'
        })
        
        # Log activity
        self.log_activity(
            suggestion_id,
            'forwarded',
            hod_name,
            f"Forwarded from {from_dept} to {to_dept}. Notes: {notes}"
        )
    
    def send_clarification_request(self, suggestion_id, hod_name, message):
        """Mark suggestion as needing clarification"""
        self.update_suggestion(suggestion_id, {
            'needs_clarification': 1,
            'clarification_sent': 1,
            'status': 'needs_clarification',
            'hod_comments': message
        })
        
        self.log_activity(
            suggestion_id,
            'clarification_requested',
            hod_name,
            "Requested more details from employee"
        )
    
    def log_activity(self, suggestion_id, action_type, action_by, details):
        """Log an activity"""
        cursor = self.conn.cursor()
        cursor.execute('''
            INSERT INTO activity_log (suggestion_id, action_type, action_by, action_details, timestamp)
            VALUES (?, ?, ?, ?, ?)
        ''', (suggestion_id, action_type, action_by, details, datetime.now().isoformat()))
        self.conn.commit()
    
    def log_email(self, to_email, from_email, subject, body):
        """Log mock email"""
        cursor = self.conn.cursor()
        cursor.execute('''
            INSERT INTO email_log (to_email, from_email, subject, body, sent_at)
            VALUES (?, ?, ?, ?, ?)
        ''', (to_email, from_email, subject, body, datetime.now().isoformat()))
        self.conn.commit()
    
    def update_leaderboard(self, employee_id, employee_name, department, points, recognition_type):
        """Update employee leaderboard - FIXED VERSION"""
        cursor = self.conn.cursor()
        
        # Check if exists
        cursor.execute("SELECT * FROM leaderboard WHERE employee_id = ?", (employee_id,))
        existing = cursor.fetchone()
        
        now = datetime.now().isoformat()
        
        if existing:
            # Existing record - increment values
            cursor.execute("""
                UPDATE leaderboard 
                SET total_suggestions = total_suggestions + 1,
                    total_points = total_points + ?,
                    last_updated = ?
                WHERE employee_id = ?
            """, (points, now, employee_id))
            
            # Update badge counts based on recognition type
            if recognition_type == 'innovative':
                cursor.execute("""
                    UPDATE leaderboard 
                    SET innovative_count = innovative_count + 1,
                        gold_badges = gold_badges + 1
                    WHERE employee_id = ?
                """, (employee_id,))
            elif recognition_type == 'high_impact':
                cursor.execute("""
                    UPDATE leaderboard 
                    SET high_impact_count = high_impact_count + 1,
                        silver_badges = silver_badges + 1
                    WHERE employee_id = ?
                """, (employee_id,))
            elif recognition_type == 'quick_win':
                cursor.execute("""
                    UPDATE leaderboard 
                    SET quick_win_count = quick_win_count + 1,
                        bronze_badges = bronze_badges + 1
                    WHERE employee_id = ?
                """, (employee_id,))
        else:
            # New record
            cursor.execute('''
                INSERT INTO leaderboard 
                (employee_id, employee_name, department, total_suggestions, total_points, last_updated)
                VALUES (?, ?, ?, 1, ?, ?)
            ''', (employee_id, employee_name, department, points, now))
        
        self.conn.commit()
    
    def get_leaderboard(self, limit=10):
        """Get top contributors"""
        query = """
            SELECT * FROM leaderboard 
            ORDER BY total_points DESC, total_suggestions DESC 
            LIMIT ?
        """
        df = pd.read_sql_query(query, self.conn, params=(limit,))
        return df
    
    def get_statistics(self, department=None):
        """Get dashboard statistics"""
        stats = {}
        
        base_query = "SELECT COUNT(*) as count FROM suggestions"
        where_clause = f" WHERE assigned_to_dept = '{department}'" if department else ""
        
        stats['total'] = pd.read_sql_query(base_query + where_clause, self.conn).iloc[0]['count']
        
        # By status
        status_query = f"SELECT status, COUNT(*) as count FROM suggestions {where_clause}"
        if not where_clause:
            status_query += " WHERE 1=1"
        status_query += " GROUP BY status"
        
        try:
            status_df = pd.read_sql_query(status_query, self.conn)
            stats['by_status'] = status_df.set_index('status')['count'].to_dict() if not status_df.empty else {}
        except:
            stats['by_status'] = {}
        
        # By priority
        priority_query = f"SELECT priority, COUNT(*) as count FROM suggestions {where_clause}"
        if not where_clause:
            priority_query += " WHERE 1=1"
        priority_query += " GROUP BY priority"
        
        try:
            priority_df = pd.read_sql_query(priority_query, self.conn)
            stats['by_priority'] = priority_df.set_index('priority')['count'].to_dict() if not priority_df.empty else {}
        except:
            stats['by_priority'] = {}
        
        # Needs clarification
        clarification_query = f"SELECT COUNT(*) as count FROM suggestions {where_clause}"
        if where_clause:
            clarification_query += " AND needs_clarification = 1"
        else:
            clarification_query += " WHERE needs_clarification = 1"
        
        stats['needs_clarification'] = pd.read_sql_query(clarification_query, self.conn).iloc[0]['count']
        
        # Recognition
        innovative_query = f"SELECT COUNT(*) as count FROM suggestions {where_clause}"
        if where_clause:
            innovative_query += " AND is_innovative = 1"
        else:
            innovative_query += " WHERE is_innovative = 1"
        
        stats['innovative'] = pd.read_sql_query(innovative_query, self.conn).iloc[0]['count']
        
        high_impact_query = f"SELECT COUNT(*) as count FROM suggestions {where_clause}"
        if where_clause:
            high_impact_query += " AND is_high_impact = 1"
        else:
            high_impact_query += " WHERE is_high_impact = 1"
        
        stats['high_impact'] = pd.read_sql_query(high_impact_query, self.conn).iloc[0]['count']
        
        return stats
    
    def get_activity_log(self, suggestion_id):
        """Get activity history for a suggestion"""
        query = "SELECT * FROM activity_log WHERE suggestion_id = ? ORDER BY timestamp DESC"
        df = pd.read_sql_query(query, self.conn, params=(suggestion_id,))
        return df
    
    def close(self):
        self.conn.close()

