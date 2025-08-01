#!/usr/bin/env python3
"""
Test script to demonstrate all three Lambda functions working together
Run this after deploying the CloudFormation stack
"""

import requests
import json
import time
import boto3

def get_api_urls():
    """Get API URLs from CloudFormation stack outputs"""
    cf = boto3.client('cloudformation', region_name='us-east-1')
    
    try:
        response = cf.describe_stacks(StackName='clickstream-analytics-stack')
        outputs = response['Stacks'][0]['Outputs']
        
        urls = {}
        for output in outputs:
            if 'clickstream-api-url' in output['ExportName']:
                urls['clickstream'] = output['OutputValue']
            elif 'persona-api-url' in output['ExportName']:
                urls['persona'] = output['OutputValue']
            elif 'chatbot-api-url' in output['ExportName']:
                urls['chatbot'] = output['OutputValue']
        
        return urls
    except Exception as e:
        print(f"Error getting API URLs: {e}")
        return None

def test_clickstream_ingestion(api_url, user_id="test_user_123"):
    """Test the clickstream ingestion Lambda function"""
    print("🔄 Testing Clickstream Ingestion...")
    
    # Sample clickstream events
    events = [
        {
            "user_id": user_id,
            "session_id": "session_001",
            "action": "page_view",
            "page": "/products/shoes",
            "product": "nike-air-max",
            "timestamp": "2024-01-01T12:00:00Z"
        },
        {
            "user_id": user_id,
            "session_id": "session_001",
            "action": "add_to_cart",
            "page": "/products/shoes",
            "product": "nike-air-max",
            "quantity": 1,
            "timestamp": "2024-01-01T12:05:00Z"
        },
        {
            "user_id": user_id,
            "session_id": "session_001",
            "action": "purchase",
            "page": "/checkout",
            "product": "nike-air-max",
            "amount": 129.99,
            "timestamp": "2024-01-01T12:10:00Z"
        }
    ]
    
    for event in events:
        try:
            response = requests.post(api_url, json=event)
            if response.status_code == 200:
                print(f"✅ Event sent successfully: {event['action']}")
                print(f"   Response: {response.json()}")
            else:
                print(f"❌ Failed to send event: {response.status_code}")
                print(f"   Response: {response.text}")
        except Exception as e:
            print(f"❌ Error sending event: {e}")
        
        time.sleep(1)  # Small delay between events
    
    print("⏳ Waiting 10 seconds for data to be processed...")
    time.sleep(10)

def test_persona_generation(api_url, user_id="test_user_123"):
    """Test the persona generation Lambda function"""
    print("\n🧠 Testing Persona Generation...")
    
    payload = {"user_id": user_id}
    
    try:
        response = requests.post(api_url, json=payload)
        if response.status_code == 200:
            result = response.json()
            print("✅ Persona generated successfully!")
            print(f"   User ID: {result.get('user_id')}")
            print(f"   Persona: {result.get('persona', 'No persona data')[:200]}...")
            return True
        else:
            print(f"❌ Failed to generate persona: {response.status_code}")
            print(f"   Response: {response.text}")
            return False
    except Exception as e:
        print(f"❌ Error generating persona: {e}")
        return False

def test_chatbot(api_url, user_id="test_user_123"):
    """Test the chatbot Lambda function"""
    print("\n🤖 Testing Chatbot...")
    
    # Test messages
    messages = [
        "Hi, can you recommend some shoes for me?",
        "What's popular in athletic wear?",
        "I'm looking for something under $150"
    ]
    
    for message in messages:
        payload = {
            "user_id": user_id,
            "message": message
        }
        
        try:
            response = requests.post(api_url, json=payload)
            if response.status_code == 200:
                result = response.json()
                print(f"✅ User: {message}")
                print(f"   Bot: {result.get('response', 'No response')[:150]}...")
            else:
                print(f"❌ Failed to get chatbot response: {response.status_code}")
                print(f"   Response: {response.text}")
        except Exception as e:
            print(f"❌ Error with chatbot: {e}")
        
        time.sleep(2)  # Small delay between messages

def main():
    print("🚀 Testing Clickstream Analytics Lambda Functions")
    print("=" * 50)
    
    # Get API URLs from CloudFormation
    urls = get_api_urls()
    if not urls:
        print("❌ Could not retrieve API URLs from CloudFormation stack")
        print("Make sure the stack is deployed and you have AWS credentials configured")
        return
    
    print(f"📋 API URLs retrieved:")
    for service, url in urls.items():
        print(f"   {service}: {url}")
    print()
    
    user_id = "test_user_123"
    
    # Test 1: Clickstream Ingestion
    if 'clickstream' in urls:
        test_clickstream_ingestion(urls['clickstream'], user_id)
    
    # Test 2: Persona Generation
    if 'persona' in urls:
        persona_success = test_persona_generation(urls['persona'], user_id)
    
    # Test 3: Chatbot (works better after persona is generated)
    if 'chatbot' in urls:
        test_chatbot(urls['chatbot'], user_id)
    
    print("\n🎉 Testing completed!")
    print("\n📊 What happened:")
    print("1. Clickstream events were sent to Lambda → Firehose → S3")
    print("2. User session data was stored in DynamoDB")
    print("3. Persona was generated using Bedrock AI based on user behavior")
    print("4. Chatbot used the persona to provide personalized responses")

if __name__ == "__main__":
    main()
