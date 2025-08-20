import streamlit as st
import cv2
import numpy as np
from PIL import Image
import io
import base64
from datetime import datetime
import os
from dotenv import load_dotenv

from webcam_handler import WebcamHandler
from chatgpt_client import ChatGPTClient
from config import Config

load_dotenv()

def main():
    st.set_page_config(
        page_title="AI Video Agent",
        page_icon="📹",
        layout="wide"
    )
    
    st.title("📹 AI Video Agent")
    st.markdown("Capture webcam snapshots and analyze them with ChatGPT Vision")
    
    # Initialize components
    config = Config()
    webcam_handler = WebcamHandler()
    chatgpt_client = ChatGPTClient(config.openai_api_key)
    
    # Sidebar for settings
    with st.sidebar:
        st.header("Settings")
        
        # Camera settings
        st.subheader("Camera")
        camera_index = st.selectbox("Camera", [0, 1, 2], index=0)
        
        # Analysis settings
        st.subheader("Analysis")
        analysis_prompt = st.text_area(
            "Analysis Prompt",
            value="Describe what you see in this image in detail.",
            height=100
        )
        
        auto_capture = st.checkbox("Auto-capture every 5 seconds", value=False)
    
    # Main layout
    col1, col2 = st.columns([1, 1])
    
    with col1:
        st.header("📷 Live Feed")
        
        # Webcam feed placeholder
        video_placeholder = st.empty()
        
        # Controls
        col_btn1, col_btn2, col_btn3 = st.columns(3)
        
        with col_btn1:
            start_btn = st.button("Start Camera", type="primary")
        
        with col_btn2:
            if st.session_state.get('camera_active', False):
                st.write("Camera is running")
            else:
                st.write("Camera is stopped")
        
        with col_btn3:
            stop_btn = st.button("Stop Camera")
    
    with col2:
        st.header("🤖 AI Analysis")
        
        # Analysis results placeholder
        analysis_placeholder = st.empty()
        
        # Captured image placeholder
        captured_image_placeholder = st.empty()
    
    # Session state initialization
    if 'camera_active' not in st.session_state:
        st.session_state.camera_active = False
    if 'captured_image' not in st.session_state:
        st.session_state.captured_image = None
    if 'analysis_results' not in st.session_state:
        st.session_state.analysis_results = []
    
    # Camera control logic
    if start_btn:
        if webcam_handler.start_camera(camera_index):
            st.session_state.camera_active = True
            st.success("Camera started!")
        else:
            st.error("Failed to start camera")
    
    if stop_btn:
        webcam_handler.stop_camera()
        st.session_state.camera_active = False
        st.info("Camera stopped")
    
    # Main camera loop - use auto-refresh for live feed
    if st.session_state.camera_active:
        # Create a placeholder for the live feed that auto-refreshes
        if 'refresh_counter' not in st.session_state:
            st.session_state.refresh_counter = 0
        
        frame = webcam_handler.get_frame()
        
        if frame is not None:
            # Display frame
            video_placeholder.image(frame, channels="BGR", use_column_width=True)
            
            # Auto-refresh every second
            if st.session_state.refresh_counter % 30 == 0:  # Refresh every 30 frames
                st.rerun()
            st.session_state.refresh_counter += 1
        
        # Capture button (always enabled when camera is active)
        if st.button("📸 Capture & Analyze", type="secondary", use_container_width=True):
            if frame is not None:
                st.session_state.captured_image = frame.copy()
                
                # Convert frame for analysis
                pil_image = Image.fromarray(cv2.cvtColor(frame, cv2.COLOR_BGR2RGB))
                
                # Analyze with ChatGPT
                with st.spinner("🤖 Analyzing image..."):
                    try:
                        analysis_result = chatgpt_client.analyze_image(pil_image, analysis_prompt)
                        
                        # Store result
                        result_entry = {
                            'timestamp': datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                            'image': pil_image,
                            'analysis': analysis_result
                        }
                        st.session_state.analysis_results.insert(0, result_entry)
                        st.success("✅ Analysis complete!")
                        
                    except Exception as e:
                        st.error(f"❌ Analysis failed: {str(e)}")
    
    # Display captured image and analysis
    if st.session_state.captured_image is not None:
        captured_image_placeholder.image(
            st.session_state.captured_image, 
            channels="BGR", 
            caption="Last Captured Image",
            use_column_width=True
        )
    
    # Display analysis results
    if st.session_state.analysis_results:
        with analysis_placeholder.container():
            for i, result in enumerate(st.session_state.analysis_results[:3]):  # Show last 3 results
                with st.expander(f"Analysis {i+1} - {result['timestamp']}", expanded=(i==0)):
                    st.write(result['analysis'])
                    if st.button(f"Save Result {i+1}", key=f"save_{i}"):
                        # Save functionality can be added here
                        st.info("Save functionality not implemented yet")

if __name__ == "__main__":
    main()