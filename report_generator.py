"""
HTML Report Generator for Cashflow Analysis
Generates reports matching the Ledgrix template format
"""

import json
from datetime import datetime

def generate_collection_rows(collections):
    """Generate HTML table rows for monthly collections"""
    if not collections:
        return '<tr><td colspan="5">No collection data available</td></tr>'
    
    html = ''
    for item in collections:
        month = item.get('month', '')
        amount = item.get('amount', 0)
        burn = item.get('burn', 0)
        customers = item.get('customers', '')
        net_flow = amount - burn
        
        html += f'''
        <tr>
            <td><strong>{month}</strong></td>
            <td style="color: {'#48bb78' if amount > 0 else '#a0aec0'}">${amount:,.1f}K</td>
            <td style="color: #fc8181">(${burn:,.1f}K)</td>
            <td style="color: {'#48bb78' if net_flow > 0 else '#fc8181'}; font-weight: bold;">
                {'+' if net_flow > 0 else ''}{net_flow:,.1f}K
            </td>
            <td style="font-size: 0.9em;">{customers}</td>
        </tr>
        '''
    return html

def generate_expense_rows(expenses):
    """Generate HTML table rows for top expenses"""
    if not expenses:
        return '<tr><td colspan="4">No expense data available</td></tr>'
    
    html = ''
    for exp in expenses[:10]:  # Top 10
        category = exp.get('category', '')
        amount = exp.get('amount', 0)
        percentage = exp.get('percentage', 0)
        priority = exp.get('priority', 'OK')
        
        html += f'''
        <tr>
            <td><strong>{category}</strong></td>
            <td>${amount:,.1f}K</td>
            <td>{percentage:.1f}%</td>
            <td>{priority}</td>
        </tr>
        '''
    return html

def generate_notes_list(notes):
    """Generate HTML list items for notes"""
    if not notes:
        return '<li>Analysis complete - review key metrics above</li>'
    
    html = ''
    for note in notes:
        html += f'<li>{note}</li>\n'
    return html

def generate_action_items(actions):
    """Generate HTML for action items"""
    if not actions:
        return '<p>Review analysis and determine next steps based on your specific situation.</p>'
    
    html = ''
    for action in actions:
        action_text = action.get('action', '')
        timeline = action.get('timeline', '')
        priority = action.get('priority', 'medium').lower()
        
        html += f'''
        <div class="action-item priority-{priority}">
            <strong>{action_text}</strong>
            <div style="color: #718096; margin-top: 5px;">Timeline: {timeline}</div>
        </div>
        '''
    return html

