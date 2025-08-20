import os
from dotenv import load_dotenv
import streamlit as st

class Config:
    def __init__(self):
        load_dotenv()
        
        # OpenAI API configuration
        self.openai_api_key = self._get_openai_api_key()
        
        # Camera settings
        self.default_camera_index = 0
        self.frame_width = 640
        self.frame_height = 480
        self.fps = 30
        
        # Analysis settings
        self.default_prompt = "Describe what you see in this image in detail."
        self.max_tokens = 500
        self.temperature = 0.7
        
        # Image processing settings
        self.max_image_size = 1024
        self.jpeg_quality = 85
        
    def _get_openai_api_key(self):
        """Get OpenAI API key from environment or Streamlit secrets"""
        # Try environment variable first
        api_key = os.getenv('OPENAI_API_KEY')
        
        # If not found, try Streamlit secrets
        if not api_key:
            try:
                api_key = st.secrets.get('OPENAI_API_KEY')
            except:
                pass
        
        if not api_key:
            st.error("""
            ⚠️ OpenAI API key not found!
            
            Please set your API key in one of these ways:
            1. Create a .env file with: OPENAI_API_KEY=your_key_here
            2. Set environment variable: export OPENAI_API_KEY=your_key_here
            3. Add to Streamlit secrets.toml: OPENAI_API_KEY = "your_key_here"
            """)
            st.stop()
        
        return api_key
    
    def validate_api_key(self):
        """Validate that API key is present and properly formatted"""
        if not self.openai_api_key:
            return False, "API key is missing"
        
        if not self.openai_api_key.startswith('sk-'):
            return False, "API key format appears invalid (should start with 'sk-')"
        
        return True, "API key appears valid"
    
    def get_camera_settings(self):
        """Get camera configuration settings"""
        return {
            'width': self.frame_width,
            'height': self.frame_height,
            'fps': self.fps
        }
    
    def get_analysis_settings(self):
        """Get analysis configuration settings"""
        return {
            'max_tokens': self.max_tokens,
            'temperature': self.temperature,
            'default_prompt': self.default_prompt
        }
    
    def get_image_settings(self):
        """Get image processing settings"""
        return {
            'max_size': self.max_image_size,
            'quality': self.jpeg_quality
        }