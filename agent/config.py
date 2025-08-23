"""Configuration settings for FamilyFlow system"""

import os
from typing import Dict, Any
from dotenv import load_dotenv

load_dotenv()

class Config:
    """Central configuration for FamilyFlow system"""
    
    # API Keys
    OPENAI_API_KEY = os.getenv('OPENAI_API_KEY')
    CONVEX_URL = os.getenv('CONVEX_URL', 'https://your-project.convex.cloud')
    CONVEX_DEPLOY_KEY = os.getenv('CONVEX_DEPLOY_KEY')
    
    # System Settings
    MAX_RESPONSE_TIME_MINUTES = 3
    DEFAULT_PICKUP_BUFFER_MINUTES = 15
    TRAFFIC_CHECK_ENABLED = True
    
    # Agent Settings
    AGENT_TEMPERATURE = 0.7
    AGENT_MAX_ITERATIONS = 3
    VERBOSE_MODE = os.getenv('VERBOSE_MODE', 'true').lower() == 'true'
    
    # Family Preferences (default values)
    DEFAULT_PREFERENCES = {
        'max_travel_time': 30,  # minutes
        'preferred_pickup_buffer': 10,  # minutes
        'allow_automated_decisions': False,
        'require_confirmation': True
    }
    
    # Coordination Rules
    COORDINATION_RULES = {
        'prioritize_closest_parent': True,
        'consider_work_commitments': True,
        'allow_backup_arrangements': True,
        'minimum_notice_minutes': 5
    }
    
    @classmethod
    def get_family_preferences(cls, family_id: str) -> Dict[str, Any]:
        """Get family-specific preferences from database or return defaults"""
        # This would normally fetch from Convex
        return cls.DEFAULT_PREFERENCES.copy()
    
    @classmethod
    def validate_config(cls) -> bool:
        """Validate that all required configuration is present"""
        required_keys = ['OPENAI_API_KEY', 'CONVEX_URL']
        missing_keys = []
        
        for key in required_keys:
            if not getattr(cls, key):
                missing_keys.append(key)
        
        if missing_keys:
            print(f"Warning: Missing configuration keys: {missing_keys}")
            return False
        
        return True