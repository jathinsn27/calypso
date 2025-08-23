"""
Integrated Configuration for Calypso + FamilyFlow System

Centralized configuration management that combines settings from both systems.
"""

import os
from typing import Dict, Any, Optional
from pathlib import Path
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()

class IntegratedConfig:
    """
    Unified configuration class for the integrated Calypso + FamilyFlow system.
    
    This class consolidates all configuration settings from both the main Calypso
    system and the FamilyFlow agent system into a single, manageable configuration.
    """
    
    # ===== Google APIs Configuration =====
    GOOGLE_CLIENT_ID = os.getenv('GOOGLE_CLIENT_ID')
    GOOGLE_CLIENT_SECRET = os.getenv('GOOGLE_CLIENT_SECRET')
    GOOGLE_PROJECT_ID = os.getenv('GOOGLE_PROJECT_ID')
    
    # ===== AI Configuration =====
    GEMINI_API_KEY = os.getenv('GEMINI_API_KEY')
    OPENAI_API_KEY = os.getenv('OPENAI_API_KEY')
    CREWAI_API_KEY = os.getenv('CREWAI_API_KEY')
    
    # ===== Database Configuration =====
    CONVEX_URL = os.getenv('CONVEX_URL', 'https://your-project.convex.cloud')
    CONVEX_DEPLOY_KEY = os.getenv('CONVEX_DEPLOY_KEY')
    DATABASE_URL = os.getenv('DATABASE_URL')
    REDIS_URL = os.getenv('REDIS_URL')
    
    # ===== System Settings =====
    DEBUG = os.getenv('DEBUG', 'false').lower() == 'true'
    LOG_LEVEL = os.getenv('LOG_LEVEL', 'INFO')
    LOG_FILE = os.getenv('LOG_FILE')
    
    # ===== API Server Configuration =====
    API_HOST = os.getenv('API_HOST', '127.0.0.1')
    API_PORT = int(os.getenv('API_PORT', '8000'))
    FRONTEND_URL = os.getenv('FRONTEND_URL', 'http://localhost:3000')
    API_BASE_URL = os.getenv('API_BASE_URL', 'http://127.0.0.1:8000')
    
    # ===== Family Coordination Settings =====
    MAX_RESPONSE_TIME_MINUTES = int(os.getenv('MAX_RESPONSE_TIME_MINUTES', '3'))
    DEFAULT_PICKUP_BUFFER_MINUTES = int(os.getenv('DEFAULT_PICKUP_BUFFER_MINUTES', '15'))
    TRAFFIC_CHECK_ENABLED = os.getenv('TRAFFIC_CHECK_ENABLED', 'true').lower() == 'true'
    
    # ===== Agent System Configuration =====
    AGENT_TEMPERATURE = float(os.getenv('AGENT_TEMPERATURE', '0.7'))
    AGENT_MAX_ITERATIONS = int(os.getenv('AGENT_MAX_ITERATIONS', '3'))
    VERBOSE_MODE = os.getenv('VERBOSE_MODE', 'true').lower() == 'true'
    
    # ===== Security Settings =====
    JWT_SECRET = os.getenv('JWT_SECRET', 'dev-only-secret-change-in-production')
    SESSION_TIMEOUT_HOURS = int(os.getenv('SESSION_TIMEOUT_HOURS', '24'))
    
    # ===== Feature Flags =====
    ENABLE_FAMILY_SETUP = os.getenv('ENABLE_FAMILY_SETUP', 'true').lower() == 'true'
    ENABLE_COORDINATION = os.getenv('ENABLE_COORDINATION', 'true').lower() == 'true'
    ENABLE_SCENARIO_TESTING = os.getenv('ENABLE_SCENARIO_TESTING', 'true').lower() == 'true'
    ENABLE_AI_TASK_ASSIGNMENT = os.getenv('ENABLE_AI_TASK_ASSIGNMENT', 'true').lower() == 'true'
    ENABLE_CHECKLIST_GENERATION = os.getenv('ENABLE_CHECKLIST_GENERATION', 'true').lower() == 'true'
    
    # ===== Email Configuration =====
    SMTP_HOST = os.getenv('SMTP_HOST', 'smtp.gmail.com')
    SMTP_PORT = int(os.getenv('SMTP_PORT', '587'))
    SMTP_USERNAME = os.getenv('SMTP_USERNAME')
    SMTP_PASSWORD = os.getenv('SMTP_PASSWORD')
    SMTP_USE_TLS = os.getenv('SMTP_USE_TLS', 'true').lower() == 'true'
    
    # ===== Default Family Preferences =====
    DEFAULT_FAMILY_PREFERENCES = {
        'max_travel_time': 30,  # minutes
        'preferred_pickup_buffer': 10,  # minutes
        'allow_automated_decisions': False,
        'require_confirmation': True,
        'coordination_time_limit': 3,  # minutes
        'prefer_child_preferences': True,
        'optimize_travel_time': True,
        'emergency_response_time': 2  # minutes
    }
    
    # ===== Coordination Rules =====
    COORDINATION_RULES = {
        'prioritize_closest_parent': True,
        'consider_work_commitments': True,
        'allow_backup_arrangements': True,
        'minimum_notice_minutes': 5,
        'max_coordination_attempts': 3,
        'auto_assign_threshold_minutes': 1
    }
    
    # ===== File Paths =====
    @classmethod
    def get_base_path(cls) -> Path:
        """Get the base path of the application."""
        return Path(__file__).parent
    
    @classmethod
    def get_logs_path(cls) -> Path:
        """Get the logs directory path."""
        return cls.get_base_path() / "logs"
    
    @classmethod
    def get_config_path(cls) -> Path:
        """Get the configuration files directory path."""
        return cls.get_base_path() / "config"
    
    @classmethod
    def get_family_configs_path(cls) -> Path:
        """Get the family configurations directory path."""
        return cls.get_base_path() / "family_configs"
    
    # ===== Validation Methods =====
    @classmethod
    def validate_required_config(cls) -> Dict[str, bool]:
        """
        Validate that all required configuration is present.
        
        Returns:
            Dictionary with validation results for each component
        """
        validation_results = {}
        
        # Google APIs validation
        google_required = [cls.GOOGLE_CLIENT_ID, cls.GOOGLE_CLIENT_SECRET, cls.GEMINI_API_KEY]
        validation_results['google_apis'] = all(google_required)
        
        # AI capabilities validation
        ai_required = [cls.GEMINI_API_KEY]
        validation_results['ai_capabilities'] = all(ai_required)
        
        # Database validation (optional for now)
        validation_results['database'] = bool(cls.CONVEX_URL)
        
        # Security validation
        validation_results['security'] = len(cls.JWT_SECRET) >= 32
        
        return validation_results
    
    @classmethod
    def get_missing_config(cls) -> Dict[str, list]:
        """
        Get a list of missing required configuration items.
        
        Returns:
            Dictionary with missing configuration items by category
        """
        missing = {}
        
        # Check Google APIs
        google_missing = []
        if not cls.GOOGLE_CLIENT_ID:
            google_missing.append('GOOGLE_CLIENT_ID')
        if not cls.GOOGLE_CLIENT_SECRET:
            google_missing.append('GOOGLE_CLIENT_SECRET')
        if not cls.GEMINI_API_KEY:
            google_missing.append('GEMINI_API_KEY')
        if google_missing:
            missing['google_apis'] = google_missing
        
        # Check security
        security_missing = []
        if len(cls.JWT_SECRET) < 32:
            security_missing.append('JWT_SECRET (must be at least 32 characters)')
        if security_missing:
            missing['security'] = security_missing
        
        return missing
    
    @classmethod
    def print_config_status(cls) -> None:
        """Print the current configuration status."""
        print("🔧 Configuration Status")
        print("=" * 50)
        
        validation_results = cls.validate_required_config()
        missing_config = cls.get_missing_config()
        
        for component, is_valid in validation_results.items():
            status = "✅" if is_valid else "❌"
            print(f"{status} {component.replace('_', ' ').title()}: {'Valid' if is_valid else 'Invalid'}")
        
        if missing_config:
            print("\n❌ Missing Configuration:")
            for category, items in missing_config.items():
                print(f"  {category.replace('_', ' ').title()}:")
                for item in items:
                    print(f"    - {item}")
        
        print(f"\n🚀 Server will run on: {cls.API_HOST}:{cls.API_PORT}")
        print(f"🎨 Frontend URL: {cls.FRONTEND_URL}")
        print(f"🤖 AI Features: {'Enabled' if cls.GEMINI_API_KEY else 'Disabled'}")
        print(f"👨‍👩‍👧‍👦 Family Coordination: {'Enabled' if cls.ENABLE_COORDINATION else 'Disabled'}")
    
    @classmethod
    def get_family_preferences(cls, family_id: Optional[str] = None) -> Dict[str, Any]:
        """
        Get family-specific preferences or return defaults.
        
        Args:
            family_id: Optional family identifier
            
        Returns:
            Dictionary of family preferences
        """
        # In future, this would fetch from database
        # For now, return defaults
        return cls.DEFAULT_FAMILY_PREFERENCES.copy()
    
    @classmethod
    def get_cors_origins(cls) -> list:
        """Get CORS origins for the API."""
        origins = [cls.FRONTEND_URL]
        
        # Add development URLs
        if cls.DEBUG:
            origins.extend([
                "http://localhost:3000",
                "http://localhost:5173",
                "http://127.0.0.1:3000",
                "http://127.0.0.1:5173"
            ])
        
        return origins

# Create a global instance for easy importing
config = IntegratedConfig()

# Validate configuration on import
if __name__ == "__main__":
    config.print_config_status()