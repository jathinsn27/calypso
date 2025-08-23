#!/usr/bin/env python3
"""
Enhanced Agent Scenario Testing for Calypso + FamilyFlow Integration
Tests complex multi-agent coordination scenarios and family patterns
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

class AgentScenarioTester:
    def __init__(self, base_url: str = "http://127.0.0.1:8000"):
        self.base_url = base_url
        self.client = None
        self.test_results = []
        self.test_families = []
        
    async def __aenter__(self):
        self.client = httpx.AsyncClient(base_url=self.base_url, timeout=60.0)
        return self
    
    async def __aexit__(self, exc_type, exc_val, exc_tb):
        if self.client:
            await self.client.aclose()
    
    def add_result(self, scenario_name: str, passed: bool, details: str = "", metrics: Dict = None):
        """Record scenario test result"""
        result = {
            "scenario": scenario_name,
            "passed": passed,
            "details": details,
            "metrics": metrics or {},
            "timestamp": datetime.now().isoformat()
        }
        self.test_results.append(result)
        
        status = "✅ PASS" if passed else "❌ FAIL"
        logger.info(f"{status}: {scenario_name}")
        if details:
            logger.info(f"  📝 {details}")
        if metrics:
            logger.info(f"  📊 Metrics: {json.dumps(metrics, indent=2)}")
    
    async def create_test_family(self, family_config: Dict) -> str:
        """Create a test family and return its ID"""
        try:
            response = await self.client.post("/api/family/setup", json=family_config)
            if response.status_code == 200:
                family_data = response.json()
                family_id = family_data.get("family_id")
                self.test_families.append(family_id)
                return family_id
            else:
                logger.error(f"Failed to create test family: {response.text}")
                return None
        except Exception as e:
            logger.error(f"Exception creating test family: {str(e)}")
            return None
    
    async def test_single_child_coordination(self):
        """Test basic single child pickup coordination"""
        family_config = {
            "family_name": "Single Child Test Family",
            "parents": [
                {
                    "name": "Parent A",
                    "work_schedule": "9-5_weekdays",
                    "pickup_preference": "after_work",
                    "work_location": "Downtown Office"
                },
                {
                    "name": "Parent B",
                    "work_schedule": "flexible",
                    "pickup_preference": "anytime",
                    "work_location": "Home Office"
                }
            ],
            "children": [
                {"name": "Child 1", "age": 8}
            ]
        }
        
        family_id = await self.create_test_family(family_config)
        if not family_id:
            self.add_result("Single Child Coordination", False, "Failed to create test family")
            return False
        
        try:
            # Test coordination suggestion
            scenario_data = {
                "request_id": "single-child-001",
                "family_id": family_id,
                "scenario_type": "pickup_coordination",
                "scenario_details": {
                    "child_name": "Child 1",
                    "activity": "Soccer Practice",
                    "pickup_time": "16:00",
                    "location": "Community Center"
                },
                "current_family_status": {
                    "available_parents": ["Parent A", "Parent B"]
                }
            }
            
            response = await self.client.post("/api/ai/coordination/suggest", json=scenario_data)
            passed = response.status_code == 200
            
            if passed:
                suggestion = response.json()
                confidence = suggestion.get("confidence_score", 0)
                reasoning = suggestion.get("reasoning", "")
                metrics = {
                    "confidence_score": confidence,
                    "reasoning_length": len(reasoning),
                    "response_time_ms": response.elapsed.total_seconds() * 1000
                }
                details = f"AI coordination successful (confidence: {confidence:.2f})"
            else:
                details = f"API Error: {response.status_code}"
                metrics = {}
            
            self.add_result("Single Child Coordination", passed, details, metrics)
            return passed
            
        except Exception as e:
            self.add_result("Single Child Coordination", False, f"Exception: {str(e)}")
            return False
    
    async def test_multi_child_conflict_resolution(self):
        """Test coordination with multiple children and schedule conflicts"""
        family_config = {
            "family_name": "Multi Child Conflict Family",
            "parents": [
                {
                    "name": "Busy Parent",
                    "work_schedule": "9-5_weekdays",
                    "pickup_preference": "limited",
                    "work_location": "Far Office"
                },
                {
                    "name": "Flexible Parent",
                    "work_schedule": "flexible",
                    "pickup_preference": "anytime",
                    "work_location": "Home Office"
                }
            ],
            "children": [
                {"name": "Child A", "age": 7},
                {"name": "Child B", "age": 10},
                {"name": "Child C", "age": 12}
            ]
        }
        
        family_id = await self.create_test_family(family_config)
        if not family_id:
            self.add_result("Multi Child Conflict Resolution", False, "Failed to create test family")
            return False
        
        try:
            # Run complex multi-child scenario
            scenario_data = {
                "name": "Multi Child Conflict Scenario",
                "description": "Three children need pickup at overlapping times",
                "scenario_type": "multi_child",
                "complexity": "complex",
                "family_id": family_id,
                "context": {
                    "conflicts": [
                        {
                            "child_name": "Child A",
                            "activity": "Piano Lesson",
                            "pickup_time": "15:30",
                            "location": "Music School"
                        },
                        {
                            "child_name": "Child B", 
                            "activity": "Soccer Practice",
                            "pickup_time": "16:00",
                            "location": "Sports Complex"
                        },
                        {
                            "child_name": "Child C",
                            "activity": "Art Class",
                            "pickup_time": "15:45",
                            "location": "Community Center"
                        }
                    ]
                }
            }
            
            response = await self.client.post(f"/api/scenarios/{family_id}/run", json=scenario_data)
            passed = response.status_code == 200
            
            if passed:
                result = response.json()
                execution_time = result.get("execution_time_seconds", 0)
                agents_used = len(result.get("agent_results", []))
                final_score = result.get("final_score", 0)
                
                metrics = {
                    "execution_time_seconds": execution_time,
                    "agents_involved": agents_used,
                    "coordination_score": final_score,
                    "api_response_time_ms": response.elapsed.total_seconds() * 1000
                }
                details = f"Multi-child scenario resolved (score: {final_score}, agents: {agents_used})"
            else:
                details = f"API Error: {response.status_code} - {response.text}"
                metrics = {}
            
            self.add_result("Multi Child Conflict Resolution", passed, details, metrics)
            return passed
            
        except Exception as e:
            self.add_result("Multi Child Conflict Resolution", False, f"Exception: {str(e)}")
            return False
    
    async def test_emergency_coordination(self):
        """Test emergency scenario handling"""
        family_config = {
            "family_name": "Emergency Test Family",
            "parents": [
                {
                    "name": "Primary Parent",
                    "work_schedule": "shift_work",
                    "pickup_preference": "emergency_only",
                    "work_location": "Hospital"
                },
                {
                    "name": "Backup Parent",
                    "work_schedule": "flexible",
                    "pickup_preference": "anytime",
                    "work_location": "Remote Work"
                }
            ],
            "children": [
                {"name": "Emergency Child", "age": 9}
            ]
        }
        
        family_id = await self.create_test_family(family_config)
        if not family_id:
            self.add_result("Emergency Coordination", False, "Failed to create test family")
            return False
        
        try:
            scenario_data = {
                "name": "Emergency Pickup Scenario",
                "description": "Urgent pickup needed due to unexpected school closure",
                "scenario_type": "emergency_response",
                "complexity": "expert",
                "family_id": family_id,
                "context": {
                    "emergency_type": "school_closure",
                    "child_name": "Emergency Child",
                    "pickup_deadline": "14:00",
                    "location": "School",
                    "urgency": "high",
                    "available_time_window": 30
                }
            }
            
            response = await self.client.post(f"/api/scenarios/{family_id}/run", json=scenario_data)
            passed = response.status_code == 200
            
            if passed:
                result = response.json()
                response_speed = result.get("execution_time_seconds", 0)
                emergency_score = result.get("final_score", 0)
                
                # Emergency scenarios should resolve quickly
                speed_acceptable = response_speed < 5.0
                score_acceptable = emergency_score > 7.0
                
                metrics = {
                    "response_time_seconds": response_speed,
                    "emergency_score": emergency_score,
                    "speed_acceptable": speed_acceptable,
                    "score_acceptable": score_acceptable
                }
                details = f"Emergency handled (time: {response_speed:.2f}s, score: {emergency_score:.1f})"
                passed = passed and speed_acceptable and score_acceptable
            else:
                details = f"API Error: {response.status_code}"
                metrics = {}
            
            self.add_result("Emergency Coordination", passed, details, metrics)
            return passed
            
        except Exception as e:
            self.add_result("Emergency Coordination", False, f"Exception: {str(e)}")
            return False
    
    async def test_progressive_scenario_learning(self):
        """Test progressive scenario system and learning capabilities"""
        family_config = {
            "family_name": "Learning Test Family",
            "parents": [
                {
                    "name": "Learning Parent A",
                    "work_schedule": "custom",
                    "pickup_preference": "after_work",
                    "work_location": "Variable Location"
                },
                {
                    "name": "Learning Parent B", 
                    "work_schedule": "work_from_home",
                    "pickup_preference": "limited",
                    "work_location": "Home Office"
                }
            ],
            "children": [
                {"name": "Learning Child", "age": 11}
            ]
        }
        
        family_id = await self.create_test_family(family_config)
        if not family_id:
            self.add_result("Progressive Learning", False, "Failed to create test family")
            return False
        
        try:
            # Test available scenario templates first
            templates_response = await self.client.get("/api/scenarios/templates")
            
            if templates_response.status_code != 200:
                self.add_result("Progressive Learning", False, f"Failed to get scenario templates: {templates_response.text}")
                return False
            
            templates = templates_response.json()
            
            # Create a scenario using template
            if templates:
                template_id = templates[0].get("id", "default-template")
                instantiate_response = await self.client.post(f"/api/scenarios/templates/{template_id}/instantiate", json={
                    "family_id": family_id,
                    "complexity": "moderate"
                })
                
                passed = instantiate_response.status_code == 200
                
                if passed:
                    instance_data = instantiate_response.json()
                    scenario_id = instance_data.get("scenario_id", "test-scenario")
                    
                    metrics = {
                        "scenario_id": scenario_id,
                        "template_used": template_id,
                        "templates_available": len(templates)
                    }
                    details = f"Progressive scenario instantiated (template: {template_id})"
                else:
                    details = f"Failed to instantiate scenario: {instantiate_response.text}"
                    metrics = {}
            else:
                details = "No scenario templates available"
                passed = False
                metrics = {}
            
            self.add_result("Progressive Learning", passed, details, metrics)
            return passed
            
        except Exception as e:
            self.add_result("Progressive Learning", False, f"Exception: {str(e)}")
            return False
    
    async def test_family_pattern_analysis(self):
        """Test AI family pattern learning and optimization"""
        if not self.test_families:
            self.add_result("Family Pattern Analysis", False, "No test families available")
            return False
        
        family_id = self.test_families[0]  # Use first test family
        
        try:
            # Get family insights 
            insights_response = await self.client.get(f"/api/ai/insights/{family_id}")
            
            if insights_response.status_code != 200:
                self.add_result("Family Pattern Analysis", False, f"Failed to get insights: {insights_response.text}")
                return False
            
            insights = insights_response.json()
            
            # Test pattern learning
            learn_response = await self.client.post(f"/api/ai/learn/family-patterns?family_id={family_id}", json={
                "learning_focus": "coordination_optimization"
            })
            
            passed = learn_response.status_code == 200
            
            if passed:
                learning_result = learn_response.json()
                patterns_identified = len(learning_result.get("patterns", []))
                optimization_suggestions = len(learning_result.get("optimizations", []))
                
                metrics = {
                    "insights_available": bool(insights),
                    "patterns_identified": patterns_identified,
                    "optimization_suggestions": optimization_suggestions,
                    "learning_confidence": learning_result.get("confidence_score", 0)
                }
                details = f"Patterns identified: {patterns_identified}, suggestions: {optimization_suggestions}"
            else:
                details = f"Pattern learning failed: {learn_response.text}"
                metrics = {}
            
            self.add_result("Family Pattern Analysis", passed, details, metrics)
            return passed
            
        except Exception as e:
            self.add_result("Family Pattern Analysis", False, f"Exception: {str(e)}")
            return False
    
    async def run_all_scenario_tests(self):
        """Execute all agent scenario tests"""
        logger.info("🧪 Starting Enhanced Agent Scenario Testing")
        logger.info("=" * 70)
        
        test_methods = [
            self.test_single_child_coordination,
            self.test_multi_child_conflict_resolution,
            self.test_emergency_coordination,
            self.test_progressive_scenario_learning,
            self.test_family_pattern_analysis
        ]
        
        passed_scenarios = 0
        total_scenarios = len(test_methods)
        
        for test_method in test_methods:
            if await test_method():
                passed_scenarios += 1
        
        logger.info("=" * 70)
        logger.info(f"🏁 Agent Scenario Testing Complete: {passed_scenarios}/{total_scenarios} scenarios passed")
        
        if passed_scenarios == total_scenarios:
            logger.info("🎉 All agent scenario tests passed!")
        else:
            logger.warning(f"⚠️  {total_scenarios - passed_scenarios} scenarios failed")
        
        # Calculate overall metrics
        confidence_scores = [r.get("metrics", {}).get("confidence_score", 0) for r in self.test_results if r.get("metrics", {}).get("confidence_score", 0) > 0]
        total_confidence = sum(confidence_scores)
        avg_confidence = total_confidence / len(confidence_scores) if confidence_scores else 0
        
        response_times = [r.get("metrics", {}).get("response_time_seconds", 0) for r in self.test_results if r.get("metrics", {}).get("response_time_seconds", 0) > 0]
        total_response_time = sum(response_times)
        avg_response_time = total_response_time / len(response_times) if response_times else 0
        
        overall_metrics = {
            "scenarios_passed": passed_scenarios,
            "total_scenarios": total_scenarios,
            "pass_rate": passed_scenarios / total_scenarios,
            "average_confidence": avg_confidence,
            "average_response_time": avg_response_time,
            "families_tested": len(self.test_families)
        }
        
        logger.info("📊 Overall Agent Performance Metrics:")
        logger.info(f"   Pass Rate: {overall_metrics['pass_rate']:.2%}")
        logger.info(f"   Avg Confidence: {overall_metrics['average_confidence']:.2f}")
        logger.info(f"   Avg Response Time: {overall_metrics['average_response_time']:.2f}s")
        logger.info(f"   Families Tested: {overall_metrics['families_tested']}")
        
        return self.test_results, overall_metrics

async def main():
    """Main scenario testing execution"""
    try:
        async with AgentScenarioTester() as tester:
            results, metrics = await tester.run_all_scenario_tests()
            
            # Save detailed results
            output = {
                "test_results": results,
                "overall_metrics": metrics,
                "test_timestamp": datetime.now().isoformat()
            }
            
            with open("agent_scenario_test_results.json", "w") as f:
                json.dump(output, f, indent=2)
            
            # Exit with appropriate code
            failed_scenarios = sum(1 for result in results if not result["passed"])
            sys.exit(0 if failed_scenarios == 0 else 1)
            
    except KeyboardInterrupt:
        logger.info("🛑 Scenario testing interrupted by user")
        sys.exit(1)
    except Exception as e:
        logger.error(f"💥 Scenario testing failed with exception: {str(e)}")
        sys.exit(1)

if __name__ == "__main__":
    asyncio.run(main())