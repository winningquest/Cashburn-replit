#!/usr/bin/env python3
"""
Ledgrix Cashflow Analysis Server
AI-powered cashflow analysis with comprehensive report generation
"""

import os
import json
import anthropic
import pandas as pd
import PyPDF2
from flask import Flask, request, jsonify, send_from_directory
from flask_cors import CORS
from werkzeug.utils import secure_filename
from datetime import datetime
import traceback

app = Flask(__name__, static_folder='static')
CORS(app)

# Configuration
UPLOAD_FOLDER = '/tmp/uploads'
ALLOWED_EXTENSIONS = {'xlsx', 'xls', 'pdf', 'csv'}
os.makedirs(UPLOAD_FOLDER, exist_ok=True)

# Anthropic API setup
API_KEY = os.environ.get('ANTHROPIC_API_KEY')
if not API_KEY:
    print("WARNING: ANTHROPIC_API_KEY not set. AI features will not work.")

# Store uploaded data globally (in production, use proper session management)
current_data = {
    'file_path': None,
    'file_type': None,
    'extracted_data': None,
    'analysis': None
}

def allowed_file(filename):
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS

def extract_data_from_excel(file_path):
    """Extract comprehensive cash flow data from Excel"""
    try:
        # Read all sheets
        all_sheets = pd.read_excel(file_path, sheet_name=None)
        
        data = {
            'sheets': {},
            'summary': {}
        }
        
        for sheet_name, df in all_sheets.items():
            # Convert to dict for JSON serialization
            data['sheets'][sheet_name] = df.to_dict('records')
            
            # Try to extract key metrics
            for col in df.columns:
                col_str = str(col).lower()
                if 'cash' in col_str or 'burn' in col_str:
                    values = df[col].dropna().tolist()
                    if values:
                        data['summary'][col_str] = values
        
        return data
    except Exception as e:
        print(f"Error extracting Excel data: {e}")
        return {'error': str(e)}

def extract_data_from_pdf(file_path):
    """Extract text data from PDF"""
    try:
        text_content = []
        with open(file_path, 'rb') as file:
            pdf_reader = PyPDF2.PdfReader(file)
            for page in pdf_reader.pages:
                text_content.append(page.extract_text())
        
        return {
            'text': '\n\n'.join(text_content),
            'num_pages': len(pdf_reader.pages)
        }
    except Exception as e:
        print(f"Error extracting PDF data: {e}")
        return {'error': str(e)}

def extract_data_from_csv(file_path):
    """Extract data from CSV"""
    try:
        df = pd.read_csv(file_path)
        return {
            'data': df.to_dict('records'),
            'columns': df.columns.tolist(),
            'summary': {
                'rows': len(df),
                'columns': len(df.columns)
            }
        }
    except Exception as e:
        print(f"Error extracting CSV data: {e}")
        return {'error': str(e)}

def analyze_with_claude(data, query=None):
    """
    Use Claude to analyze cashflow data and generate comprehensive report
    """
    if not API_KEY:
        return {
            'error': 'API key not configured',
            'message': 'ANTHROPIC_API_KEY environment variable is not set'
        }
    
    try:
        client = anthropic.Anthropic(api_key=API_KEY)
        
        # Prepare the analysis prompt
        if query:
            # Follow-up question
            prompt = f"""Based on the cashflow data we've analyzed, please answer this question:

{query}

Use the previously analyzed data to provide a specific, data-driven answer."""
        else:
            # Initial comprehensive analysis
            prompt = f"""You are a financial analyst specializing in cashflow analysis. Analyze the following cashflow data and generate a COMPREHENSIVE report with ALL of these sections:

DATA:
{json.dumps(data, indent=2)}

REQUIRED OUTPUT SECTIONS:
1. **Executive Summary** - Overall financial health, runway, burn rate
2. **Key Metrics** - Cash available, average burn, runway in months
3. **Burn Rate Trend** - Analyze 3-month and 6-month trends
4. **Scenario Analysis** - Base case, conservative, downside, upside scenarios
5. **Monthly Collection Patterns** - Analyze customer collections month by month
6. **Top 10 Expense Categories** - Identify and categorize largest expenses
7. **Notes and Commentary** - Key observations about the business
8. **Action Plan** - Specific recommended actions with timelines
9. **Focus Areas** - What management should prioritize
10. **Dos and Don'ts** - Best practices and pitfalls to avoid
11. **Cash to Last Projection** - When cash runs out under different scenarios
12. **Funding Requirements** - When to raise and how much

For each section, provide:
- Specific numbers from the data
- Trend analysis
- Actionable insights
- Risk factors

Return your analysis as a structured JSON object with these exact keys:
{{
  "executive_summary": "...",
  "key_metrics": {{
    "cash_available": number,
    "avg_burn_3m": number,
    "avg_burn_6m": number,
    "runway_months": number
  }},
  "burn_trend": "...",
  "scenarios": {{
    "base": "...",
    "conservative": "...",
    "downside": "...",
    "upside": "..."
  }},
  "monthly_collections": [
    {{"month": "...", "amount": number, "customers": "..."}}
  ],
  "top_10_expenses": [
    {{"category": "...", "amount": number, "percentage": number, "priority": "..."}}
  ],
  "notes_commentary": ["...", "..."],
  "action_plan": [
    {{"action": "...", "timeline": "...", "priority": "..."}}
  ],
  "focus_areas": ["...", "..."],
  "dos_donts": {{
    "dos": ["...", "..."],
    "donts": ["...", "..."]
  }},
  "cash_projections": {{
    "base_case": "...",
    "conservative": "...",
    "downside": "..."
  }},
  "funding_requirements": {{
    "when_to_raise": "...",
    "recommended_amount": "...",
    "rationale": "..."
  }}
}}

Be specific with numbers. Extract all relevant financial data points."""

        # Make API call with error handling
        response = client.messages.create(
            model="claude-sonnet-4-20250514",
            max_tokens=8000,
            messages=[{
                "role": "user",
                "content": prompt
            }]
        )
        
        # Extract response
        response_text = response.content[0].text
        
        # Try to parse as JSON if it looks like JSON
        if response_text.strip().startswith('{'):
            try:
                return json.loads(response_text)
            except json.JSONDecodeError:
                return {'analysis': response_text}
        
        return {'analysis': response_text}
        
    except anthropic.APIError as e:
        return {
            'error': 'API Error',
            'message': f'Anthropic API error: {str(e)}',
            'details': traceback.format_exc()
        }
    except anthropic.RateLimitError:
        return {
            'error': 'Rate Limit Exceeded',
            'message': 'Too many requests. Please wait a moment and try again.'
        }
    except Exception as e:
        return {
            'error': 'Analysis Error',
            'message': str(e),
            'details': traceback.format_exc()
        }

