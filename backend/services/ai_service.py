"""
Enhanced AI Service

Integrates Gemini AI with agent-based task assignment and family coordination intelligence.
"""

import json
import asyncio
from typing import Dict, List, Optional, Any, Tuple
from datetime import datetime, timedelta
import logging

import google.generativeai as genai
from config_integrated import config
from models.family import Family, Parent, Child, Activity
from models.coordination import CoordinationRequest, CoordinationPriority

logger = logging.getLogger(__name__)


class AIService:
    """
    Enhanced AI service that combines Gemini AI with agent-based reasoning
    for intelligent family coordination and task assignment.
    """
    
    def __init__(self):
        if not config.GEMINI_API_KEY:
            raise ValueError("GEMINI_API_KEY is required for AI service")
        
        genai.configure(api_key=config.GEMINI_API_KEY)
        self.model = genai.GenerativeModel('gemini-pro')
        
        # Family-specific AI models and patterns
        self.family_models: Dict[str, Dict[str, Any]] = {}
        self.coordination_patterns: Dict[str, List[Dict[str, Any]]] = {}
        
        logger.info("AI Service initialized with Gemini Pro")
    
    async def assign_task_with_agents(
        self,
        family: Family,
        prompt: str,
        current_date: datetime,
        family_calendars: List[Dict[str, Any]],
        context: Dict[str, Any] = None
    ) -> Dict[str, Any]:
        """
        Enhanced task assignment using agent-based reasoning with Gemini AI.
        
        This combines the sophisticated reasoning of the agent system
        with the natural language capabilities of Gemini AI.
        """
        
        context = context or {}
        
        try:
            # Step 1: Analyze family patterns and preferences
            family_context = await self._analyze_family_context(family)
            
            # Step 2: Process calendar data for availability analysis
            availability_analysis = await self._analyze_family_availability(
                family, family_calendars, current_date
            )
            
            # Step 3: Apply agent-based reasoning
            agent_recommendations = await self._get_agent_recommendations(
                family, prompt, current_date, availability_analysis, context
            )
            
            # Step 4: Generate enhanced prompt for Gemini
            enhanced_prompt = await self._create_enhanced_prompt(
                prompt, family, family_context, availability_analysis, 
                agent_recommendations, current_date, context
            )
            
            # Step 5: Get Gemini AI response
            ai_response = await self._query_gemini_with_retry(enhanced_prompt)
            
            # Step 6: Parse and validate response
            parsed_response = await self._parse_ai_response(ai_response, family)
            
            # Step 7: Apply post-processing with agent logic
            final_response = await self._post_process_with_agents(
                parsed_response, family, agent_recommendations, context
            )
            
            # Step 8: Learn from the assignment for future improvement
            await self._learn_from_assignment(family, prompt, final_response, context)
            
            return final_response
            
        except Exception as e:
            logger.error(f"Enhanced task assignment failed: {str(e)}")
            # Fallback to basic assignment
            return await self._fallback_assignment(family, prompt, current_date, context)
    
    async def _analyze_family_context(self, family: Family) -> Dict[str, Any]:
        """Analyze family patterns, preferences, and historical data."""
        
        family_id = family.family_id
        
        # Get or create family model
        if family_id not in self.family_models:
            self.family_models[family_id] = {
                "preferences": family.preferences,
                "parent_performance": {},
                "coordination_history": [],
                "success_patterns": [],
                "challenge_areas": []
            }
        
        family_model = self.family_models[family_id]
        
        # Analyze parent availability patterns
        parent_analysis = {}
        for parent in family.parents:
            parent_analysis[parent.name] = {
                "availability_score": parent.availability_score,
                "work_flexibility": self._assess_work_flexibility(parent),
                "recent_performance": family_model["parent_performance"].get(parent.name, {}),
                "preferred_days": self._get_preferred_days(parent),
                "stress_indicators": self._assess_parent_stress(parent, family_model)
            }
        
        return {
            "family_dynamics": self._assess_family_dynamics(family),
            "parent_analysis": parent_analysis,
            "coordination_efficiency": self._calculate_coordination_efficiency(family_id),
            "learning_insights": family_model.get("success_patterns", []),
            "adaptation_needs": self._identify_adaptation_needs(family, family_model)
        }
    
    async def _analyze_family_availability(
        self,
        family: Family,
        calendars: List[Dict[str, Any]],
        current_date: datetime
    ) -> Dict[str, Any]:
        """Analyze family member availability from calendar data."""
        
        availability = {}
        
        for calendar in calendars:
            owner = calendar.get('owner')
            events = calendar.get('events', [])
            
            # Analyze availability patterns
            availability[owner] = {
                "current_load": len(events),
                "upcoming_conflicts": self._detect_upcoming_conflicts(events, current_date),
                "free_windows": self._identify_free_windows(events, current_date),
                "stress_level": self._calculate_stress_level(events),
                "flexibility_score": self._calculate_flexibility_score(events, current_date)
            }
        
        return {
            "individual_availability": availability,
            "family_wide_conflicts": self._detect_family_conflicts(calendars),
            "optimal_coordination_windows": self._find_optimal_windows(availability),
            "resource_constraints": self._identify_resource_constraints(family, availability)
        }
    
    async def _get_agent_recommendations(
        self,
        family: Family,
        prompt: str,
        current_date: datetime,
        availability: Dict[str, Any],
        context: Dict[str, Any]
    ) -> Dict[str, Any]:
        """Get recommendations using agent-based reasoning logic."""
        
        recommendations = {
            "primary_recommendation": None,
            "alternatives": [],
            "reasoning_chain": [],
            "confidence_factors": [],
            "risk_assessment": {}
        }
        
        # Agent 1: Parent Capability Agent
        parent_agent_rec = await self._parent_capability_agent(
            family, prompt, availability, context
        )
        recommendations["reasoning_chain"].append({
            "agent": "parent_capability",
            "recommendation": parent_agent_rec
        })
        
        # Agent 2: Schedule Optimization Agent
        schedule_agent_rec = await self._schedule_optimization_agent(
            family, current_date, availability, context
        )
        recommendations["reasoning_chain"].append({
            "agent": "schedule_optimization", 
            "recommendation": schedule_agent_rec
        })
        
        # Agent 3: Family Harmony Agent
        harmony_agent_rec = await self._family_harmony_agent(
            family, prompt, context
        )
        recommendations["reasoning_chain"].append({
            "agent": "family_harmony",
            "recommendation": harmony_agent_rec
        })
        
        # Agent 4: Risk Assessment Agent
        risk_agent_rec = await self._risk_assessment_agent(
            family, prompt, availability, context
        )
        recommendations["risk_assessment"] = risk_agent_rec
        
        # Synthesize agent recommendations
        recommendations["primary_recommendation"] = await self._synthesize_agent_recommendations(
            [parent_agent_rec, schedule_agent_rec, harmony_agent_rec]
        )
        
        return recommendations
    
    async def _parent_capability_agent(
        self,
        family: Family,
        prompt: str,
        availability: Dict[str, Any],
        context: Dict[str, Any]
    ) -> Dict[str, Any]:
        """Agent focused on parent capabilities and constraints."""
        
        capability_scores = {}
        
        for parent in family.parents:
            score = 0.0
            factors = []
            
            # Base availability
            score += parent.availability_score
            factors.append(f"Base availability: {parent.availability_score}/10")
            
            # Current calendar load
            if parent.name in availability.get("individual_availability", {}):
                parent_avail = availability["individual_availability"][parent.name]
                load_factor = max(0, 5 - parent_avail["current_load"] / 2)
                score += load_factor
                factors.append(f"Calendar load factor: +{load_factor:.1f}")
            
            # Work flexibility
            if parent.work_schedule.value in ["flexible", "work_from_home"]:
                score += 2.0
                factors.append("Flexible work schedule: +2.0")
            
            # Recent stress indicators
            stress_level = availability["individual_availability"].get(parent.name, {}).get("stress_level", 0)
            stress_penalty = stress_level * -1.0
            score += stress_penalty
            factors.append(f"Stress level penalty: {stress_penalty:.1f}")
            
            capability_scores[parent.name] = {
                "score": score,
                "factors": factors,
                "recommendation": "suitable" if score >= 6.0 else "marginal" if score >= 4.0 else "not_recommended"
            }
        
        # Select best parent
        best_parent = max(capability_scores.items(), key=lambda x: x[1]["score"])
        
        return {
            "recommended_parent": best_parent[0],
            "confidence": min(1.0, best_parent[1]["score"] / 10.0),
            "reasoning": f"Selected based on capability analysis: {', '.join(best_parent[1]['factors'])}",
            "all_scores": capability_scores
        }
    
    async def _schedule_optimization_agent(
        self,
        family: Family,
        current_date: datetime,
        availability: Dict[str, Any],
        context: Dict[str, Any]
    ) -> Dict[str, Any]:
        """Agent focused on schedule optimization and timing."""
        
        optimization_scores = {}
        
        for parent in family.parents:
            if parent.name not in availability.get("individual_availability", {}):
                continue
            
            parent_avail = availability["individual_availability"][parent.name]
            
            score = 5.0  # Base score
            factors = []
            
            # Free windows optimization
            free_windows = parent_avail.get("free_windows", [])
            if len(free_windows) > 2:
                score += 2.0
                factors.append(f"Multiple free windows: +2.0")
            
            # Flexibility score
            flexibility = parent_avail.get("flexibility_score", 0)
            score += flexibility
            factors.append(f"Schedule flexibility: +{flexibility:.1f}")
            
            # Conflict avoidance
            conflicts = parent_avail.get("upcoming_conflicts", 0)
            conflict_penalty = conflicts * -0.5
            score += conflict_penalty
            factors.append(f"Conflict penalty: {conflict_penalty:.1f}")
            
            optimization_scores[parent.name] = {
                "score": score,
                "factors": factors,
                "optimal_time_windows": free_windows[:3]  # Top 3 windows
            }
        
        # Select optimal parent
        if optimization_scores:
            best_parent = max(optimization_scores.items(), key=lambda x: x[1]["score"])
            
            return {
                "recommended_parent": best_parent[0],
                "confidence": min(1.0, best_parent[1]["score"] / 10.0),
                "reasoning": f"Optimal scheduling: {', '.join(best_parent[1]['factors'])}",
                "suggested_timing": best_parent[1]["optimal_time_windows"],
                "all_scores": optimization_scores
            }
        
        return {"recommended_parent": None, "confidence": 0.0, "reasoning": "No scheduling data available"}
    
    async def _family_harmony_agent(
        self,
        family: Family,
        prompt: str,
        context: Dict[str, Any]
    ) -> Dict[str, Any]:
        """Agent focused on family harmony and relationship dynamics."""
        
        harmony_scores = {}
        
        # Get family model for historical patterns
        family_model = self.family_models.get(family.family_id, {})
        parent_performance = family_model.get("parent_performance", {})
        
        for parent in family.parents:
            score = 7.0  # Base harmony score
            factors = []
            
            # Recent workload balance
            recent_assignments = parent_performance.get(parent.name, {}).get("recent_assignments", 0)
            if recent_assignments > 5:  # Overloaded
                score -= 2.0
                factors.append("Recent overload: -2.0")
            elif recent_assignments == 0:  # Underutilized
                score += 1.0
                factors.append("Balanced workload: +1.0")
            
            # Parent satisfaction indicators
            satisfaction = parent_performance.get(parent.name, {}).get("satisfaction_score", 0.8)
            satisfaction_bonus = (satisfaction - 0.5) * 2.0
            score += satisfaction_bonus
            factors.append(f"Satisfaction bonus: {satisfaction_bonus:.1f}")
            
            # Child preferences
            child_preferences = sum(1 for child in family.children 
                                  if child.preferred_pickup_parent == parent.name)
            if child_preferences > 0:
                score += child_preferences * 0.5
                factors.append(f"Child preference bonus: +{child_preferences * 0.5:.1f}")
            
            harmony_scores[parent.name] = {
                "score": score,
                "factors": factors
            }
        
        # Select harmony-optimal parent
        best_parent = max(harmony_scores.items(), key=lambda x: x[1]["score"])
        
        return {
            "recommended_parent": best_parent[0],
            "confidence": min(1.0, best_parent[1]["score"] / 10.0),
            "reasoning": f"Family harmony optimization: {', '.join(best_parent[1]['factors'])}",
            "harmony_impact": self._assess_harmony_impact(best_parent[0], family),
            "all_scores": harmony_scores
        }
    
    async def _risk_assessment_agent(
        self,
        family: Family,
        prompt: str,
        availability: Dict[str, Any],
        context: Dict[str, Any]
    ) -> Dict[str, Any]:
        """Agent focused on risk assessment and contingency planning."""
        
        risks = {
            "high_risk_factors": [],
            "medium_risk_factors": [],
            "low_risk_factors": [],
            "mitigation_strategies": [],
            "backup_options": []
        }
        
        # Assess availability risks
        for parent in family.parents:
            if parent.name in availability.get("individual_availability", {}):
                parent_avail = availability["individual_availability"][parent.name]
                
                # High stress level
                if parent_avail.get("stress_level", 0) > 0.7:
                    risks["high_risk_factors"].append(
                        f"{parent.name} showing high stress indicators"
                    )
                
                # Schedule conflicts
                conflicts = parent_avail.get("upcoming_conflicts", 0)
                if conflicts > 2:
                    risks["medium_risk_factors"].append(
                        f"{parent.name} has {conflicts} upcoming conflicts"
                    )
                
                # Low flexibility
                if parent_avail.get("flexibility_score", 0) < 0.3:
                    risks["medium_risk_factors"].append(
                        f"{parent.name} has limited schedule flexibility"
                    )
        
        # Assess family-level risks
        if len(family.parents) == 1:
            risks["high_risk_factors"].append("Single parent family - no backup coverage")
        
        # Generate mitigation strategies
        if risks["high_risk_factors"]:
            risks["mitigation_strategies"].extend([
                "Consider external backup arrangements",
                "Plan buffer time for unexpected delays",
                "Prepare alternative transportation options"
            ])
        
        # Identify backup options
        for parent in family.parents:
            if parent.availability_score >= 6:
                risks["backup_options"].append({
                    "parent": parent.name,
                    "availability": parent.availability_score,
                    "reliability": "high" if parent.availability_score >= 8 else "medium"
                })
        
        return risks
    
    async def _synthesize_agent_recommendations(
        self,
        agent_recommendations: List[Dict[str, Any]]
    ) -> Dict[str, Any]:
        """Synthesize recommendations from multiple agents."""
        
        # Collect all recommendations
        parent_scores = {}
        total_confidence = 0.0
        reasoning_parts = []
        
        for agent_rec in agent_recommendations:
            recommended_parent = agent_rec.get("recommended_parent")
            confidence = agent_rec.get("confidence", 0.0)
            reasoning = agent_rec.get("reasoning", "")
            
            if recommended_parent:
                if recommended_parent not in parent_scores:
                    parent_scores[recommended_parent] = []
                
                parent_scores[recommended_parent].append({
                    "confidence": confidence,
                    "reasoning": reasoning
                })
                
                total_confidence += confidence
                reasoning_parts.append(reasoning)
        
        # Find consensus recommendation
        best_parent = None
        best_score = 0.0
        
        for parent, scores in parent_scores.items():
            # Calculate weighted average confidence
            avg_confidence = sum(s["confidence"] for s in scores) / len(scores)
            
            # Bonus for consensus (multiple agents recommending same parent)
            consensus_bonus = (len(scores) - 1) * 0.1
            final_score = avg_confidence + consensus_bonus
            
            if final_score > best_score:
                best_score = final_score
                best_parent = parent
        
        return {
            "recommended_parent": best_parent,
            "confidence": min(1.0, best_score),
            "consensus_level": len(parent_scores.get(best_parent, [])) if best_parent else 0,
            "synthesized_reasoning": " | ".join(reasoning_parts[:3])  # Top 3 reasons
        }
    
    async def _create_enhanced_prompt(
        self,
        original_prompt: str,
        family: Family,
        family_context: Dict[str, Any],
        availability: Dict[str, Any],
        agent_recommendations: Dict[str, Any],
        current_date: datetime,
        context: Dict[str, Any]
    ) -> str:
        """Create enhanced prompt combining all intelligence sources."""
        
        # Build comprehensive context
        family_info = f"""
FAMILY PROFILE:
- Family: {family.family_name}
- Parents: {[p.name for p in family.parents]}
- Children: {[f"{c.name} (age {c.age})" for c in family.children]}
- Total Activities: {sum(len(c.activities) for c in family.children)}

PARENT CAPABILITIES:
{json.dumps(family_context.get("parent_analysis", {}), indent=2)}

CURRENT AVAILABILITY:
{json.dumps(availability.get("individual_availability", {}), indent=2)}

AGENT RECOMMENDATIONS:
- Primary: {agent_recommendations.get("primary_recommendation", {}).get("recommended_parent", "None")}
- Confidence: {agent_recommendations.get("primary_recommendation", {}).get("confidence", 0.0):.2f}
- Reasoning: {agent_recommendations.get("primary_recommendation", {}).get("synthesized_reasoning", "")}

RISK ASSESSMENT:
{json.dumps(agent_recommendations.get("risk_assessment", {}), indent=2)}
"""
        
        enhanced_prompt = f"""You are an advanced family coordination AI agent with deep understanding of family dynamics, scheduling optimization, and intelligent task assignment.

CURRENT REQUEST: "{original_prompt}"
CURRENT DATE/TIME: {current_date.isoformat()}

{family_info}

As an intelligent family coordination system, you must:

1. ANALYZE the request in context of family patterns and agent recommendations
2. CONSIDER the multi-agent analysis that has been performed
3. VALIDATE the agent recommendations against the specific request
4. OPTIMIZE for both efficiency and family harmony
5. PROVIDE fallback options and risk mitigation

Your response must be a JSON object with this exact structure:
{{
    "assignedPerson": "Family member name",
    "taskTitle": "Specific, actionable task description",
    "startTime": "YYYY-MM-DDTHH:MM:SS",
    "endTime": "YYYY-MM-DDTHH:MM:SS",
    "reasoning": "Comprehensive explanation combining agent insights",
    "confidence_score": 0.95,
    "alternatives": [
        {{
            "person": "Alternative family member",
            "score": 0.75,
            "reason": "Why this is an alternative option"
        }}
    ],
    "risk_factors": ["List of identified risks"],
    "mitigation_strategies": ["How to address potential issues"],
    "optimization_notes": "How this assignment optimizes family coordination"
}}

Consider all available intelligence sources and provide the most comprehensive, family-optimized solution."""
        
        return enhanced_prompt
    
    async def _query_gemini_with_retry(self, prompt: str, max_retries: int = 3) -> str:
        """Query Gemini AI with retry logic."""
        
        for attempt in range(max_retries):
            try:
                response = await asyncio.create_task(
                    self._async_generate_content(prompt)
                )
                return response.text.strip()
                
            except Exception as e:
                logger.warning(f"Gemini query attempt {attempt + 1} failed: {str(e)}")
                if attempt == max_retries - 1:
                    raise
                
                await asyncio.sleep(2 ** attempt)  # Exponential backoff
        
        raise Exception("All Gemini query attempts failed")
    
    async def _async_generate_content(self, prompt: str):
        """Async wrapper for Gemini content generation."""
        return await asyncio.get_event_loop().run_in_executor(
            None, 
            lambda: self.model.generate_content(
                prompt,
                generation_config=genai.types.GenerationConfig(
                    temperature=config.AGENT_TEMPERATURE,
                    candidate_count=1,
                    max_output_tokens=1000,
                    top_p=0.8,
                    top_k=40,
                )
            )
        )
    
    async def _parse_ai_response(self, ai_response: str, family: Family) -> Dict[str, Any]:
        """Parse and validate AI response."""
        
        try:
            # Clean up response text
            response_text = ai_response.replace('```json', '').replace('```', '').strip()
            
            # Parse JSON
            result = json.loads(response_text)
            
            # Validate required fields
            required_fields = [
                'assignedPerson', 'taskTitle', 'startTime', 'endTime', 'reasoning'
            ]
            
            for field in required_fields:
                if field not in result:
                    raise ValueError(f"Missing required field: {field}")
            
            # Validate assigned person is a family member
            family_member_names = [p.name for p in family.parents] + [c.name for c in family.children]
            if result['assignedPerson'] not in family_member_names:
                # Find closest match
                result['assignedPerson'] = family_member_names[0]
                result['reasoning'] += " (Note: Assigned person corrected to valid family member)"
            
            # Set defaults for optional fields
            result.setdefault('confidence_score', 0.8)
            result.setdefault('alternatives', [])
            result.setdefault('risk_factors', [])
            result.setdefault('mitigation_strategies', [])
            result.setdefault('optimization_notes', '')
            
            return result
            
        except (json.JSONDecodeError, ValueError) as e:
            logger.error(f"AI response parsing failed: {str(e)}")
            # Return fallback response
            return await self._create_fallback_response(family, ai_response)
    
    async def _create_fallback_response(self, family: Family, raw_response: str) -> Dict[str, Any]:
        """Create fallback response when parsing fails."""
        
        # Select most available parent
        best_parent = family.get_most_available_parent()
        current_time = datetime.now()
        
        return {
            "assignedPerson": best_parent.name,
            "taskTitle": "Handle user request (AI parsing fallback)",
            "startTime": (current_time + timedelta(hours=1)).isoformat(),
            "endTime": (current_time + timedelta(hours=2)).isoformat(),
            "reasoning": f"AI response parsing failed, assigned to most available parent ({best_parent.name})",
            "confidence_score": 0.6,
            "alternatives": [],
            "risk_factors": ["AI response parsing failed"],
            "mitigation_strategies": ["Manual review recommended"],
            "optimization_notes": "Fallback assignment - requires human validation"
        }
    
    async def _post_process_with_agents(
        self,
        parsed_response: Dict[str, Any],
        family: Family,
        agent_recommendations: Dict[str, Any],
        context: Dict[str, Any]
    ) -> Dict[str, Any]:
        """Post-process AI response with additional agent logic."""
        
        # Validate assignment against agent risk assessment
        risks = agent_recommendations.get("risk_assessment", {})
        high_risks = risks.get("high_risk_factors", [])
        
        if high_risks:
            # Add risk warnings to response
            parsed_response["risk_factors"] = list(set(
                parsed_response.get("risk_factors", []) + high_risks
            ))
            
            # Add mitigation strategies
            mitigation = risks.get("mitigation_strategies", [])
            parsed_response["mitigation_strategies"] = list(set(
                parsed_response.get("mitigation_strategies", []) + mitigation
            ))
        
        # Adjust confidence based on agent consensus
        primary_rec = agent_recommendations.get("primary_recommendation", {})
        if primary_rec.get("recommended_parent") == parsed_response["assignedPerson"]:
            # AI agrees with agents - boost confidence
            original_confidence = parsed_response.get("confidence_score", 0.8)
            agent_confidence = primary_rec.get("confidence", 0.8)
            
            # Weighted average with bonus for agreement
            consensus_confidence = (original_confidence + agent_confidence) / 2 + 0.1
            parsed_response["confidence_score"] = min(1.0, consensus_confidence)
        
        else:
            # AI disagrees with agents - note discrepancy
            parsed_response["reasoning"] += f" (Note: AI recommendation differs from agent analysis: {primary_rec.get('recommended_parent')})"
            parsed_response["confidence_score"] *= 0.9  # Slight confidence reduction
        
        return parsed_response
    
    async def _learn_from_assignment(
        self,
        family: Family,
        prompt: str,
        assignment: Dict[str, Any],
        context: Dict[str, Any]
    ) -> None:
        """Learn from assignment for future improvement."""
        
        family_id = family.family_id
        
        # Update family model
        if family_id not in self.family_models:
            self.family_models[family_id] = {
                "preferences": family.preferences,
                "parent_performance": {},
                "coordination_history": [],
                "success_patterns": [],
                "challenge_areas": []
            }
        
        family_model = self.family_models[family_id]
        
        # Record assignment pattern
        assignment_record = {
            "timestamp": datetime.now(),
            "prompt": prompt,
            "assigned_parent": assignment["assignedPerson"],
            "confidence": assignment["confidence_score"],
            "context": context
        }
        
        family_model["coordination_history"].append(assignment_record)
        
        # Keep only recent history (last 50 assignments)
        if len(family_model["coordination_history"]) > 50:
            family_model["coordination_history"] = family_model["coordination_history"][-50:]
        
        # Update parent performance tracking
        assigned_parent = assignment["assignedPerson"]
        if assigned_parent not in family_model["parent_performance"]:
            family_model["parent_performance"][assigned_parent] = {
                "recent_assignments": 0,
                "satisfaction_score": 0.8,
                "success_rate": 0.9
            }
        
        family_model["parent_performance"][assigned_parent]["recent_assignments"] += 1
        
        logger.debug(f"Learned from assignment for family {family_id}: {assigned_parent}")
    
    async def _fallback_assignment(
        self,
        family: Family,
        prompt: str,
        current_date: datetime,
        context: Dict[str, Any]
    ) -> Dict[str, Any]:
        """Fallback assignment when enhanced AI fails."""
        
        # Simple agent-based assignment
        best_parent = family.get_most_available_parent()
        
        return {
            "assignedPerson": best_parent.name,
            "taskTitle": "Handle user request (fallback mode)",
            "startTime": (current_date + timedelta(hours=1)).isoformat(),
            "endTime": (current_date + timedelta(hours=2)).isoformat(),
            "reasoning": f"Fallback assignment to most available parent: {best_parent.name}",
            "confidence_score": 0.7,
            "alternatives": [
                {
                    "person": parent.name,
                    "score": parent.availability_score / 10.0,
                    "reason": f"Availability score: {parent.availability_score}"
                }
                for parent in family.parents if parent != best_parent
            ],
            "risk_factors": ["Enhanced AI system unavailable"],
            "mitigation_strategies": ["Manual review recommended"],
            "optimization_notes": "Basic availability-based assignment"
        }
    
    # Helper methods for context analysis
    
    def _assess_work_flexibility(self, parent: Parent) -> float:
        """Assess work schedule flexibility score (0-1)."""
        flexibility_map = {
            "flexible": 0.9,
            "work_from_home": 1.0,
            "9-5_weekdays": 0.6,
            "shift_work": 0.4,
            "custom": 0.7
        }
        return flexibility_map.get(parent.work_schedule.value, 0.5)
    
    def _get_preferred_days(self, parent: Parent) -> List[str]:
        """Get parent's preferred working days."""
        # This would be enhanced with actual schedule data
        if parent.work_schedule.value == "work_from_home":
            return ["monday", "tuesday", "wednesday", "thursday", "friday"]
        return []
    
    def _assess_parent_stress(self, parent: Parent, family_model: Dict[str, Any]) -> float:
        """Assess parent stress level (0-1)."""
        performance = family_model.get("parent_performance", {}).get(parent.name, {})
        recent_assignments = performance.get("recent_assignments", 0)
        
        # Higher assignments in recent period indicate higher stress
        return min(1.0, recent_assignments / 10.0)
    
    def _assess_family_dynamics(self, family: Family) -> Dict[str, Any]:
        """Assess family dynamics and relationships."""
        return {
            "parent_count": len(family.parents),
            "child_count": len(family.children),
            "activity_load": sum(len(c.activities) for c in family.children),
            "complexity_score": self._calculate_family_complexity(family)
        }
    
    def _calculate_family_complexity(self, family: Family) -> float:
        """Calculate family coordination complexity score."""
        complexity = 0.0
        
        # Base complexity from family size
        complexity += len(family.children) * 0.3
        complexity += sum(len(c.activities) for c in family.children) * 0.1
        
        # Parent availability diversity
        if len(family.parents) > 1:
            avail_scores = [p.availability_score for p in family.parents]
            complexity += abs(max(avail_scores) - min(avail_scores)) * 0.05
        
        return min(1.0, complexity)
    
    def _calculate_coordination_efficiency(self, family_id: str) -> float:
        """Calculate coordination efficiency for family."""
        family_model = self.family_models.get(family_id)
        if not family_model:
            return 0.8  # Default
        
        history = family_model.get("coordination_history", [])
        if not history:
            return 0.8
        
        # Average confidence scores from recent assignments
        recent_confidences = [h["confidence"] for h in history[-10:]]
        return sum(recent_confidences) / len(recent_confidences)
    
    def _identify_adaptation_needs(self, family: Family, family_model: Dict[str, Any]) -> List[str]:
        """Identify areas where the family coordination needs adaptation."""
        needs = []
        
        # Check for workload imbalance
        performance = family_model.get("parent_performance", {})
        if len(performance) > 1:
            assignments = [p.get("recent_assignments", 0) for p in performance.values()]
            if max(assignments) - min(assignments) > 5:
                needs.append("workload_balancing")
        
        # Check for low efficiency
        efficiency = self._calculate_coordination_efficiency(family.family_id)
        if efficiency < 0.7:
            needs.append("efficiency_improvement")
        
        return needs
    
    def _detect_upcoming_conflicts(self, events: List[Dict[str, Any]], current_date: datetime) -> int:
        """Detect upcoming calendar conflicts."""
        # This would analyze events for overlaps and conflicts
        return len([e for e in events if self._is_upcoming_event(e, current_date)])
    
    def _identify_free_windows(self, events: List[Dict[str, Any]], current_date: datetime) -> List[str]:
        """Identify free time windows in calendar."""
        # Simplified - would do proper time window analysis
        return ["morning", "afternoon", "evening"]
    
    def _calculate_stress_level(self, events: List[Dict[str, Any]]) -> float:
        """Calculate stress level from calendar density."""
        # More events = higher stress
        return min(1.0, len(events) / 10.0)
    
    def _calculate_flexibility_score(self, events: List[Dict[str, Any]], current_date: datetime) -> float:
        """Calculate schedule flexibility score."""
        # Less dense schedule = more flexibility
        return max(0.0, 1.0 - len(events) / 15.0)
    
    def _detect_family_conflicts(self, calendars: List[Dict[str, Any]]) -> List[str]:
        """Detect conflicts across family calendars."""
        # Would detect overlapping family events
        return []
    
    def _find_optimal_windows(self, availability: Dict[str, Any]) -> List[str]:
        """Find optimal coordination windows for the family."""
        # Analyze when most family members are available
        return ["early_evening", "weekend_morning"]
    
    def _identify_resource_constraints(self, family: Family, availability: Dict[str, Any]) -> List[str]:
        """Identify resource constraints affecting coordination."""
        constraints = []
        
        if len(family.parents) == 1:
            constraints.append("single_parent_constraint")
        
        # Check for transportation limitations
        total_activities = sum(len(c.activities) for c in family.children)
        if total_activities > len(family.parents) * 3:
            constraints.append("transportation_overload")
        
        return constraints
    
    def _is_upcoming_event(self, event: Dict[str, Any], current_date: datetime) -> bool:
        """Check if event is upcoming (next 7 days)."""
        # Simplified check - would parse actual event dates
        return True
    
    def _assess_harmony_impact(self, parent_name: str, family: Family) -> str:
        """Assess impact of assignment on family harmony."""
        # Simplified assessment
        return "positive"