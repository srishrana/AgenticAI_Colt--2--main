from flask import Flask, request, jsonify, send_from_directory
from smart_agent import initialize_smart_agents, AgentRegistry
import pandas as pd
import numpy as np
from datetime import datetime, timedelta
import random
import argparse
import os
import json

app = Flask(__name__, static_folder='static')

def read_logs():
    try:
        LOG_FILE = "logs.json"  # Define the log file path
        if not os.path.exists(LOG_FILE):
            return []
        with open(LOG_FILE, "r", encoding="utf-8") as f:
            return json.load(f)
    except Exception as e:
        print(f"DEBUG: read_logs error: {e}")
        return []



@app.route('/')
def home():
    return send_from_directory('static', 'index.html')

@app.route('/dashboard')
def dashboard():
    return send_from_directory('static', 'dashboard.html')

@app.route('/customers')
def get_customers():
    try:
        cdr_agent = AgentRegistry.get_agent('cdr')
        if cdr_agent:
            customers = sorted(cdr_agent.df['CustID'].unique().tolist())
            return jsonify({'customers': customers})
        return jsonify({'customers': [], 'error': 'CDR agent not available'})
    except Exception as e:
        return jsonify({'customers': [], 'error': str(e)})

@app.route('/ask', methods=['POST'])
def ask_agents():
    try:
        data = request.get_json()
        query = data.get('query', '').strip()
        customer = data.get('customer', '').strip().upper()
        month = data.get('month', '').strip()
        
        if not query:
            return jsonify({'error': 'Query is required'}), 400
        
        print(f"Processing: {query}")
        if customer:
            print(f"Customer filter: {customer}")
        if month:
            print(f"Month filter: {month}")
            
        # Add customer and month to query if specified
        full_query = query
        if customer:
            full_query += f" for customer {customer}"
        if month:
            full_query += f" for month {month}"
        
        response = orchestrator.route_query(full_query)
        
        return jsonify({
            'query': query,
            'customer': customer or 'ALL',
            'month': month or 'ALL',
            'response': response,
            'agent': 'Intelligent Multi-Agent System'
        })
        
    except Exception as e:
        print(f"Error: {e}")
        return jsonify({'error': str(e)}), 500

@app.route('/api/dashboard/kpis')
def get_dashboard_kpis():
    try:
        billing_agent = AgentRegistry.get_agent('billing')
        cdr_agent = AgentRegistry.get_agent('cdr')
        
        if not billing_agent or not cdr_agent:
            return jsonify({'error': 'Agents not available'}), 500
            
        bill_df = billing_agent.df
        cdr_df = cdr_agent.df
        
        total_revenue = bill_df['TotalCharge'].sum()
        total_cdrs = len(cdr_df)
        active_customers = cdr_df['CustID'].nunique()
        
        successful_links = len(cdr_df[cdr_df['LinkStatus'] == 'Up'])
        network_health = (successful_links / len(cdr_df)) * 100
        
        revenue_trend = np.random.uniform(-10, 15)
        cdr_trend = np.random.uniform(-5, 20)
        customer_trend = np.random.uniform(-5, 10)
        network_trend = np.random.uniform(-3, 8)
        
        return jsonify({
            'total_revenue': {
                'value': f"${total_revenue:,.2f}",
                'change': f"{revenue_trend:+.1f}%",
                'trend': 'up' if revenue_trend > 0 else 'down'
            },
            'network_health': {
                'value': f"{network_health:.1f}%",
                'change': f"{network_trend:+.1f}%",
                'trend': 'up' if network_trend > 0 else 'down'
            },
            'total_cdrs': {
                'value': f"{total_cdrs:,}",
                'change': f"{cdr_trend:+.1f}%",
                'trend': 'up' if cdr_trend > 0 else 'down'
            },
            'active_users': {
                'value': f"{active_customers:,}",
                'change': f"{customer_trend:+.1f}%",
                'trend': 'up' if customer_trend > 0 else 'down'
            },
            'last_updated': datetime.now().strftime('%Y-%m-%d %H:%M:%S')
        })
        
    except Exception as e:
        return jsonify({'error': f'Failed to load KPIs: {str(e)}'}), 500

