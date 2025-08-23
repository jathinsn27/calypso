"""Meeting checklist generator using Google's Gemini API."""
import os
import json
from typing import Dict, List, Optional
from pathlib import Path
import google.generativeai as genai
from dotenv import load_dotenv

# Load environment variables from backend/.env
backend_dir = Path(__file__).resolve().parent
env_path = backend_dir / '.env'

if not env_path.exists():
    raise FileNotFoundError(
        f".env file not found at {env_path}. "
        "Please create it with GEMINI_API_KEY and other required variables."
    )

load_dotenv(env_path)

# Get Gemini API key from environment
GEMINI_API_KEY = os.getenv('GEMINI_API_KEY')
if not GEMINI_API_KEY:
    raise ValueError("GEMINI_API_KEY not found in .env file")

# Configure Gemini
genai.configure(api_key=GEMINI_API_KEY)

# List available models to debug
print("Available Gemini Models:")
for m in genai.list_models():
    print(m.name)

class ChecklistGenerator:
    """Generates meeting checklists using Gemini API."""

    def __init__(self):
        """Initialize the checklist generator with Gemini API client."""
        # Using the Gemini Flash model for faster responses
        model_name = "models/gemini-2.0-flash-lite"  # Using the stable flash-lite model
        available_models = [m.name for m in genai.list_models()]
        if model_name not in available_models:
            raise ValueError(f"Model {model_name} not found. Available models: {available_models}")
        
        self.model = genai.GenerativeModel(model_name)

    async def generate_meeting_checklist(
        self,
        title: str,
        description: str = "",
        min_items: int = 3,
        max_items: int = 7
    ) -> Dict[str, any]:
        """
        Generate a checklist of items needed for a meeting using Gemini.
        
        Args:
            title: Meeting title
            description: Meeting description/agenda (optional)
            min_items: Minimum number of checklist items (default: 3)
            max_items: Maximum number of checklist items (default: 7)
            
        Returns:
            Dictionary containing:
            - status: "success" or "error"
            - checklist: List of checklist items (if successful)
            - message: Success or error message
        """
        try:
            # Validate inputs
            if not title:
                return {
                    "status": "error",
                    "message": "Meeting title is required"
                }

            if min_items < 1 or max_items < min_items:
                return {
                    "status": "error",
                    "message": "Invalid min/max items range"
                }

            # Construct prompt for Gemini
            prompt = f"""Generate a checklist of {min_items}-{max_items} specific items that might be needed for this meeting. Keep it very simple for the meeting which is short and consice.
            
Meeting Title: {title}
"""
            if description:
                prompt += f"Meeting Description: {description}\n"

            prompt += """
Focus on practical, actionable items that would help ensure the meeting runs smoothly.

Return ONLY a JSON array of dictionaries, where each dictionary has 'item' and 'description' keys.
Example format:
[
    {
        "item": "Prepare Agenda",
        "description": "Create detailed meeting agenda with time allocations"
    }
]

Do not include any other text or explanation in your response, only the JSON array."""

            # Call Gemini API with streaming disabled for faster response
            response = await self.model.generate_content_async(
                prompt,
                generation_config=genai.types.GenerationConfig(
                    temperature=0.7,
                    candidate_count=1,
                    stop_sequences=[],
                    max_output_tokens=1000,
                    top_p=0.8,
                    top_k=40,
                )
            )
            
            try:
                # Parse the response text as JSON
                # First, we'll clean up the response to ensure it only contains the JSON array
                response_text = response.text
                # Remove any markdown code block markers if present
                response_text = response_text.replace('```json', '').replace('```', '').strip()
                
                checklist = json.loads(response_text)
                
                # Validate checklist format
                if not isinstance(checklist, list):
                    raise ValueError("Invalid checklist format")
                
                # Ensure we have the right number of items
                if len(checklist) < min_items or len(checklist) > max_items:
                    raise ValueError(f"Checklist must have {min_items}-{max_items} items")
                
                # Validate each item
                for item in checklist:
                    if not isinstance(item, dict) or 'item' not in item or 'description' not in item:
                        raise ValueError("Invalid checklist item format")

                return {
                    "status": "success",
                    "checklist": checklist,
                    "count": len(checklist),
                    "message": f"Generated {len(checklist)} checklist items for the meeting"
                }

            except json.JSONDecodeError as e:
                return {
                    "status": "error",
                    "message": f"Failed to parse checklist: Invalid JSON format - {str(e)}"
                }
            except Exception as e:
                return {
                    "status": "error",
                    "message": f"Failed to parse checklist: {str(e)}"
                }

        except Exception as e:
            return {
                "status": "error",
                "message": f"Failed to generate checklist: {str(e)}"
            }

    def _format_checklist_markdown(self, checklist: List[Dict[str, str]]) -> str:
        """Format checklist as markdown text."""
        if not checklist:
            return ""
        
        markdown = "## Meeting Checklist\n\n"
        for i, item in enumerate(checklist, 1):
            markdown += f"{i}. **{item['item']}**\n"
            markdown += f"   - {item['description']}\n\n"
        return markdown