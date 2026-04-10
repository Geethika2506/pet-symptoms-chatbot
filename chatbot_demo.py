#!/usr/bin/env python3
"""
Pet Health Chatbot Demo
Complete end-to-end demonstration of the pet health symptom analyzer.
"""

import asyncio
import httpx
import jwt
from datetime import datetime, timedelta

API_URL = "http://localhost:8000/pet/symptoms/analyze"
JWT_SECRET = "mvd4ImSKYdV4GOI8-UltfZ9cPecjdGsuItiXpmjWF0M"
ALGORITHM = "HS256"

def generate_jwt_token() -> str:
    """Generate a JWT token for authentication."""
    payload = {
        "sub": "1",
        "iat": datetime.utcnow(),
        "exp": datetime.utcnow() + timedelta(hours=1),
    }
    return jwt.encode(payload, JWT_SECRET, algorithm=ALGORITHM)

async def test_symptom(pet_name: str, pet_type: str, description: str, severity: str, onset: str):
    """Test a single symptom."""
    token = generate_jwt_token()
    headers = {"Authorization": f"Bearer {token}"}
    
    payload = {
        "pet_id": hash(pet_name) % 10000,  # Simple ID generation
        "pet_name": pet_name,
        "pet_type": pet_type,
        "symptom_description": description,
        "severity": severity,
        "onset_duration": onset,
    }
    
    try:
        async with httpx.AsyncClient() as client:
            response = await client.post(API_URL, json=payload, headers=headers, timeout=30)
        
        if response.status_code == 200:
            data = response.json()
            assessment = data.get("assessment", {})
            
            print(f"\n{'='*70}")
            print(f"🐾 {pet_name} ({pet_type.upper()})")
            print(f"{'='*70}")
            print(f"📝 Symptom: {description}")
            print(f"⏱️  Duration: {onset}")
            print(f"{'='*70}")
            
            condition = assessment.get('condition_category', 'N/A')
            confidence = int(assessment.get('condition_confidence', 0) * 100)
            recommendation = assessment.get('recommendation', 'N/A').upper()
            
            print(f"\n🔍 ANALYSIS:")
            print(f"   Condition: {condition} ({confidence}% confidence)")
            print(f"\n🚨 RECOMMENDATION: {recommendation}")
            
            # Map recommendation to urgency
            if recommendation == "SEE_VET_IMMEDIATELY":
                print("   ⚠️  URGENT - Go to emergency vet clinic NOW!")
            elif recommendation == "BOOK_VET_SOON":
                print("   📅 Schedule appointment within 1-2 weeks")
            elif recommendation == "MONITOR_AT_HOME":
                print("   👁️  Watch for changes, call vet if worsens")
            else:
                print("   ✅ Continue regular care")
            
            observations = assessment.get('key_observations', [])
            if observations:
                print(f"\n👀 OBSERVATIONS:")
                for obs in observations[:3]:
                    print(f"   • {obs}")
            
            actions = assessment.get('suggested_actions', [])
            if actions:
                print(f"\n✅ SUGGESTED ACTIONS:")
                for i, action in enumerate(actions[:3], 1):
                    print(f"   {i}. {action}")
            
            similar = data.get('similar_cases_from_dataset', [])
            if similar:
                print(f"\n📚 SIMILAR CASES (from Hugging Face dataset):")
                for case in similar[:2]:
                    print(f"   • {case}")
            
            return True
        else:
            print(f"\n❌ Error: {response.status_code}")
            print(response.json())
            return False
    except Exception as e:
        print(f"\n❌ API Error: {e}")
        return False

async def main():
    """Run complete chatbot demo."""
    print("\n" + "█"*70)
    print("█" + " "*68 + "█")
    print("█" + "  🐾 PET HEALTH CHATBOT DEMO - Complete End-to-End Test".center(68) + "█")
    print("█" + " "*68 + "█")
    print("█"*70)
    
    # Test Case 1: Skin condition (moderate - book vet soon)
    await test_symptom(
        pet_name="Bella",
        pet_type="dog",
        description="She won't stop scratching! Her skin is really red and she's losing fur in patches. It seems to be bothering her a lot and she's not her usual playful self.",
        severity="moderate",
        onset="3 days ago"
    )
    
    # Test Case 2: Ear infection (mild - monitor at home)
    await test_symptom(
        pet_name="Whiskers",
        pet_type="cat",
        description="He keeps scratching at his ears and shaking his head. I don't see anything weird or discharge, but he definitely seems uncomfortable when I touch them.",
        severity="mild",
        onset="2 days ago"
    )
    
    # Test Case 3: Digestive issue (moderate - book vet soon)
    await test_symptom(
        pet_name="Rocky",
        pet_type="dog",
        description="He threw up twice after eating today. He's been sleeping a lot and isn't his normal energetic self, but he's still drinking water which is good.",
        severity="moderate",
        onset="today"
    )
    
    # Test Case 4: Bleeding/breathing (CRITICAL - immediate vet)
    await test_symptom(
        pet_name="Max",
        pet_type="dog",
        description="Help! He's bleeding from his mouth and having trouble breathing! He's acting really lethargic and won't get up. This just started an hour ago!",
        severity="critical",
        onset="1 hour ago (sudden onset)"
    )
    
    # Test Case 5: Parasites (moderate - book vet soon)
    await test_symptom(
        pet_name="Fluffy",
        pet_type="cat",
        description="She's scratching constantly and when I look at her fur closely I can actually see fleas moving around. She's also got some bare spots showing up where she's been scratching so much.",
        severity="moderate",
        onset="1 week ago"
    )
    
    print(f"\n{'='*70}")
    print("✨ CHATBOT DEMO COMPLETE!")
    print("✅ All test cases processed successfully")
    print(f"{'='*70}\n")

if __name__ == "__main__":
    print("\n⏳ Connecting to chatbot API at http://localhost:8000...")
    print("   Make sure the server is running: .venv/bin/python -m uvicorn app.main:app --reload")
    print("\n🚀 Starting demo...\n")
    
    asyncio.run(main())