@app.route('/api/dashboard/customer-distribution')
def get_customer_distribution():
    try:
        billing_agent = AgentRegistry.get_agent('billing')
        if not billing_agent:
            return jsonify({'error': 'Billing agent not available'}), 500
            
        bill_df = billing_agent.df
        customer_revenue = bill_df.groupby('CustID')['TotalCharge'].sum().sort_values(ascending=False).head(10)
        
        return jsonify({
            'labels': customer_revenue.index.tolist(),
            'datasets': [{
                'label': 'Revenue',
                'data': customer_revenue.values.tolist(),
                'backgroundColor': [
                    '#3b82f6', '#10b981', '#f59e0b', '#ef4444', '#8b5cf6',
                    '#06b6d4', '#84cc16', '#f97316', '#ec4899', '#6366f1'
                ]
            }]
        })
        
    except Exception as e:
        return jsonify({'error': f'Failed to load customer distribution: {str(e)}'}), 500

@app.route('/api/dashboard/revenue-trends')
def get_revenue_trends():
    try:
        billing_agent = AgentRegistry.get_agent('billing')
        if not billing_agent:
            return jsonify({'error': 'Billing agent not available'}), 500
            
        bill_df = billing_agent.df
        total_revenue = bill_df['TotalCharge'].sum()
        
        periods = [f"Week {i}" for i in range(1, 8)]
        base_amount = total_revenue / len(periods)
        
        billing_data = [base_amount * (0.8 + 0.4 * i / len(periods)) for i in range(len(periods))]
        
        return jsonify({
            'labels': periods,
            'datasets': [{
                'label': 'Revenue',
                'data': billing_data,
                'borderColor': '#3b82f6',
                'backgroundColor': 'rgba(59, 130, 246, 0.1)',
                'tension': 0.4
            }]
        })
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/dashboard/cdr-volume')
def get_cdr_volume():
    try:
        cdr_agent = AgentRegistry.get_agent('cdr')
        if not cdr_agent:
            return jsonify({'error': 'CDR agent not available'}), 500
            
        cdr_df = cdr_agent.df
        total_cdrs = len(cdr_df)
        
        labels = ['Mon', 'Tue', 'Wed', 'Thu', 'Fri', 'Sat', 'Sun']
        data = [int(total_cdrs * p) for p in [0.12, 0.15, 0.18, 0.20, 0.16, 0.10, 0.09]]
        
        return jsonify({
            'labels': labels,
            'datasets': [{
                'label': 'CDR Volume',
                'data': data,
                'backgroundColor': '#10b981'
            }]
        })
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/dashboard/mediation-jobs')
def get_mediation_jobs():
    return jsonify({
        'labels': ['Success', 'Failed', 'Pending'],
        'datasets': [{
            'data': [80, 12, 8],
            'backgroundColor': ['#22c55e', '#ef4444', '#f59e0b']
        }]
    })

@app.route('/api/dashboard/revenue-leakage')
def get_revenue_leakage():
    return jsonify({
        'labels': ['Billing Errors', 'Unbilled Usage', 'Rate Issues', 'System Failures'],
        'datasets': [{
            'data': [25000, 18000, 12000, 8000],
            'backgroundColor': ['#ef4444', '#f97316', '#f59e0b', '#eab308']
        }]
    })

