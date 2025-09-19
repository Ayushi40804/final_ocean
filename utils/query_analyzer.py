"""
Query Analyzer for AI Chatbot - Analyzes user requests and determines relevant data to fetch
"""

import re
import json
from typing import Dict, List, Any, Optional
from datetime import datetime, timedelta
from dataclasses import dataclass
from utils.database import ArgoDatabase
import pandas as pd

@dataclass
class QueryIntent:
    """Structure to hold analyzed query intent"""
    intent_type: str  # 'temperature', 'salinity', 'pollution', 'bot_status', 'general', etc.
    entities: Dict[str, Any]  # Extracted entities like regions, dates, specific values
    filters: Dict[str, Any]  # Database filters to apply
    confidence: float  # Confidence score of the analysis
    suggested_response_type: str  # 'statistical', 'tabular', 'map', 'alert', etc.

class QueryAnalyzer:
    """Intelligent query analyzer for oceanographic data requests"""
    
    def __init__(self):
        self.db = ArgoDatabase()
        
        # Define intent patterns
        self.intent_patterns = {
            'temperature': {
                'keywords': ['temperature', 'temp', 'thermal', 'heat', 'hot', 'cold', 'warming', 'cooling'],
                'phrases': ['temperature data', 'thermal profile', 'heat distribution', 'ocean temperature']
            },
            'salinity': {
                'keywords': ['salinity', 'salt', 'psu', 'chlorinity', 'conductivity'],
                'phrases': ['salt content', 'salinity levels', 'salt concentration']
            },
            'pollution': {
                'keywords': ['pollution', 'contamination', 'toxic', 'waste', 'pollutant', 'clean', 'dirty'],
                'phrases': ['pollution levels', 'contamination alert', 'environmental impact', 'water quality']
            },
            'bot_status': {
                'keywords': ['bot', 'agro', 'robot', 'device', 'sensor', 'equipment', 'fleet'],
                'phrases': ['bot status', 'agro bot', 'device health', 'sensor network', 'equipment status']
            },
            'location': {
                'keywords': ['region', 'area', 'location', 'arabian', 'bengal', 'ocean', 'sea', 'latitude', 'longitude'],
                'phrases': ['arabian sea', 'bay of bengal', 'indian ocean', 'specific location', 'regional data']
            },
            'time_series': {
                'keywords': ['trend', 'change', 'over time', 'history', 'historical', 'recent', 'past', 'timeline'],
                'phrases': ['data over time', 'historical trends', 'recent changes', 'temporal analysis']
            },
            'statistics': {
                'keywords': ['average', 'mean', 'median', 'max', 'min', 'minimum', 'maximum', 'total', 'count', 'sum'],
                'phrases': ['statistical analysis', 'summary statistics', 'data summary', 'aggregate data']
            },
            'comparison': {
                'keywords': ['compare', 'difference', 'between', 'versus', 'vs', 'contrast', 'similar', 'different'],
                'phrases': ['compare regions', 'difference between', 'regional comparison', 'data comparison']
            },
            'alerts': {
                'keywords': ['alert', 'warning', 'alarm', 'emergency', 'critical', 'urgent', 'problem', 'issue'],
                'phrases': ['active alerts', 'warning systems', 'emergency notifications', 'critical issues']
            },
            'depth_profile': {
                'keywords': ['depth', 'profile', 'vertical', 'deep', 'shallow', 'bottom', 'surface', 'layer'],
                'phrases': ['depth profile', 'vertical distribution', 'water column', 'depth analysis']
            }
        }
        
        # Region mappings
        self.region_mappings = {
            'arabian sea': 'Arabian Sea',
            'arabian': 'Arabian Sea',
            'bay of bengal': 'Bay of Bengal',
            'bengal': 'Bay of Bengal',
            'indian ocean': 'Indian Ocean',
            'ocean': 'Indian Ocean'
        }
        
        # Time period mappings
        self.time_mappings = {
            'today': 0,
            'yesterday': 1,
            'last week': 7,
            'past week': 7,
            'last month': 30,
            'past month': 30,
            'recent': 7,
            'latest': 1
        }

    def analyze_query(self, query: str) -> QueryIntent:
        """Analyze user query and determine intent and data requirements"""
        query_lower = query.lower()
        
        # Extract intents
        detected_intents = self._detect_intents(query_lower)
        
        # Extract entities
        entities = self._extract_entities(query_lower)
        
        # Determine primary intent
        primary_intent = self._determine_primary_intent(detected_intents, query_lower)
        
        # Generate database filters
        filters = self._generate_filters(entities, primary_intent)
        
        # Calculate confidence
        confidence = self._calculate_confidence(detected_intents, entities, query_lower)
        
        # Suggest response type
        response_type = self._suggest_response_type(primary_intent, entities)
        
        return QueryIntent(
            intent_type=primary_intent,
            entities=entities,
            filters=filters,
            confidence=confidence,
            suggested_response_type=response_type
        )

    def _detect_intents(self, query: str) -> Dict[str, float]:
        """Detect all possible intents in the query with confidence scores"""
        detected = {}
        
        for intent_type, patterns in self.intent_patterns.items():
            score = 0
            
            # Check keywords
            for keyword in patterns['keywords']:
                if keyword in query:
                    score += 1
            
            # Check phrases (higher weight)
            for phrase in patterns['phrases']:
                if phrase in query:
                    score += 2
            
            if score > 0:
                detected[intent_type] = score / (len(patterns['keywords']) + len(patterns['phrases']) * 2)
        
        return detected

    def _extract_entities(self, query: str) -> Dict[str, Any]:
        """Extract specific entities from the query"""
        entities = {}
        
        # Extract regions
        for region_key, region_value in self.region_mappings.items():
            if region_key in query:
                entities['region'] = region_value
                break
        
        # Extract time periods
        for time_key, days_ago in self.time_mappings.items():
            if time_key in query:
                entities['time_period'] = time_key
                entities['days_ago'] = days_ago
                break
        
        # Extract specific float IDs
        float_match = re.search(r'float\s+(\d+)', query)
        if float_match:
            entities['float_id'] = float_match.group(1)
        
        # Extract coordinate ranges
        lat_match = re.search(r'latitude\s+([+-]?\d+\.?\d*)', query)
        lon_match = re.search(r'longitude\s+([+-]?\d+\.?\d*)', query)
        if lat_match:
            entities['latitude'] = float(lat_match.group(1))
        if lon_match:
            entities['longitude'] = float(lon_match.group(1))
        
        # Extract numerical ranges
        temp_range = re.search(r'temperature.*?(\d+\.?\d*)\s*[-to]\s*(\d+\.?\d*)', query)
        if temp_range:
            entities['temperature_range'] = {
                'min': float(temp_range.group(1)),
                'max': float(temp_range.group(2))
            }
        
        # Extract depth ranges
        depth_match = re.search(r'depth.*?(\d+\.?\d*)', query)
        if depth_match:
            entities['max_depth'] = float(depth_match.group(1))
        
        # Extract comparison indicators
        if any(word in query for word in ['compare', 'vs', 'versus', 'between']):
            entities['comparison_requested'] = True
        
        # Extract statistical requests
        stat_words = ['average', 'mean', 'max', 'min', 'total', 'count']
        for stat in stat_words:
            if stat in query:
                entities['requested_statistic'] = stat
                break
        
        return entities

    def _determine_primary_intent(self, detected_intents: Dict[str, float], query: str) -> str:
        """Determine the primary intent from detected intents"""
        if not detected_intents:
            return 'general'
        
        # If multiple intents, prioritize based on context
        if len(detected_intents) > 1:
            # Prioritize data-specific intents over general ones
            priority_order = ['temperature', 'salinity', 'pollution', 'bot_status', 'alerts', 
                            'depth_profile', 'location', 'time_series', 'statistics', 'comparison']
            
            for intent in priority_order:
                if intent in detected_intents:
                    return intent
        
        # Return highest scoring intent
        return max(detected_intents.items(), key=lambda x: x[1])[0]

    def _generate_filters(self, entities: Dict[str, Any], intent: str) -> Dict[str, Any]:
        """Generate database filters based on extracted entities"""
        filters = {}
        
        # Region filter
        if 'region' in entities:
            filters['region'] = entities['region']
        
        # Time filter
        if 'days_ago' in entities:
            date_threshold = datetime.now() - timedelta(days=entities['days_ago'])
            filters['date_after'] = date_threshold
        
        # Float ID filter
        if 'float_id' in entities:
            filters['float_id'] = entities['float_id']
        
        # Location filters
        if 'latitude' in entities and 'longitude' in entities:
            # Create a bounding box around the point (±1 degree)
            filters['latitude_range'] = (entities['latitude'] - 1, entities['latitude'] + 1)
            filters['longitude_range'] = (entities['longitude'] - 1, entities['longitude'] + 1)
        
        # Temperature range filter
        if 'temperature_range' in entities:
            filters['temperature_min'] = entities['temperature_range']['min']
            filters['temperature_max'] = entities['temperature_range']['max']
        
        # Depth filter
        if 'max_depth' in entities:
            filters['max_depth'] = entities['max_depth']
        
        return filters

    def _calculate_confidence(self, detected_intents: Dict[str, float], 
                            entities: Dict[str, Any], query: str) -> float:
        """Calculate confidence score for the analysis"""
        base_confidence = 0.5
        
        # Boost confidence for detected intents
        if detected_intents:
            intent_boost = sum(detected_intents.values()) * 0.2
            base_confidence += min(intent_boost, 0.3)
        
        # Boost confidence for extracted entities
        entity_boost = len(entities) * 0.05
        base_confidence += min(entity_boost, 0.2)
        
        # Reduce confidence for very short or vague queries
        if len(query.split()) < 3:
            base_confidence -= 0.2
        
        # Boost confidence for specific technical terms
        technical_terms = ['argo', 'float', 'psu', 'salinity', 'temperature', 'depth', 'profile']
        tech_boost = sum(1 for term in technical_terms if term in query.lower()) * 0.05
        base_confidence += min(tech_boost, 0.15)
        
        return min(max(base_confidence, 0.0), 1.0)

    def _suggest_response_type(self, intent: str, entities: Dict[str, Any]) -> str:
        """Suggest the type of response to generate"""
        if intent == 'statistics' or 'requested_statistic' in entities:
            return 'statistical'
        elif intent == 'comparison' or 'comparison_requested' in entities:
            return 'comparative'
        elif intent == 'location':
            return 'map'
        elif intent == 'alerts' or intent == 'pollution':
            return 'alert'
        elif intent == 'time_series':
            return 'temporal'
        elif intent == 'depth_profile':
            return 'profile'
        elif intent == 'bot_status':
            return 'status'
        else:
            return 'tabular'

    def fetch_relevant_data(self, query_intent: QueryIntent) -> Dict[str, Any]:
        """Fetch relevant data from database based on analyzed intent"""
        try:
            data_response = {
                'intent': query_intent.intent_type,
                'confidence': query_intent.confidence,
                'response_type': query_intent.suggested_response_type,
                'data': {},
                'summary': {},
                'recommendations': []
            }
            
            # Build SQL query based on intent and filters
            if query_intent.intent_type in ['temperature', 'salinity', 'depth_profile', 'statistics']:
                data_response['data'] = self._fetch_oceanographic_data(query_intent)
            elif query_intent.intent_type == 'bot_status':
                data_response['data'] = self._fetch_bot_data(query_intent)
            elif query_intent.intent_type in ['pollution', 'alerts']:
                data_response['data'] = self._fetch_alert_data(query_intent)
            elif query_intent.intent_type == 'comparison':
                data_response['data'] = self._fetch_comparative_data(query_intent)
            elif query_intent.intent_type == 'location':
                data_response['data'] = self._fetch_location_data(query_intent)
            else:
                data_response['data'] = self._fetch_general_data(query_intent)
            
            # Generate summary
            data_response['summary'] = self._generate_summary(data_response['data'], query_intent)
            
            # Generate recommendations
            data_response['recommendations'] = self._generate_recommendations(query_intent)
            
            return data_response
            
        except Exception as e:
            return {
                'intent': query_intent.intent_type,
                'confidence': 0.0,
                'response_type': 'error',
                'data': {},
                'summary': {'error': str(e)},
                'recommendations': ['Try rephrasing your question', 'Check database connectivity']
            }

    def _fetch_oceanographic_data(self, query_intent: QueryIntent) -> Dict[str, Any]:
        """Fetch oceanographic data (temperature, salinity, etc.)"""
        filters = query_intent.filters
        base_query = """
        SELECT float_id, latitude, longitude, temperature, salinity, 
               pressure, depth, ph, date_time, region
        FROM argo_profiles 
        WHERE temperature IS NOT NULL AND salinity IS NOT NULL
        """
        
        conditions = []
        params = []
        
        # Apply filters
        if 'region' in filters:
            conditions.append("region = %s")
            params.append(filters['region'])
        
        if 'date_after' in filters:
            conditions.append("date_time >= %s")
            params.append(filters['date_after'])
        
        if 'float_id' in filters:
            conditions.append("float_id = %s")
            params.append(filters['float_id'])
        
        if 'temperature_min' in filters:
            conditions.append("temperature >= %s")
            params.append(filters['temperature_min'])
        
        if 'temperature_max' in filters:
            conditions.append("temperature <= %s")
            params.append(filters['temperature_max'])
        
        if 'max_depth' in filters:
            conditions.append("depth <= %s")
            params.append(filters['max_depth'])
        
        if conditions:
            base_query += " AND " + " AND ".join(conditions)
        
        base_query += " ORDER BY date_time DESC LIMIT 100"
        
        with self.db.engine.connect() as conn:
            df = pd.read_sql_query(base_query, conn, params=params)
        
        return {
            'measurements': df.to_dict('records'),
            'count': len(df),
            'statistics': {
                'avg_temperature': df['temperature'].mean() if not df.empty else 0,
                'avg_salinity': df['salinity'].mean() if not df.empty else 0,
                'avg_depth': df['depth'].mean() if not df.empty else 0,
                'unique_floats': df['float_id'].nunique() if not df.empty else 0,
                'regions': df['region'].unique().tolist() if not df.empty else []
            }
        }

    def _fetch_bot_data(self, query_intent: QueryIntent) -> Dict[str, Any]:
        """Fetch agro-bot status data"""
        query = """
        SELECT bot_name, status, latitude, longitude, battery_level, 
               last_update, temperature, salinity, ph
        FROM agro_bots
        """
        
        filters = query_intent.filters
        conditions = []
        params = []
        
        if 'region' in filters:
            # Approximate region filtering for bots
            if filters['region'] == 'Arabian Sea':
                conditions.append("longitude < 70")
            elif filters['region'] == 'Bay of Bengal':
                conditions.append("longitude > 75")
        
        if conditions:
            query += " WHERE " + " AND ".join(conditions)
        
        with self.db.engine.connect() as conn:
            df = pd.read_sql_query(query, conn, params=params)
        
        return {
            'bots': df.to_dict('records'),
            'count': len(df),
            'active_count': len(df[df['status'] == 'ACTIVE']) if not df.empty else 0,
            'maintenance_count': len(df[df['status'] == 'MAINTENANCE']) if not df.empty else 0,
            'avg_battery': df['battery_level'].mean() if not df.empty else 0
        }

    def _fetch_alert_data(self, query_intent: QueryIntent) -> Dict[str, Any]:
        """Fetch pollution and alert data"""
        query = """
        SELECT latitude, longitude, temperature, salinity, current_speed,
               pollution_index, alert_level, last_update
        FROM ocean_conditions
        """
        
        filters = query_intent.filters
        conditions = ["pollution_index > 1.5"]  # Only show areas with some pollution concern
        params = []
        
        if 'region' in filters:
            if filters['region'] == 'Arabian Sea':
                conditions.append("longitude < 70")
            elif filters['region'] == 'Bay of Bengal':
                conditions.append("longitude > 75")
        
        if conditions:
            query += " WHERE " + " AND ".join(conditions)
        
        query += " ORDER BY pollution_index DESC"
        
        with self.db.engine.connect() as conn:
            df = pd.read_sql_query(query, conn, params=params)
        
        return {
            'conditions': df.to_dict('records'),
            'count': len(df),
            'high_alerts': len(df[df['alert_level'] == 'HIGH']) if not df.empty else 0,
            'medium_alerts': len(df[df['alert_level'] == 'MEDIUM']) if not df.empty else 0,
            'max_pollution': df['pollution_index'].max() if not df.empty else 0,
            'avg_pollution': df['pollution_index'].mean() if not df.empty else 0
        }

    def _fetch_comparative_data(self, query_intent: QueryIntent) -> Dict[str, Any]:
        """Fetch data for comparison queries"""
        query = """
        SELECT region, 
               COUNT(*) as measurement_count,
               AVG(temperature) as avg_temperature,
               AVG(salinity) as avg_salinity,
               AVG(depth) as avg_depth,
               MIN(temperature) as min_temperature,
               MAX(temperature) as max_temperature
        FROM argo_profiles 
        WHERE temperature IS NOT NULL AND salinity IS NOT NULL
        GROUP BY region
        ORDER BY measurement_count DESC
        """
        
        with self.db.engine.connect() as conn:
            df = pd.read_sql_query(query, conn)
        
        return {
            'regional_comparison': df.to_dict('records'),
            'regions': df['region'].tolist() if not df.empty else [],
            'total_measurements': df['measurement_count'].sum() if not df.empty else 0
        }

    def _fetch_location_data(self, query_intent: QueryIntent) -> Dict[str, Any]:
        """Fetch location-specific data"""
        return self._fetch_oceanographic_data(query_intent)

    def _fetch_general_data(self, query_intent: QueryIntent) -> Dict[str, Any]:
        """Fetch general overview data"""
        # Get overall statistics
        stats_query = """
        SELECT 
            COUNT(*) as total_measurements,
            COUNT(DISTINCT float_id) as unique_floats,
            AVG(temperature) as avg_temperature,
            AVG(salinity) as avg_salinity,
            COUNT(DISTINCT region) as regions_covered
        FROM argo_profiles 
        WHERE temperature IS NOT NULL AND salinity IS NOT NULL
        """
        
        with self.db.engine.connect() as conn:
            stats_df = pd.read_sql_query(stats_query, conn)
            
            # Get recent data
            recent_query = """
            SELECT float_id, latitude, longitude, temperature, salinity, 
                   date_time, region
            FROM argo_profiles 
            WHERE temperature IS NOT NULL AND salinity IS NOT NULL
            ORDER BY date_time DESC 
            LIMIT 10
            """
            recent_df = pd.read_sql_query(recent_query, conn)
        
        return {
            'overview_stats': stats_df.to_dict('records')[0] if not stats_df.empty else {},
            'recent_measurements': recent_df.to_dict('records'),
            'data_available': not stats_df.empty
        }

    def _generate_summary(self, data: Dict[str, Any], query_intent: QueryIntent) -> Dict[str, Any]:
        """Generate a summary of the fetched data"""
        summary = {
            'intent_detected': query_intent.intent_type,
            'confidence': query_intent.confidence,
            'data_points_retrieved': 0,
            'key_findings': []
        }
        
        # Count data points based on response type
        if 'measurements' in data:
            summary['data_points_retrieved'] = data['count']
            if data['statistics']:
                summary['key_findings'].append(f"Average temperature: {data['statistics']['avg_temperature']:.2f}°C")
                summary['key_findings'].append(f"Average salinity: {data['statistics']['avg_salinity']:.2f} PSU")
        elif 'bots' in data:
            summary['data_points_retrieved'] = data['count']
            summary['key_findings'].append(f"{data['active_count']} active bots, {data['maintenance_count']} in maintenance")
        elif 'conditions' in data:
            summary['data_points_retrieved'] = data['count']
            summary['key_findings'].append(f"{data['high_alerts']} high pollution alerts")
        
        return summary

    def _generate_recommendations(self, query_intent: QueryIntent) -> List[str]:
        """Generate recommendations based on the query"""
        recommendations = []
        
        if query_intent.confidence < 0.6:
            recommendations.append("Try being more specific about what data you need")
            recommendations.append("Use technical terms like 'temperature', 'salinity', or 'ARGO floats'")
        
        if query_intent.intent_type == 'general':
            recommendations.append("Ask about specific parameters like temperature or salinity")
            recommendations.append("Try queries like 'Show temperature data for Arabian Sea'")
        
        if 'region' not in query_intent.entities:
            recommendations.append("Specify a region: Arabian Sea, Bay of Bengal, or Indian Ocean")
        
        recommendations.append("Use follow-up questions to drill down into specific aspects")
        
        return recommendations[:3]  # Limit to top 3 recommendations


def test_query_analyzer():
    """Test function for the query analyzer"""
    analyzer = QueryAnalyzer()
    
    test_queries = [
        "What is the average temperature in Arabian Sea?",
        "Show me salinity data from the last week",
        "Compare temperature between Arabian Sea and Bay of Bengal",
        "Which bots are currently active?",
        "Are there any pollution alerts?",
        "Show me depth profile for float 2902388",
        "What's the temperature range at depth 100m?"
    ]
    
    for query in test_queries:
        print(f"\nQuery: {query}")
        intent = analyzer.analyze_query(query)
        print(f"Intent: {intent.intent_type} (confidence: {intent.confidence:.2f})")
        print(f"Entities: {intent.entities}")
        print(f"Response type: {intent.suggested_response_type}")
        print("-" * 50)

if __name__ == "__main__":
    test_query_analyzer()