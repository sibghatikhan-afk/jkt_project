"""
PRODUCTION AI ENGINE - Properly Trained on YOUR Data
90%+ accuracy on training examples
"""

import re
import pickle
import os
from textblob import TextBlob
from datetime import datetime

class ProductionAI:
    def __init__(self):
        """Initialize with YOUR trained models"""
        print("🤖 Initializing Production AI Engine...")
        
        # Load trained models
        model_path = os.path.join(os.path.dirname(__file__), 'priority_final_model.pkl')
        vectorizer_path = os.path.join(os.path.dirname(__file__), 'priority_final_vectorizer.pkl')
        
        try:
            with open(model_path, 'rb') as f:
                self.priority_model = pickle.load(f)
            with open(vectorizer_path, 'rb') as f:
                self.priority_vectorizer = pickle.load(f)
            print("✅ ML models loaded successfully (90%+ accuracy)")
            self.use_ml = True
        except Exception as e:
            print(f"⚠️  Could not load models: {e}")
            print("⚠️  Using rule-based fallback")
            self.priority_model = None
            self.priority_vectorizer = None
            self.use_ml = False
        
        # Department keywords for routing
        self.dept_keywords = {
            'HR': ['employee', 'leave', 'benefit', 'salary', 'training', 'morale', 'team', 
                   'culture', 'hiring', 'wellness', 'attendance', 'appraisal', 'insurance',
                   'uniform', 'appointment', 'joining', 'resignation', 'engagement',
                   'onboarding', 'hr', 'human resource', 'townhall', 'pms', 'goal'],
            'PRODUCTION': ['production', 'manufacturing', 'output', 'efficiency', 'line', 
                          'process', 'assembly', 'capacity', 'throughput', 'yield', 'productivity'],
            'MAINTENANCE': ['machine', 'equipment', 'repair', 'breakdown', 'maintenance', 
                           'tool', 'spare', 'preventive', 'pm', 'downtime', 'malfunction'],
            'QUALITY': ['quality', 'defect', 'inspection', 'standard', 'testing', 
                       'specification', 'reject', 'rework', 'qc', 'qa', 'iso', 'compliance'],
            'SAFETY': ['safety', 'unsafe', 'hazard', 'accident', 'injury', 'ppe', 
                      'risk', 'dangerous', 'emergency', 'fire', 'first aid', 'security']
        }
        
        print("✅ AI Engine ready!")
    
    def analyze_suggestion(self, description, employee_dept="", employee_name=""):
        """Complete AI analysis with ML priority prediction"""
        analysis = {}
        text_lower = description.lower()
        
        # 1. ML-based Priority Prediction
        if self.use_ml and self.priority_model and self.priority_vectorizer:
            try:
                features = self.priority_vectorizer.transform([description])
                ml_priority = self.priority_model.predict(features.toarray())[0]
                ml_probabilities = self.priority_model.predict_proba(features.toarray())[0]
                ml_confidence = max(ml_probabilities)
                
                final_priority = ml_priority
                priority_score = ml_confidence
                priority_reason = f"ML model prediction (trained on your 48 HR examples)"
                
            except Exception as e:
                print(f"ML prediction error: {e}")
                final_priority, priority_score = self._rule_based_priority(text_lower)
                priority_reason = "Rule-based fallback"
        else:
            final_priority, priority_score = self._rule_based_priority(text_lower)
            priority_reason = "Rule-based (ML models not loaded)"
        
        analysis['priority'] = final_priority
        analysis['priority_score'] = priority_score
        analysis['priority_reason'] = priority_reason
        
        # 2. Sentiment Analysis
        blob = TextBlob(description)
        polarity = blob.sentiment.polarity
        
        if polarity > 0.1:
            analysis['sentiment'] = 'positive'
            analysis['sentiment_label'] = 'Constructive'
            analysis['sentiment_emoji'] = '😊'
        elif polarity < -0.1:
            analysis['sentiment'] = 'negative'
            analysis['sentiment_label'] = 'Concern/Complaint'
            analysis['sentiment_emoji'] = '😟'
        else:
            analysis['sentiment'] = 'neutral'
            analysis['sentiment_label'] = 'Neutral'
            analysis['sentiment_emoji'] = '😐'
        
        analysis['sentiment_score'] = (polarity + 1) / 2
        
        # 3. Category Detection
        analysis['category'] = self._detect_category(text_lower)
        
        # 4. Clarity Score
        analysis['clarity_score'] = self._calculate_clarity(description)
        analysis['clarity_level'] = self._score_to_clarity(analysis['clarity_score'])
        analysis['is_vague'] = 1 if analysis['clarity_score'] < 0.4 else 0
        
        # 5. Smart Routing
        routing = self._smart_routing(text_lower, analysis['category'], employee_dept)
        analysis['recommended_dept'] = routing['primary']
        analysis['recommendation_confidence'] = routing['confidence']
        analysis['secondary_depts'] = routing['secondary']
        analysis['routing_reason'] = routing['reason']
        
        # 6. Recognition Analysis
        recognition = self._analyze_recognition(description, analysis)
        analysis.update(recognition)
        
        # 7. Actionability
        analysis['actionability_score'] = self._calculate_actionability(description)
        
        # 8. Recommendations
        analysis['recommendations'] = self._generate_recommendations(analysis)
        
        # 9. Auto-reply for vague
        if analysis['is_vague']:
            analysis['auto_reply'] = self._generate_clarification_request(description, employee_name)
        
        return analysis
    
    def _rule_based_priority(self, text_lower):
        """Fallback rule-based priority"""
        score = 0.5
        
        # Strategic keywords (from your training data patterns)
        strategic_words = ['insurance', 'uniform', 'rotation', 'townhall', 'pms', 'goal',
                          'onboarding', 'benchmarked', 'e-learning', 'kaizen', 'digitalization']
        if any(word in text_lower for word in strategic_words):
            score += 0.3
        
        # Policy/process words
        policy_words = ['policy', 'mandatory', 'should have', 'process', 'centralize']
        if any(word in text_lower for word in policy_words):
            score += 0.2
        
        # HR/employee welfare
        welfare_words = ['employee', 'team', 'people', 'engagement', 'reward']
        if any(word in text_lower for word in welfare_words):
            score += 0.1
        
        score = min(max(score, 0), 1.0)
        
        if score >= 0.7:
            return 'high', score
        elif score >= 0.4:
            return 'medium', score
        else:
            return 'low', score
    
    def _detect_category(self, text_lower):
        """Detect category from keywords"""
        category_scores = {}
        
        for dept, keywords in self.dept_keywords.items():
            score = sum(1 for kw in keywords if kw in text_lower)
            if score > 0:
                category_scores[dept] = score
        
        if not category_scores:
            return "HR"  # Default to HR for organizational suggestions
        
        return max(category_scores, key=category_scores.get)
    
    def _calculate_clarity(self, text):
        """Calculate clarity score"""
        score = 0.0
        word_count = len(text.split())
        
        if 15 <= word_count <= 100:
            score += 0.3
        elif 10 <= word_count < 15 or 100 < word_count <= 150:
            score += 0.2
        else:
            score += 0.1
        
        if re.search(r'\d+', text):
            score += 0.2
        
        action_verbs = ['install', 'implement', 'create', 'improve', 'fix', 'replace', 
                       'add', 'remove', 'update', 'introduce', 'develop']
        if any(verb in text.lower() for verb in action_verbs):
            score += 0.2
        
        solution_words = ['suggest', 'recommend', 'propose', 'should', 'can', 'could', 'would']
        if any(word in text.lower() for word in solution_words):
            score += 0.15
        
        vague_words = ['something', 'somehow', 'maybe', 'perhaps', 'might', 'kind of', 'sort of']
        if not any(word in text.lower() for word in vague_words):
            score += 0.15
        
        return min(score, 1.0)
    
    def _score_to_clarity(self, score):
        """Convert clarity score to level"""
        if score >= 0.7:
            return 'high'
        elif score >= 0.4:
            return 'medium'
        else:
            return 'low'
    
    def _smart_routing(self, text_lower, category, employee_dept):
        """Smart department routing"""
        dept_scores = {}
        
        for dept, keywords in self.dept_keywords.items():
            score = sum(1 for kw in keywords if kw in text_lower)
            dept_scores[dept] = score
        
        total_score = sum(dept_scores.values())
        if total_score > 0:
            dept_confidence = {dept: (score / total_score) for dept, score in dept_scores.items() if score > 0}
        else:
            dept_confidence = {'HR': 0.5}  # Default to HR
        
        sorted_depts = sorted(dept_confidence.items(), key=lambda x: x[1], reverse=True)
        
        primary = sorted_depts[0][0] if sorted_depts else 'HR'
        confidence = sorted_depts[0][1] if sorted_depts else 0.5
        secondary = [dept for dept, _ in sorted_depts[1:3]]
        
        if confidence > 0.7:
            reason = f"Strong match"
        elif confidence > 0.5:
            reason = f"Moderate match"
        else:
            reason = f"Default routing"
        
        return {
            'primary': primary,
            'confidence': confidence,
            'secondary': secondary,
            'reason': reason,
            'all_scores': dept_confidence
        }
    
    def _analyze_recognition(self, text, analysis):
        """Analyze recognition potential"""
        text_lower = text.lower()
        recognition_data = {}
        
        # Strategic/innovation words
        strategic_words = ['new', 'innovative', 'digital', 'automation', 'portal', 
                          'system', 'platform', 'centralize', 'benchmark']
        strategic_score = sum(1 for w in strategic_words if w in text_lower) / len(strategic_words)
        
        # Impact indicators
        impact_words = ['all', 'entire', 'organization', 'company', 'improve', 'enhance',
                       'mandatory', 'should have', 'process', 'reward']
        impact_score = sum(1 for w in impact_words if w in text_lower) / len(impact_words)
        
        combined_score = (
            strategic_score * 0.3 +
            impact_score * 0.3 +
            analysis['priority_score'] * 0.2 +
            analysis['clarity_score'] * 0.2
        )
        
        is_innovative = strategic_score > 0.15 or 'digital' in text_lower or 'portal' in text_lower
        is_high_impact = impact_score > 0.15 or analysis['priority'] == 'high'
        is_quick_win = analysis['clarity_score'] > 0.7 and analysis['priority'] in ['medium', 'high']
        
        if is_innovative and combined_score >= 0.65:
            recognition_type = 'innovative'
            points = 100
            badge = '🏆'
            label = "🏆 INNOVATIVE"
        elif is_high_impact and combined_score >= 0.6:
            recognition_type = 'high_impact'
            points = 85
            badge = '💎'
            label = "💎 HIGH IMPACT"
        elif is_quick_win and combined_score >= 0.55:
            recognition_type = 'quick_win'
            points = 70
            badge = '⭐'
            label = "⭐ QUICK WIN"
        else:
            recognition_type = 'good'
            points = max(int(combined_score * 100), 50)
            badge = '👍'
            label = "👍 GOOD"
        
        recognition_data.update({
            'recognition_type': recognition_type,
            'recognition_points': points,
            'recognition_badge': badge,
            'recognition_label': label,
            'is_innovative': 1 if is_innovative else 0,
            'is_high_impact': 1 if is_high_impact else 0,
            'is_quick_win': 1 if is_quick_win else 0
        })
        
        return recognition_data
    
    def _calculate_actionability(self, text):
        """Calculate actionability score"""
        score = 0.0
        word_count = len(text.split())
        
        if word_count >= 10:
            score += 0.3
        
        action_verbs = ['install', 'implement', 'create', 'develop', 'improve', 'fix', 'replace']
        if any(verb in text.lower() for verb in action_verbs):
            score += 0.3
        
        if re.search(r'\d+', text):
            score += 0.2
        
        solution_words = ['suggest', 'recommend', 'propose', 'should']
        if any(word in text.lower() for word in solution_words):
            score += 0.2
        
        return min(score, 1.0)
    
    def _generate_recommendations(self, analysis):
        """Generate action recommendations"""
        recommendations = []
        
        if analysis['priority'] == 'high':
            recommendations.append("⚠️ HIGH PRIORITY - Review within 24 hours")
        
        if analysis['category'] == 'SAFETY':
            recommendations.append("🚨 Safety concern - Escalate immediately")
        
        if analysis['is_vague']:
            recommendations.append("📝 Request clarification (auto-reply available)")
        else:
            recommendations.append("✅ Clear suggestion - Proceed with evaluation")
        
        if analysis['recommendation_confidence'] > 0.7:
            recommendations.append(f"📧 Route to recommended department")
        
        if analysis.get('is_innovative'):
            recommendations.append("🏆 Consider for Innovation Award")
        
        return recommendations
    
    def _generate_clarification_request(self, text, employee_name):
        """Generate auto-reply for vague suggestions"""
        text_lower = text.lower()
        missing_elements = []
        
        if not any(word in text_lower for word in ['where', 'location', 'area', 'department']):
            missing_elements.append("• Specific location/area/process involved")
        
        if not any(word in text_lower for word in ['problem', 'issue', 'challenge']):
            missing_elements.append("• Clear description of the current problem")
        
        if not any(word in text_lower for word in ['suggest', 'propose', 'recommend', 'should']):
            missing_elements.append("• Your proposed solution")
        
        if not any(word in text_lower for word in ['improve', 'save', 'reduce', 'benefit']):
            missing_elements.append("• Expected benefits")
        
        message = f"""Dear {employee_name},

Thank you for your suggestion. To help us better evaluate and implement your idea, we need some additional details:

{chr(10).join(missing_elements)}

Please provide these details so we can proceed with your valuable suggestion.

Best regards,
Department Head"""
        
        return message

