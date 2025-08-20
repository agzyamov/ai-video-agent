import openai
from PIL import Image
import io
import base64
import streamlit as st

class ChatGPTClient:
    def __init__(self, api_key):
        self.client = openai.OpenAI(api_key=api_key)
        
    def encode_image_to_base64(self, image):
        """Convert PIL Image to base64 string"""
        buffered = io.BytesIO()
        image.save(buffered, format="JPEG", quality=85)
        img_str = base64.b64encode(buffered.getvalue()).decode()
        return img_str
    
    def analyze_image(self, image, prompt="Describe what you see in this image."):
        """Analyze image using ChatGPT Vision API"""
        try:
            # Resize image if too large (OpenAI has size limits)
            max_size = 1024
            if max(image.size) > max_size:
                image.thumbnail((max_size, max_size), Image.Resampling.LANCZOS)
            
            # Convert to base64
            base64_image = self.encode_image_to_base64(image)
            
            # Make API call
            response = self.client.chat.completions.create(
                model="gpt-4o",
                messages=[
                    {
                        "role": "user",
                        "content": [
                            {
                                "type": "text",
                                "text": prompt
                            },
                            {
                                "type": "image_url",
                                "image_url": {
                                    "url": f"data:image/jpeg;base64,{base64_image}",
                                    "detail": "auto"
                                }
                            }
                        ]
                    }
                ],
                max_tokens=500,
                temperature=0.7
            )
            
            return response.choices[0].message.content
            
        except openai.AuthenticationError:
            raise Exception("Invalid OpenAI API key. Please check your configuration.")
        except openai.RateLimitError:
            raise Exception("Rate limit exceeded. Please try again later.")
        except openai.APIError as e:
            raise Exception(f"OpenAI API error: {str(e)}")
        except Exception as e:
            raise Exception(f"Unexpected error: {str(e)}")
    
    def analyze_with_custom_instructions(self, image, custom_prompt):
        """Analyze image with custom instructions"""
        return self.analyze_image(image, custom_prompt)
    
    def get_object_detection(self, image):
        """Detect and list objects in the image"""
        prompt = """Please identify and list all the objects you can see in this image. 
        Format your response as a simple list with each object on a new line."""
        return self.analyze_image(image, prompt)
    
    def get_scene_description(self, image):
        """Get detailed scene description"""
        prompt = """Please provide a detailed description of this scene including:
        - What's happening in the image
        - The setting/environment
        - Any people and their activities
        - Objects and their positions
        - Colors, lighting, and mood"""
        return self.analyze_image(image, prompt)
    
    def get_safety_analysis(self, image):
        """Analyze image for safety concerns"""
        prompt = """Analyze this image for any potential safety concerns or hazards. 
        Look for things like unsafe conditions, dangerous situations, or anything that might pose a risk.
        If no safety concerns are visible, simply state that the scene appears safe."""
        return self.analyze_image(image, prompt)