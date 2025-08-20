# AI Video Agent

A Streamlit app that captures webcam feed and runs ChatGPT-based inference on snapshots.

## Setup

1. Create and activate virtual environment:
```bash
python3 -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

2. Install dependencies:
```bash
pip install -r requirements.txt
```

3. Configure environment:
```bash
cp .env.example .env
# Edit .env and add your OpenAI API key
```

4. Run the app:
```bash
streamlit run app.py
```

## Features

- Real-time webcam feed
- Snapshot capture
- ChatGPT vision analysis
- Interactive UI