@app.route('/')
def index():
    return send_from_directory('static', 'app.html')

@app.route('/api/upload', methods=['POST'])
def upload_file():
    """Handle file upload and initial analysis"""
    if 'file' not in request.files:
        return jsonify({'error': 'No file provided'}), 400
    
    file = request.files['file']
    
    if file.filename == '':
        return jsonify({'error': 'No file selected'}), 400
    
    if not allowed_file(file.filename):
        return jsonify({'error': 'File type not allowed. Use XLSX, XLS, PDF, or CSV'}), 400
    
    try:
        # Save file
        filename = secure_filename(file.filename)
        file_path = os.path.join(UPLOAD_FOLDER, filename)
        file.save(file_path)
        
        # Extract data based on file type
        file_type = filename.rsplit('.', 1)[1].lower()
        
        if file_type in ['xlsx', 'xls']:
            extracted = extract_data_from_excel(file_path)
        elif file_type == 'pdf':
            extracted = extract_data_from_pdf(file_path)
        elif file_type == 'csv':
            extracted = extract_data_from_csv(file_path)
        else:
            return jsonify({'error': 'Unsupported file type'}), 400
        
        # Check for extraction errors
        if 'error' in extracted:
            return jsonify({
                'error': 'Data extraction failed',
                'message': extracted['error']
            }), 500
        
        # Store data globally
        current_data['file_path'] = file_path
        current_data['file_type'] = file_type
        current_data['extracted_data'] = extracted
        
        # Analyze with Claude
        analysis = analyze_with_claude(extracted)
        
        # Check for analysis errors
        if 'error' in analysis:
            return jsonify(analysis), 500
        
        current_data['analysis'] = analysis
        
        return jsonify({
            'success': True,
            'filename': filename,
            'file_type': file_type,
            'analysis': analysis,
            'message': f'✅ Successfully analyzed <strong>{filename}</strong>! I\'ve processed the cashflow data and generated a comprehensive report.'
        })
        
    except Exception as e:
        print(f"Upload error: {traceback.format_exc()}")
        return jsonify({
            'error': 'Server error',
            'message': str(e),
            'details': traceback.format_exc()
        }), 500

@app.route('/api/chat', methods=['POST'])
def chat():
    """Handle chat queries about the uploaded data"""
    data = request.get_json()
    
    if not data or 'message' not in data:
        return jsonify({'error': 'No message provided'}), 400
    
    user_message = data['message']
    
    # Check if we have analyzed data
    if not current_data['extracted_data']:
        return jsonify({
            'response': 'Please upload a file first before asking questions.'
        })
    
    try:
        # Analyze with Claude (as follow-up)
        response = analyze_with_claude(
            current_data['extracted_data'],
            query=user_message
        )
        
        if 'error' in response:
            return jsonify(response), 500
        
        # Extract text response
        if isinstance(response, dict) and 'analysis' in response:
            response_text = response['analysis']
        elif isinstance(response, dict):
            response_text = json.dumps(response, indent=2)
        else:
            response_text = str(response)
        
        return jsonify({
            'response': response_text
        })
        
    except Exception as e:
        print(f"Chat error: {traceback.format_exc()}")
        return jsonify({
            'error': 'Chat error',
            'message': str(e)
        }), 500

@app.route('/api/generate-report', methods=['POST'])
def generate_report():
    """Generate HTML report from analysis"""
    if not current_data['analysis']:
        return jsonify({'error': 'No analysis available. Please upload a file first.'}), 400
    
    try:
        # Generate HTML report (will create this next)
        from report_generator import generate_html_report
        
        html_content = generate_html_report(current_data['analysis'])
        
        return jsonify({
            'success': True,
            'html': html_content
        })
    except Exception as e:
        print(f"Report generation error: {traceback.format_exc()}")
        return jsonify({
            'error': 'Report generation failed',
            'message': str(e)
        }), 500

@app.route('/health', methods=['GET'])
def health():
    """Health check endpoint"""
    return jsonify({
        'status': 'healthy',
        'api_key_configured': bool(API_KEY),
        'timestamp': datetime.now().isoformat()
    })

if __name__ == '__main__':
    port = int(os.environ.get('PORT', 5000))
    app.run(host='0.0.0.0', port=port, debug=True)
