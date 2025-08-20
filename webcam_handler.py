import cv2
import numpy as np
from PIL import Image
import streamlit as st

class WebcamHandler:
    def __init__(self):
        self.cap = None
        self.is_active = False
    
    def start_camera(self, camera_index=0):
        """Start the camera with given index"""
        try:
            # Stop any existing camera first
            if self.cap is not None:
                self.cap.release()
            
            self.cap = cv2.VideoCapture(camera_index)
            
            # Set camera properties for better performance
            self.cap.set(cv2.CAP_PROP_FRAME_WIDTH, 640)
            self.cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 480)
            self.cap.set(cv2.CAP_PROP_FPS, 30)
            
            if not self.cap.isOpened():
                st.error(f"Failed to open camera {camera_index}")
                return False
            
            # Test if camera actually works by reading a frame
            ret, test_frame = self.cap.read()
            if not ret or test_frame is None:
                st.error(f"Camera {camera_index} opened but cannot read frames")
                self.cap.release()
                return False
            
            self.is_active = True
            st.success(f"✅ Camera {camera_index} started successfully!")
            return True
            
        except Exception as e:
            st.error(f"Error starting camera: {str(e)}")
            if self.cap is not None:
                self.cap.release()
            self.is_active = False
            return False
    
    def stop_camera(self):
        """Stop the camera and release resources"""
        if self.cap is not None:
            self.cap.release()
            self.cap = None
        self.is_active = False
    
    def get_frame(self):
        """Get current frame from camera"""
        if not self.is_active or self.cap is None:
            return None
        
        try:
            ret, frame = self.cap.read()
            if not ret or frame is None:
                # Camera connection lost
                self.is_active = False
                return None
            
            # Flip frame horizontally for mirror effect
            frame = cv2.flip(frame, 1)
            
            return frame
            
        except Exception as e:
            st.error(f"Error reading frame: {str(e)}")
            self.is_active = False
            return None
    
    def capture_snapshot(self):
        """Capture a snapshot and return as PIL Image"""
        frame = self.get_frame()
        if frame is None:
            return None
        
        # Convert BGR to RGB for PIL
        rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        pil_image = Image.fromarray(rgb_frame)
        
        return pil_image
    
    def is_camera_active(self):
        """Check if camera is currently active"""
        return self.is_active
    
    def get_available_cameras(self):
        """Get list of available camera indices"""
        available_cameras = []
        
        for i in range(10):  # Check first 10 indices
            cap = cv2.VideoCapture(i)
            if cap.isOpened():
                available_cameras.append(i)
                cap.release()
        
        return available_cameras
    
    def __del__(self):
        """Cleanup when object is destroyed"""
        self.stop_camera()