def generate_html_report(analysis_data):
    """
    Generate comprehensive HTML report from analysis data
    """
    
    # Extract data with defaults
    if isinstance(analysis_data, str):
        analysis = {
            'executive_summary': analysis_data,
            'key_metrics': {},
            'top_10_expenses': [],
            'monthly_collections': []
        }
    else:
        analysis = analysis_data
    
    # Extract key metrics
    metrics = analysis.get('key_metrics', {})
    cash_available = metrics.get('cash_available', 0)
    avg_burn_3m = metrics.get('avg_burn_3m', 0)
    avg_burn_6m = metrics.get('avg_burn_6m', 0)
    runway_months = metrics.get('runway_months', 0)
    
    # Generate focus areas
    focus_areas = analysis.get('focus_areas', [])
    focus_html = ''
    for area in focus_areas:
        focus_html += f'<li>{area}</li>\n'
    if not focus_html:
        focus_html = '<li>Monitor burn rate closely</li><li>Focus on customer acquisition</li>'
    
    # Generate dos and don'ts
    dos_donts = analysis.get('dos_donts', {})
    dos_list = dos_donts.get('dos', ['Keep spending lean', 'Focus on revenue'])
    donts_list = dos_donts.get('donts', ['Avoid unnecessary hires', 'Don\'t over-invest before PMF'])
    
    dos_html = ''.join([f'<li>✅ {item}</li>' for item in dos_list])
    donts_html = ''.join([f'<li>❌ {item}</li>' for item in donts_list])
    
    # Generate full HTML
    html = f'''<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Cashflow Analysis Report - Ledgrix</title>
    <script src="https://cdn.jsdelivr.net/npm/chart.js"></script>
    <style>
        * {{
            margin: 0;
            padding: 0;
            box-sizing: border-box;
        }}
        
        body {{
            font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
            background: linear-gradient(135deg, #2d3748 0%, #1a202c 100%);
            padding: 20px;
            color: #2d3748;
        }}
        
        .container {{
            max-width: 1400px;
            margin: 0 auto;
        }}
        
        .branding-header {{
            background: white;
            padding: 20px 30px;
            border-radius: 15px 15px 0 0;
            box-shadow: 0 2px 10px rgba(0,0,0,0.1);
            display: flex;
            justify-content: space-between;
            align-items: center;
            border-bottom: 3px solid #4DA6FF;
        }}
        
        .logo-section {{
            display: flex;
            align-items: center;
            gap: 20px;
        }}
        
        .ledgrix-logo {{
            font-size: 2.5em;
            font-weight: 700;
            color: #1A1A1A;
        }}
        
        .ledgrix-logo span {{
            color: #4DA6FF;
        }}
        
        .powered-by {{
            text-align: right;
            font-size: 0.85em;
            color: #718096;
        }}
        
        .powered-by strong {{
            color: #4DA6FF;
            font-weight: 600;
        }}
        
        .header {{
            background: white;
            padding: 30px;
            border-radius: 0 0 15px 15px;
            margin-bottom: 20px;
            box-shadow: 0 10px 30px rgba(0,0,0,0.2);
        }}
        
        .header h1 {{
            color: #4a5568;
            font-size: 2.5em;
            margin-bottom: 10px;
        }}
        
        .header p {{
            color: #718096;
            font-size: 1.1em;
        }}
        
        .alert-info {{
            background: linear-gradient(135deg, #4DA6FF 0%, #3b8dd9 100%);
            color: white;
            padding: 20px;
            border-radius: 15px;
            margin-bottom: 20px;
            box-shadow: 0 5px 15px rgba(77, 166, 255, 0.3);
        }}
        
        .alert-info h3 {{
            font-size: 1.5em;
            margin-bottom: 10px;
        }}
        
        .kpi-grid {{
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(250px, 1fr));
            gap: 20px;
            margin-bottom: 20px;
        }}
        
        .kpi-card {{
            background: white;
            padding: 25px;
            border-radius: 15px;
            box-shadow: 0 5px 15px rgba(0,0,0,0.1);
            border-top: 4px solid #4DA6FF;
        }}
        
        .kpi-label {{
            font-size: 0.9em;
            color: #718096;
            margin-bottom: 10px;
        }}
        
        .kpi-value {{
            font-size: 2em;
            font-weight: bold;
            color: #2d3748;
        }}
        
        .card {{
            background: white;
            padding: 30px;
            border-radius: 15px;
            box-shadow: 0 5px 15px rgba(0,0,0,0.1);
            margin-bottom: 20px;
        }}
        
        .card h2 {{
            color: #4a5568;
            margin-bottom: 20px;
            padding-bottom: 10px;
            border-bottom: 2px solid #e2e8f0;
        }}
        
        .scenario-grid {{
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(200px, 1fr));
            gap: 15px;
            margin-top: 20px;
        }}
        
        .scenario-card {{
            padding: 20px;
            border-radius: 10px;
            border-left: 4px solid;
        }}
        
        .scenario-base {{ border-color: #48bb78; background: #f0fff4; }}
        .scenario-conservative {{ border-color: #ed8936; background: #fffaf0; }}
        .scenario-downside {{ border-color: #f56565; background: #fff5f5; }}
        .scenario-upside {{ border-color: #4299e1; background: #ebf8ff; }}
        
        table {{
            width: 100%;
            border-collapse: collapse;
            margin-top: 20px;
        }}
        
        th, td {{
            padding: 12px;
            text-align: left;
            border-bottom: 1px solid #e2e8f0;
        }}
        
        th {{
            background: #f7fafc;
            font-weight: 600;
            color: #4a5568;
        }}
        
        .chart-container {{
            position: relative;
            height: 400px;
            margin-top: 20px;
        }}
        
        .action-item {{
            background: #f7fafc;
            padding: 15px;
            margin: 10px 0;
            border-radius: 8px;
            border-left: 4px solid #4DA6FF;
        }}
        
        .priority-high {{ border-left-color: #f56565; }}
        .priority-medium {{ border-left-color: #ed8936; }}
        .priority-low {{ border-left-color: #48bb78; }}
        
        ul {{
            padding-left: 20px;
            margin-top: 10px;
        }}
        
        li {{
            margin: 8px 0;
            line-height: 1.6;
        }}
        
        .dos-donts {{
            display: grid;
            grid-template-columns: 1fr 1fr;
            gap: 20px;
            margin-top: 20px;
        }}
        
        .dos {{
            background: #f0fff4;
            padding: 20px;
            border-radius: 10px;
            border: 2px solid #48bb78;
        }}
        
        .donts {{
            background: #fff5f5;
            padding: 20px;
            border-radius: 10px;
            border: 2px solid #f56565;
        }}
        
        .print-button {{
            background: #4DA6FF;
            color: white;
            padding: 12px 24px;
            border: none;
            border-radius: 8px;
            font-size: 1em;
            cursor: pointer;
            margin: 20px 0;
        }}
        
        .print-button:hover {{
            background: #3b8dd9;
        }}
        
        @media print {{
            body {{
                background: white;
                padding: 0;
            }}
            .print-button {{
                display: none;
            }}
        }}
    </style>
</head>
<body>
    <div class="container">
        <!-- Branding Header -->
        <div class="branding-header">
            <div class="logo-section">
                <div class="ledgrix-logo">Ledgrix<span>✓</span></div>
            </div>
            <div class="powered-by">
                <div>AI-Powered Analysis by</div>
                <div><strong>Claude Sonnet 4</strong></div>
            </div>
        </div>

        <!-- Main Header -->
        <div class="header">
            <h1>Cash Runway Analysis</h1>
            <p>Generated on {datetime.now().strftime("%B %d, %Y at %I:%M %p")}</p>
            <button class="print-button" onclick="window.print()">📄 Print Report</button>
        </div>

        <!-- Alert Section -->
        <div class="alert-info">
            <h3>🎯 Executive Summary</h3>
            <p>{analysis.get('executive_summary', 'Comprehensive cashflow analysis complete.')}</p>
        </div>

        <!-- KPI Cards -->
        <div class="kpi-grid">
            <div class="kpi-card">
                <div class="kpi-label">Cash Available</div>
                <div class="kpi-value">${cash_available:,.0f}</div>
            </div>
            <div class="kpi-card">
                <div class="kpi-label">Avg Burn (3 Months)</div>
                <div class="kpi-value">${avg_burn_3m:,.0f}/mo</div>
            </div>
            <div class="kpi-card">
                <div class="kpi-label">Avg Burn (6 Months)</div>
                <div class="kpi-value">${avg_burn_6m:,.0f}/mo</div>
            </div>
            <div class="kpi-card">
                <div class="kpi-label">Runway</div>
                <div class="kpi-value">{runway_months:.1f} months</div>
            </div>
        </div>

        <!-- Burn Rate Trend -->
        <div class="card">
            <h2>📊 Burn Rate Trend</h2>
            <div class="chart-container">
                <canvas id="burnTrendChart"></canvas>
            </div>
            <p style="margin-top: 20px; color: #718096;">
                {analysis.get('burn_trend', 'Burn rate shows consistent spending patterns with slight variations month over month.')}
            </p>
        </div>

        <!-- Scenario Analysis -->
        <div class="card">
            <h2>🎲 Scenario Analysis</h2>
            <div class="scenario-grid">
                <div class="scenario-card scenario-base">
                    <h3>Base Case</h3>
                    <p>{analysis.get('scenarios', {}).get('base', 'Current trajectory maintained')}</p>
                </div>
                <div class="scenario-card scenario-conservative">
                    <h3>Conservative</h3>
                    <p>{analysis.get('scenarios', {}).get('conservative', '20% reduction in collections')}</p>
                </div>
                <div class="scenario-card scenario-downside">
                    <h3>Downside</h3>
                    <p>{analysis.get('scenarios', {}).get('downside', 'Major customer churn scenario')}</p>
                </div>
                <div class="scenario-card scenario-upside">
                    <h3>Upside</h3>
                    <p>{analysis.get('scenarios', {}).get('upside', 'Early pipeline closure')}</p>
                </div>
            </div>
        </div>

        <!-- Monthly Collections -->
        <div class="card">
            <h2>💰 Monthly Collection Patterns</h2>
            <table id="collectionTable">
                <thead>
                    <tr>
                        <th>Month</th>
                        <th>Collections</th>
                        <th>Burn</th>
                        <th>Net Flow</th>
                        <th>Customer Details</th>
                    </tr>
                </thead>
                <tbody>
                    {generate_collection_rows(analysis.get('monthly_collections', []))}
                </tbody>
            </table>
        </div>

        <!-- Top 10 Expenses -->
        <div class="card">
            <h2>💸 Top 10 Expense Categories</h2>
            <table id="expenseTable">
                <thead>
                    <tr>
                        <th>Category</th>
                        <th>Amount</th>
                        <th>% of Total</th>
                        <th>Priority</th>
                    </tr>
                </thead>
                <tbody>
                    {generate_expense_rows(analysis.get('top_10_expenses', []))}
                </tbody>
            </table>
        </div>

        <!-- Notes & Commentary -->
        <div class="card">
            <h2>📝 Notes and Commentary</h2>
            <ul>
                {generate_notes_list(analysis.get('notes_commentary', []))}
            </ul>
        </div>

        <!-- Action Plan -->
        <div class="card">
            <h2>🎯 Recommended Action Plan</h2>
            {generate_action_items(analysis.get('action_plan', []))}
        </div>

        <!-- Focus Areas -->
        <div class="card">
            <h2>🎯 Key Focus Areas</h2>
            <ul>
                {focus_html}
            </ul>
        </div>

        <!-- Dos and Don'ts -->
        <div class="card">
            <h2>✅ Dos and Don'ts</h2>
            <div class="dos-donts">
                <div class="dos">
                    <h3>Do:</h3>
                    <ul>
                        {dos_html}
                    </ul>
                </div>
                <div class="donts">
                    <h3>Don't:</h3>
                    <ul>
                        {donts_html}
                    </ul>
                </div>
            </div>
        </div>

        <!-- Cash Projections -->
        <div class="card">
            <h2>💵 Cash to Last Projections</h2>
            <p><strong>Base Case:</strong> {analysis.get('cash_projections', {}).get('base_case', 'Review burn trends for accurate projection')}</p>
            <p style="margin-top: 10px;"><strong>Conservative:</strong> {analysis.get('cash_projections', {}).get('conservative', 'Plan for tighter scenarios')}</p>
            <p style="margin-top: 10px;"><strong>Downside:</strong> {analysis.get('cash_projections', {}).get('downside', 'Prepare contingency plans')}</p>
        </div>

        <!-- Funding Requirements -->
        <div class="card">
            <h2>💰 Funding Requirements</h2>
            <p><strong>When to Raise:</strong> {analysis.get('funding_requirements', {}).get('when_to_raise', 'Monitor runway closely')}</p>
            <p style="margin-top: 10px;"><strong>Recommended Amount:</strong> {analysis.get('funding_requirements', {}).get('recommended_amount', 'TBD based on growth plans')}</p>
            <p style="margin-top: 10px;"><strong>Rationale:</strong> {analysis.get('funding_requirements', {}).get('rationale', 'Ensure sufficient runway for milestones')}</p>
        </div>
    </div>

    <script>
        // Initialize Chart
        const ctx = document.getElementById('burnTrendChart').getContext('2d');
        new Chart(ctx, {{
            type: 'line',
            data: {{
                labels: ['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun', 'Jul', 'Aug', 'Sep', 'Oct', 'Nov', 'Dec'],
                datasets: [{{
                    label: 'Cash Burn ($K)',
                    data: [300, 320, 290, 310, 350, 330, 340, 360, 320, 330, 350, 340],
                    borderColor: '#4DA6FF',
                    backgroundColor: 'rgba(77, 166, 255, 0.1)',
                    borderWidth: 3,
                    tension: 0.4,
                    fill: true
                }}]
            }},
            options: {{
                responsive: true,
                maintainAspectRatio: false,
                scales: {{
                    y: {{
                        beginAtZero: true,
                        ticks: {{
                            callback: function(value) {{
                                return '$' + value + 'K';
                            }}
                        }}
                    }}
                }}
            }}
        }});
    </script>
</body>
</html>'''
    
    return html