@app.route('/api/dashboard/network-performance')
def get_network_performance():
    try:
        cdr_agent = AgentRegistry.get_agent('cdr')
        if not cdr_agent:
            return jsonify({'error': 'CDR agent not available'}), 500
            
        cdr_df = cdr_agent.df
        up_links = len(cdr_df[cdr_df['LinkStatus'] == 'Up'])
        total_links = len(cdr_df)
        health_pct = (up_links / total_links) * 100
        
        labels = [f"Day {i}" for i in range(1, 8)]
        excellent = [int(health_pct - 5 + i) for i in range(7)]
        good = [100 - e - 5 for e in excellent]
        poor = [5] * 7
        
        return jsonify({
            'labels': labels,
            'datasets': [
                {'label': 'Excellent', 'data': excellent, 'backgroundColor': '#22c55e'},
                {'label': 'Good', 'data': good, 'backgroundColor': '#f59e0b'},
                {'label': 'Poor', 'data': poor, 'backgroundColor': '#ef4444'}
            ]
        })
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/dashboard/top-customers')
def get_top_customers():
    try:
        billing_agent = AgentRegistry.get_agent('billing')
        if not billing_agent:
            return jsonify({'error': 'Billing agent not available'}), 500
            
        bill_df = billing_agent.df
        top_customers = bill_df.groupby('CustID')['TotalCharge'].sum().sort_values(ascending=False).head(10)
        
        customers = []
        for customer_id, revenue in top_customers.items():
            customers.append({
                'customer_id': customer_id,
                'revenue': f"${revenue:,.2f}",
                'growth': f"{np.random.uniform(-10, 25):+.1f}%",
                'risk_level': np.random.choice(['Low', 'Medium', 'High'])
            })
        
        return jsonify({'customers': customers})
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/dashboard/recent-jobs')
def get_recent_jobs():
    jobs = []
    for i in range(10):
        jobs.append({
            'job_id': f"JOB_{1000+i}",
            'type': np.random.choice(['Daily CDR', 'Weekly Billing', 'Monthly Report']),
            'status': np.random.choice(['Completed', 'Running', 'Failed']),
            'duration': f"{np.random.randint(5, 120)} min",
            'records': f"{np.random.randint(1000, 50000):,}"
        })
    return jsonify({'jobs': jobs})

@app.route('/api/dashboard/alerts')
def get_alerts():
    alerts = []
    for i in range(8):
        alerts.append({
            'alert_id': f"AL_{100+i}",
            'type': np.random.choice(['Billing Error', 'Rate Mismatch', 'Unbilled Usage']),
            'severity': np.random.choice(['Critical', 'High', 'Medium', 'Low']),
            'impact': f"${np.random.randint(100, 10000):,}",
            'status': np.random.choice(['Active', 'Investigating', 'Resolved'])
        })
    return jsonify({'alerts': alerts})

@app.route('/health')
def health():
    return jsonify({
        'status': 'healthy',
        'agents': AgentRegistry.list_agents(),
        'system': 'Intelligent Multi-Agent Revenue Assurance'
    })
@app.route('/api/agent-logs', methods=['GET'])
def get_agent_logs():
    try:
        with open("agent_logs.json", "r") as file:
            logs = json.load(file)
        return jsonify(logs), 200
    except FileNotFoundError:
        return jsonify({"error": "Log file not found"}), 404
@app.route("/api/logs", methods=["GET"])
def api_get_logs():
    """
    Query params:
     - agent: filter by agent name (optional)
     - limit: last N records (optional)
    """
    logs = read_logs()
    agent = request.args.get("agent")
    limit = request.args.get("limit", type=int)
    if agent:
        logs = [l for l in logs if l.get("agent") == agent]
    if limit and isinstance(limit, int) and limit > 0:
        logs = logs[-limit:]
    return jsonify({"count": len(logs), "logs": logs})

@app.route("/api/logs/latest", methods=["GET"])
def api_get_latest():
    logs = read_logs()
    if not logs:
        return jsonify({"count": 0, "logs": []})
    return jsonify({"count": 1, "log": logs[-1]})


if __name__ == '__main__':
    orchestrator = initialize_smart_agents()

    print("Starting Intelligent Multi-Agent Revenue Assurance System...")
    print("Open http://localhost:5000")
    app.run(debug=True, host='0.0.0.0', port=5000)
    parser = argparse.ArgumentParser()
    parser.add_argument("--serve-api", action="store_true", help="Start Flask API to serve logs")
    parser.add_argument("--api-port", type=int, default=5000, help="Port for Flask API")
    args = parser.parse_args()

    orchestrator = initialize_smart_agents()
    
    test_queries = [
        "give me leakage analysis",
        "billing for ORG001", 
        "network performance issues",
        "which customers are not billed but have usage",
        "SLA compliance report",
        "revenue loss analysis"
    ]
    
    for query in test_queries:
        print(f"\n{'='*80}")
        print(f"TESTING: {query}")
        print('='*80)
        response = orchestrator.route_query(query)
        print(response[:500] + "..." if len(response) > 500 else response)
        print("\n")

    if args.serve_api:
        print(f"Starting logs API on http://127.0.0.1:{args.api_port}/api/logs")
        app.run(host="0.0.0.0", port=args.api_port, debug=False)
    