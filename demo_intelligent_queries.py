#!/usr/bin/env python3
"""
Demo script showing intelligent query analysis in action
"""

from utils.query_analyzer import QueryAnalyzer
import json

def demo_intelligent_queries():
    """Demonstrate the intelligent query analyzer with real examples"""
    print('🌊 AGRO-OCEAN INTELLIGENT QUERY ANALYZER DEMO')
    print('=' * 60)
    print('This demo shows how user requests are analyzed before fetching data')
    print()

    analyzer = QueryAnalyzer()

    # Demo queries that showcase different capabilities
    demo_queries = [
        {
            'query': 'What is the average temperature in Arabian Sea?',
            'description': 'Statistical query with geographic filtering'
        },
        {
            'query': 'Show me salinity data from the last week',
            'description': 'Time-based filtering with specific parameter'
        },
        {
            'query': 'Compare temperature between Arabian Sea and Bay of Bengal',
            'description': 'Regional comparison request'
        },
        {
            'query': 'Which agro bots are currently active?',
            'description': 'Equipment status monitoring'
        },
        {
            'query': 'Are there any high pollution alerts?',
            'description': 'Environmental monitoring and alerts'
        },
        {
            'query': 'Show temperature data for ARGO float 2902388',
            'description': 'Specific device data retrieval'
        },
        {
            'query': 'What are the recent trends in ocean temperature?',
            'description': 'Temporal analysis request'
        }
    ]

    for i, demo in enumerate(demo_queries, 1):
        query = demo['query']
        description = demo['description']
        
        print(f'📝 DEMO {i}/7: {description}')
        print(f'❓ User Query: "{query}"')
        print()
        
        try:
            # Step 1: Analyze the query
            print('🧠 ANALYSIS PHASE:')
            intent = analyzer.analyze_query(query)
            
            print(f'   🎯 Primary Intent: {intent.intent_type}')
            print(f'   🎲 Confidence Level: {intent.confidence:.1%}')
            print(f'   📊 Response Type: {intent.suggested_response_type}')
            
            if intent.entities:
                print(f'   🔍 Extracted Entities:')
                for key, value in intent.entities.items():
                    print(f'      - {key}: {value}')
            
            if intent.filters:
                print(f'   🔧 Database Filters:')
                for key, value in intent.filters.items():
                    if key == 'date_after':
                        print(f'      - {key}: {value.strftime("%Y-%m-%d %H:%M")}')
                    else:
                        print(f'      - {key}: {value}')
            
            print()
            
            # Step 2: Simulate data fetching (show what would happen)
            print('📊 DATA FETCHING SIMULATION:')
            if intent.confidence > 0.6:
                print('   ✅ High confidence - Using intelligent data retrieval')
                print(f'   🎯 Targeting: {intent.intent_type} data')
                
                if intent.filters:
                    print('   🔍 Applying filters to optimize query:')
                    for filter_key, filter_value in intent.filters.items():
                        if filter_key == 'region':
                            print(f'      - Geographic filter: {filter_value}')
                        elif filter_key == 'date_after':
                            print(f'      - Time filter: After {filter_value.strftime("%Y-%m-%d")}')
                        elif filter_key == 'float_id':
                            print(f'      - Device filter: ARGO Float {filter_value}')
                        else:
                            print(f'      - {filter_key}: {filter_value}')
                
                # Show expected SQL query pattern
                print('   💾 Generated SQL pattern:')
                if intent.intent_type in ['temperature', 'salinity', 'statistics']:
                    base_table = 'argo_profiles'
                elif intent.intent_type == 'bot_status':
                    base_table = 'agro_bots'
                elif intent.intent_type in ['pollution', 'alerts']:
                    base_table = 'ocean_conditions'
                else:
                    base_table = 'argo_profiles'
                
                print(f'      SELECT relevant_columns FROM {base_table}')
                if intent.filters:
                    print(f'      WHERE optimized_conditions')
                print(f'      ORDER BY date_time DESC LIMIT 100')
                
            else:
                print('   ⚠️  Lower confidence - Would fallback to general SQL agent')
                print('   💡 Recommendations provided to improve query')
            
            print()
            
            # Step 3: Show response formatting approach
            print('📝 RESPONSE FORMATTING:')
            if intent.suggested_response_type == 'statistical':
                print('   📊 Statistical summary with averages, ranges, counts')
            elif intent.suggested_response_type == 'status':
                print('   🤖 Equipment status report with health indicators')
            elif intent.suggested_response_type == 'alert':
                print('   🚨 Environmental alert summary with priority levels')
            elif intent.suggested_response_type == 'comparative':
                print('   🌍 Side-by-side regional comparison tables')
            elif intent.suggested_response_type == 'tabular':
                print('   📋 Data table with recent measurements')
            elif intent.suggested_response_type == 'temporal':
                print('   📈 Time-series analysis with trend indicators')
            
            print()
            print('=' * 60)
            print()
            
        except Exception as e:
            print(f'❌ Error in demo: {e}')
            print()

    print('🎉 DEMO COMPLETE!')
    print()
    print('💡 KEY BENEFITS OF INTELLIGENT QUERY ANALYSIS:')
    print('   ✅ Faster responses through targeted data retrieval')
    print('   ✅ Reduced database load with optimized queries') 
    print('   ✅ Better user experience with relevant results')
    print('   ✅ Automatic filtering based on user intent')
    print('   ✅ Context-aware response formatting')
    print()
    print('🚀 Ready to test in the Streamlit chatbot at http://localhost:8504')

if __name__ == "__main__":
    demo_intelligent_queries()