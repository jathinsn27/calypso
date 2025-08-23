#!/usr/bin/env python3
"""
Comprehensive integration testing for Calypso + FamilyFlow system
Tests all major components and their interactions
"""

import asyncio
import json
import sys
from datetime import datetime, timedelta
from typing import Dict, List, Any
import httpx
import logging

# Configure logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

class IntegrationTester:
    def __init__(self, base_url: str = "http://127.0.0.1:8000"):
        self.base_url = base_url
        self.client = None
        self.test_results = []
        
    async def __aenter__(self):
        self.client = httpx.AsyncClient(base_url=self.base_url, timeout=30.0)
        return self
    
    async def __aexit__(self, exc_type, exc_val, exc_tb):
        if self.client:
            await self.client.aclose()
    
    def add_result(self, test_name: str, passed: bool, details: str = ""):
        """Record test result"""
        self.test_results.append({
            "test": test_name,
            "passed": passed,
            "details": details,
            "timestamp": datetime.now().isoformat()
        })
        status = "✅ PASS" if passed else "❌ FAIL"
        logger.info(f"{status}: {test_name} - {details}")
    
    async def test_health_check(self):
        """Test basic API health"""
        try:
            response = await self.client.get("/api/health")
            passed = response.status_code == 200
            details = f"Status: {response.status_code}, Response: {response.json() if passed else response.text}"
            self.add_result("API Health Check", passed, details)
            return passed
        except Exception as e:
            self.add_result("API Health Check", False, f"Exception: {str(e)}")
            return False
    
    async def test_family_setup(self):
        """Test family creation and management"""
        try:
            # Test family setup
            family_data = {
                "family_name": "Test Integration Family",
                "parents": [
                    {
                        "name": "Alice Test",
                        "work_schedule": "9-5_weekdays",
                        "pickup_preference": "after_work",
                        "work_location": "Downtown Office"
                    },
                    {
                        "name": "Bob Test",
                        "work_schedule": "flexible",
                        "pickup_preference": "anytime",
                        "work_location": "Home Office"
                    }
                ],
                "children": [
                    {"name": "Charlie Test", "age": 8},
                    {"name": "Diana Test", "age": 10}
                ]
            }
            
            response = await self.client.post("/api/family/setup", json=family_data)
            passed = response.status_code == 200
            
            if passed:
                family_response = response.json()
                family_id = family_response.get("family_id")
                details = f"Family created with ID: {family_id}"
                
                # Store family_id for other tests
                self.family_id = family_id
            else:
                details = f"Status: {response.status_code}, Error: {response.text}"
                
            self.add_result("Family Setup", passed, details)
            return passed
            
        except Exception as e:
            self.add_result("Family Setup", False, f"Exception: {str(e)}")
            return False
    
    async def test_family_events(self):
        """Test family calendar events retrieval"""
        if not hasattr(self, 'family_id'):
            self.add_result("Family Events Test", False, "No family_id available")
            return False
            
        try:
            start_date = datetime.now().strftime("%Y-%m-%d")
            end_date = (datetime.now() + timedelta(days=7)).strftime("%Y-%m-%d")
            
            response = await self.client.get(f"/api/calendar/family/{self.family_id}/events?start_date={start_date}&end_date={end_date}")
            passed = response.status_code == 200
            
            if passed:
                events = response.json()
                event_count = sum(len(member_events) for member_events in events.get("events_by_member", {}).values())
                details = f"Retrieved {event_count} events for family"
            else:
                details = f"Status: {response.status_code}, Error: {response.text}"
                
            self.add_result("Family Events Retrieval", passed, details)
            return passed
            
        except Exception as e:
            self.add_result("Family Events Retrieval", False, f"Exception: {str(e)}")
            return False
    
    async def test_coordination_suggestion(self):
        """Test AI coordination suggestions"""
        if not hasattr(self, 'family_id'):
            self.add_result("Coordination Suggestion Test", False, "No family_id available")
            return False
            
        try:
            suggestion_data = {
                "request_id": "test-req-001",
                "family_id": self.family_id,
                "scenario_type": "pickup_coordination",
                "scenario_details": {
                    "child_name": "Charlie Test",
                    "activity": "Soccer Practice", 
                    "pickup_time": "17:00",
                    "location": "Community Center"
                },
                "current_family_status": {
                    "available_parents": ["Alice Test", "Bob Test"]
                }
            }
            
            response = await self.client.post("/api/ai/coordination/suggest", json=suggestion_data)
            passed = response.status_code == 200
            
            if passed:
                suggestion = response.json()
                assigned_parent = suggestion.get("assigned_parent")
                confidence = suggestion.get("confidence_score", 0)
                details = f"AI suggested: {assigned_parent} (confidence: {confidence:.2f})"
            else:
                details = f"Status: {response.status_code}, Error: {response.text}"
                
            self.add_result("AI Coordination Suggestion", passed, details)
            return passed
            
        except Exception as e:
            self.add_result("AI Coordination Suggestion", False, f"Exception: {str(e)}")
            return False
    
    async def test_task_assignment(self):
        """Test AI task assignment with calendar context"""
        try:
            task_data = {
                "prompt": "Pick up Charlie Test from soccer practice at 5pm today",
                "family_calendars": [],
                "current_date": datetime.now().isoformat()
            }
            
            response = await self.client.post("/api/ai/task-assignment", json=task_data)
            passed = response.status_code == 200
            
            if passed:
                assignment = response.json()
                assigned_person = assignment.get("assignedPerson")
                confidence = assignment.get("confidence_score", 0)
                details = f"Task assigned to: {assigned_person} (confidence: {confidence:.2f})"
            else:
                details = f"Status: {response.status_code}, Error: {response.text}"
                
            self.add_result("AI Task Assignment", passed, details)
            return passed
            
        except Exception as e:
            self.add_result("AI Task Assignment", False, f"Exception: {str(e)}")
            return False
    
    async def test_checklist_generation(self):
        """Test AI checklist generation"""
        try:
            checklist_data = {
                "prompt": "Family vacation to beach for 3 days"
            }
            
            response = await self.client.post("/api/checklist/generate", json=checklist_data)
            passed = response.status_code == 200
            
            if passed:
                checklist = response.json()
                if isinstance(checklist, list):
                    item_count = len(checklist)
                    details = f"Generated checklist with {item_count} items"
                else:
                    categories = list(checklist.get("checklist", {}).keys()) if isinstance(checklist.get("checklist"), dict) else []
                    item_count = sum(len(items) for items in checklist.get("checklist", {}).values()) if isinstance(checklist.get("checklist"), dict) else 0
                    details = f"Generated checklist with {len(categories)} categories, {item_count} items"
            else:
                details = f"Status: {response.status_code}, Error: {response.text}"
                
            self.add_result("AI Checklist Generation", passed, details)
            return passed
            
        except Exception as e:
            self.add_result("AI Checklist Generation", False, f"Exception: {str(e)}")
            return False
    
    async def test_scenario_execution(self):
        """Test agent scenario execution"""
        if not hasattr(self, 'family_id'):
            self.add_result("Scenario Execution Test", False, "No family_id available")
            return False
            
        try:
            scenario_data = {
                "name": "Test Pickup Coordination Scenario",
                "description": "Testing pickup coordination for Charlie Test at soccer practice",
                "scenario_type": "single_cancellation",
                "complexity": "moderate",
                "family_id": self.family_id,
                "context": {
                    "child_name": "Charlie Test",
                    "activity": "Soccer Practice",
                    "pickup_time": "17:00",
                    "location": "Community Center"
                }
            }
            
            response = await self.client.post(f"/api/scenarios/{self.family_id}/run", json=scenario_data)
            passed = response.status_code == 200
            
            if passed:
                scenario_result = response.json()
                recommended_parent = scenario_result.get("recommendation", {}).get("assigned_parent")
                confidence = scenario_result.get("recommendation", {}).get("confidence_score", 0)
                details = f"Scenario recommended: {recommended_parent} (confidence: {confidence:.2f})"
            else:
                details = f"Status: {response.status_code}, Error: {response.text}"
                
            self.add_result("Agent Scenario Execution", passed, details)
            return passed
            
        except Exception as e:
            self.add_result("Agent Scenario Execution", False, f"Exception: {str(e)}")
            return False
    
    async def test_calendar_integration(self):
        """Test calendar integration endpoints"""
        try:
            response = await self.client.get("/api/calendar/events/today")
            passed = response.status_code == 200
            
            if passed:
                events = response.json()
                event_count = len(events)
                details = f"Retrieved {event_count} calendar events"
            else:
                details = f"Status: {response.status_code}, Error: {response.text}"
                
            self.add_result("Calendar Integration", passed, details)
            return passed
            
        except Exception as e:
            self.add_result("Calendar Integration", False, f"Exception: {str(e)}")
            return False
    
    async def run_all_tests(self):
        """Execute all integration tests"""
        logger.info("🧪 Starting Comprehensive Integration Testing")
        logger.info("=" * 60)
        
        test_methods = [
            self.test_health_check,
            self.test_family_setup,
            self.test_family_events,
            self.test_coordination_suggestion,
            self.test_task_assignment,
            self.test_checklist_generation,
            self.test_scenario_execution,
            self.test_calendar_integration
        ]
        
        passed_tests = 0
        total_tests = len(test_methods)
        
        for test_method in test_methods:
            if await test_method():
                passed_tests += 1
        
        logger.info("=" * 60)
        logger.info(f"🏁 Integration Testing Complete: {passed_tests}/{total_tests} tests passed")
        
        if passed_tests == total_tests:
            logger.info("🎉 All integration tests passed!")
        else:
            logger.warning(f"⚠️  {total_tests - passed_tests} tests failed")
        
        return self.test_results

async def main():
    """Main test execution"""
    try:
        async with IntegrationTester() as tester:
            results = await tester.run_all_tests()
            
            # Save results to file
            with open("integration_test_results.json", "w") as f:
                json.dump(results, f, indent=2)
            
            # Exit with appropriate code
            failed_tests = sum(1 for result in results if not result["passed"])
            sys.exit(0 if failed_tests == 0 else 1)
            
    except KeyboardInterrupt:
        logger.info("🛑 Testing interrupted by user")
        sys.exit(1)
    except Exception as e:
        logger.error(f"💥 Testing failed with exception: {str(e)}")
        sys.exit(1)

if __name__ == "__main__":
    asyncio.run(main())