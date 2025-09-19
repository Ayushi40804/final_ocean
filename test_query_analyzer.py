#!/usr/bin/env python3
"""
Test script for the intelligent query analyzer
"""

from utils.query_analyzer import QueryAnalyzer

def test_intelligent_processing():
    """Test the complete intelligent query processing pipeline"""
    print('📊 Testing Intelligent Data Fetching')
    print('=' * 50)

    analyzer = QueryAnalyzer()

    # Test queries
    test_queries = [
        'What is the average temperature in Arabian Sea?',
        'Show me bot status',
        'Are there any pollution alerts?',
        'Compare temperature between regions'
    ]

    for query in test_queries:
        print(f'\n🔍 Testing Query: {query}')
        
        try:
            # Analyze the query
            intent = analyzer.analyze_query(query)
            print(f'✅ Intent Analysis Complete')
            print(f'   - Intent: {intent.intent_type}')
            print(f'   - Confidence: {intent.confidence:.1%}')
            print(f'   - Response Type: {intent.suggested_response_type}')
            
            # Fetch relevant data
            print('📈 Fetching relevant data...')
            data_response = analyzer.fetch_relevant_data(intent)
            
            print(f'✅ Data Fetch Complete')
            summary = data_response.get('summary', {})
            data_points = summary.get('data_points_retrieved', 0)
            key_findings = summary.get('key_findings', [])
            recommendations = data_response.get('recommendations', [])
            
            print(f'   - Data points: {data_points}')
            print(f'   - Key findings: {len(key_findings)}')
            print(f'   - Recommendations: {len(recommendations)}')
            
            # Show sample results
            if key_findings:
                print('   - Sample finding:', key_findings[0])
            
            print('-' * 40)
            
        except Exception as e:
            print(f'❌ Error processing query: {e}')
            import traceback
            traceback.print_exc()
            print('-' * 40)

    print('\n🎉 Intelligent query processing tests completed!')

if __name__ == "__main__":
    test_intelligent_processing()