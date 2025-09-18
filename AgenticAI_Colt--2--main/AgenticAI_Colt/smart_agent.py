
import pandas as pd
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity
import google.generativeai as genai
import json
import os
from datetime import datetime
from flask import Flask, jsonify, request  # added for API
import argparse  # added to optionally run API server

LOG_FILE="agent_logs.json"
def log_agent_response(agent_name, query, response):
    """Logs the agent's response along with the query and agent name."""
    log_entry = {
        "timestamp": datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
        "agent": agent_name,
        "query": query,
        "response": response
    }
    try:
        if os.path.exists(LOG_FILE):
            try:
                with open(LOG_FILE, "r") as f:
                    logs = json.load(f)
            except json.JSONDecodeError:
                logs = []
        else:
            logs = []
    except Exception as e:
        print(f"DEBUG: Unexpected error occurred: {e}")
    
    log_entry = {
        "timestamp": datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
        "agent": agent_name,
        "query": query,
        "response": response
    }
    logs.append(log_entry)
    with open(LOG_FILE, "w") as f:
        json.dump(logs, f, indent=2)
    # Ensure logging failures don't break main flow
    print(f"DEBUG: Failed to write log: {e}")


genai.configure(api_key="AIzaSyCnY1roJhZz1soGKrFdI0kjcKZ0yGkKpk0")

class AgentRegistry:
    agents = {}
    
    @classmethod
    def register(cls, name, agent):
        cls.agents[name] = agent
    
    @classmethod
    def get_agent(cls, name):
        return cls.agents.get(name)
    
    @classmethod
    def list_agents(cls):
        return list(cls.agents.keys())

class SmartAgent:
    def __init__(self, name, data_file, description):
        self.name = name
        self.description = description
        self.model = genai.GenerativeModel('gemini-1.5-flash')
        self.df = pd.read_csv(data_file)
        self.vectorizer = TfidfVectorizer(max_features=300, stop_words='english')
        self.data_chunks = []
        self.vectors = None
        self.load_data()
        AgentRegistry.register(name, self)
        print(f"{name}: Loaded {len(self.df)} records - {description}")
    
    def find_leakage(self, customer_filter=None, format_type=None):
        """Direct leakage analysis using actual data"""
        if self.name != 'billing':
            return "Only billing agent can perform leakage analysis"
        
        print(f"DEBUG: {self.name} performing direct leakage analysis for {customer_filter or 'all customers'}")
        
        # Get data from other agents
        cdr_agent = AgentRegistry.get_agent('cdr')
        mediation_agent = AgentRegistry.get_agent('mediation')
        
        if not cdr_agent or not mediation_agent:
            return "Error: Other agents not available"
        
        # Get actual dataframes
        billing_df = self.df
        cdr_df = cdr_agent.df
        mediation_df = mediation_agent.df
        
        # Filter by customer if specified
        if customer_filter:
            billing_df = billing_df[billing_df['CustID'] == customer_filter]
            cdr_df = cdr_df[cdr_df['CustID'] == customer_filter]
            mediation_df = mediation_df[mediation_df['CustID'] == customer_filter]
        
        # Find leakage
        billed_pairs = set(zip(billing_df['CustID'], billing_df['CircuitID']))
        cdr_pairs = set(zip(cdr_df['CustID'], cdr_df['CircuitID']))
        mediation_pairs = set(zip(mediation_df['CustID'], mediation_df['CircuitID']))
        
        # Leakage analysis
        cdr_unbilled = cdr_pairs - billed_pairs
        mediation_unbilled = mediation_pairs - billed_pairs
        
        # Return JSON format if requested
        if format_type == 'json':
            import json
            from datetime import datetime
            
            cdr_details = []
            for customer, circuit in list(cdr_unbilled)[:10]:
                cdr_row = cdr_df[(cdr_df['CustID'] == customer) & (cdr_df['CircuitID'] == circuit)]
                if not cdr_row.empty:
                    util_val = str(cdr_row.iloc[0]['Utilization']).replace('Mbps', '').strip()
                    try:
                        util_num = int(float(util_val)) if util_val else 0
                    except:
                        util_num = 0
                    
                    cdr_details.append({
                        'customer_id': customer,
                        'circuit_id': circuit,
                        'utilization_mbps': util_num,
                        'status': cdr_row.iloc[0]['LinkStatus'],
                        'location': cdr_row.iloc[0]['Location'],
                        'issue': 'ACTIVE_USAGE_NOT_BILLED'
                    })
            
            mediation_details = []
            for customer, circuit in list(mediation_unbilled)[:10]:
                med_row = mediation_df[(mediation_df['CustID'] == customer) & (mediation_df['CircuitID'] == circuit)]
                if not med_row.empty:
                    util_val = str(med_row.iloc[0]['Utilization']).replace('Mbps', '').strip()
                    try:
                        util_num = int(float(util_val)) if util_val else 0
                    except:
                        util_num = 0
                    
                    mediation_details.append({
                        'customer_id': customer,
                        'circuit_id': circuit,
                        'sla_status': med_row.iloc[0]['SLAStatus'],
                        'chargeable': med_row.iloc[0]['Chargeable'],
                        'utilization_mbps': util_num,
                        'issue': 'CHARGEABLE_SERVICE_NOT_BILLED'
                    })
            
            result = {
                'analysis_type': 'revenue_leakage',
                'generated_at': datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
                'data_summary': {
                    'billing_records_analyzed': len(billing_df),
                    'cdr_records_processed': len(cdr_df),
                    'mediation_records_reviewed': len(mediation_df)
                },
                'leakage_identified': {
                    'cdr_usage_not_billed': len(cdr_unbilled),
                    'mediation_services_not_billed': len(mediation_unbilled),
                    'total_unbilled_services': len(cdr_unbilled) + len(mediation_unbilled)
                },
                'unbilled_cdr_usage': cdr_details,
                'unbilled_mediation_services': mediation_details,
                'financial_impact': {
                    'estimated_revenue_loss': (len(cdr_unbilled) + len(mediation_unbilled)) * 5000,
                    'average_loss_per_service': 5000,
                    'currency': 'USD'
                },
                'recommendations': [
                    f"Generate invoices for {len(cdr_unbilled) + len(mediation_unbilled)} unbilled services",
                    "Implement automated billing validation",
                    "Review mediation-to-billing integration",
                    "Establish revenue leakage monitoring"
                ]
            }
            
            return json.dumps(result, indent=2)
        
        # Continue with regular formatted report...
        
        from datetime import datetime
        
        report = f"""🔍 REVENUE LEAKAGE ANALYSIS REPORT
=================================================================
Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')} UTC

📊 DATA SUMMARY:
  • Billing Records Analyzed: {len(billing_df):,}
  • CDR Records Processed: {len(cdr_df):,}
  • Mediation Records Reviewed: {len(mediation_df):,}

⚠️ REVENUE LEAKAGE IDENTIFIED:
  • CDR Usage Not Billed: {len(cdr_unbilled)} customer-circuit pairs
  • Mediation Services Not Billed: {len(mediation_unbilled)} customer-circuit pairs
  • Total Unbilled Services: {len(cdr_unbilled) + len(mediation_unbilled)}

🌐 UNBILLED CDR USAGE DETAILS:
============================================================"""
        
        for i, (customer, circuit) in enumerate(list(cdr_unbilled)[:10], 1):
            cdr_details = cdr_df[(cdr_df['CustID'] == customer) & (cdr_df['CircuitID'] == circuit)]
            if not cdr_details.empty:
                util = cdr_details.iloc[0]['Utilization']
                status = cdr_details.iloc[0]['LinkStatus']
                location = cdr_details.iloc[0]['Location']
                report += f"\n   {i}. {customer} - Circuit {circuit}\n       📈 Utilization: {util} | Status: {status} | Location: {location}\n       ⚠️ STATUS: ACTIVE USAGE BUT NOT BILLED"
        
        report += f"\n\n🛠️ UNBILLED MEDIATION SERVICES:\n============================================================"
        for i, (customer, circuit) in enumerate(list(mediation_unbilled)[:10], 1):
            med_details = mediation_df[(mediation_df['CustID'] == customer) & (mediation_df['CircuitID'] == circuit)]
            if not med_details.empty:
                sla = med_details.iloc[0]['SLAStatus']
                chargeable = med_details.iloc[0]['Chargeable']
                util = med_details.iloc[0]['Utilization']
                report += f"\n   {i}. {customer} - Circuit {circuit}\n       📊 SLA Status: {sla} | Chargeable: {chargeable} | Usage: {util}\n       ⚠️ STATUS: CHARGEABLE SERVICE NOT BILLED"
        
        estimated_loss = (len(cdr_unbilled) + len(mediation_unbilled)) * 5000
        report += f"""\n\n💰 FINANCIAL IMPACT:
  • Estimated Revenue Loss: ${estimated_loss:,}
  • Average Loss per Service: $5,000
  • Immediate Recovery Potential: ${estimated_loss:,}

🎯 RECOMMENDATIONS:
  • Generate invoices for {len(cdr_unbilled) + len(mediation_unbilled)} unbilled services
  • Implement automated billing validation
  • Review mediation-to-billing integration
  • Establish revenue leakage monitoring

=================================================================
Report completed by Revenue Assurance AI
For additional analysis, please contact the revenue assurance team."""
        
        return report
    
    def load_data(self):
        chunks = []
        for _, row in self.df.iterrows():
            chunk = " ".join([f"{col}:{row[col]}" for col in self.df.columns])
            chunks.append(chunk)
        
        self.data_chunks = chunks
        if chunks:
            self.vectors = self.vectorizer.fit_transform(chunks)
    
    def search_data(self, query, top_k=10):
        if not self.data_chunks or self.vectors is None:
            return []
        
        # For leakage queries, return more data
        if 'leakage' in query.lower():
            top_k = min(20, len(self.data_chunks))
        
        query_vector = self.vectorizer.transform([query])
        similarities = cosine_similarity(query_vector, self.vectors).flatten()
        top_indices = similarities.argsort()[-top_k:][::-1]
        
        results = []
        for idx in top_indices:
            if similarities[idx] > 0.01:  # Lower threshold
                results.append({'text': self.data_chunks[idx], 'score': similarities[idx]})
        
        # If no results, return first few chunks
        if not results:
            for i in range(min(5, len(self.data_chunks))):
                results.append({'text': self.data_chunks[i], 'score': 0.1})
        
        return results
    
    def call_agent(self, agent_name, method, *args, **kwargs):
        """Call another agent's method"""
        agent = AgentRegistry.get_agent(agent_name)
        if agent and hasattr(agent, method):
            print(f"DEBUG: {self.name} calling {agent_name}.{method}()")
            return getattr(agent, method)(*args, **kwargs)
        return None
    
    def decide_if_need_other_agents(self, query):
        """Use AI to decide if other agents are needed"""
        query_lower = query.lower()
        
        # Enhanced decision logic with examples
        decision_prompt = f"""
You are {self.name} agent. Query: "{query}"

My data: {self.description}
Other agents available:
- billing: Customer billing, charges, invoices, payments
- cdr: Network usage, circuit performance, utilization, bandwidth  
- mediation: SLA compliance, service quality, chargeable status

EXAMPLES:
- "leakage analysis" = need billing + cdr + mediation (compare usage vs billing)
- "revenue loss" = need billing + cdr (find unbilled usage)
- "billing for ORG001" = billing only
- "network performance" = cdr only
- "unbilled services" = need billing + cdr + mediation

Do I need other agents' data to answer completely?

Respond ONLY with JSON:
{{"need_others": true/false, "agents_needed": ["agent1", "agent2"], "reason": "brief reason"}}
"""
        
        try:
            response = self.model.generate_content(decision_prompt)
            import json, re
            json_match = re.search(r'\{.*\}', response.text, re.DOTALL)
            if json_match:
                decision = json.loads(json_match.group())
                print(f"DEBUG: {self.name} decision: {decision}")
                return decision
        except Exception as e:
            print(f"DEBUG: Decision error: {e}")
        
        # Fallback logic for key terms
        if any(term in query_lower for term in ['leakage', 'revenue loss', 'unbilled']):
            return {"need_others": True, "agents_needed": ["billing", "cdr", "mediation"], "reason": "Leakage analysis requires all data"}
        
        return {"need_others": False, "agents_needed": [], "reason": "Can answer with own data"}
    
    def get_data_for_agent(self, requesting_agent, query):
        """Provide data to another agent"""
        print(f"DEBUG: {self.name} providing data to {requesting_agent} for query: {query}")
        relevant_data = self.search_data(query, 10)
        if not relevant_data:
            # Return sample data if search fails
            return [f"Sample {self.name} data: {self.data_chunks[0] if self.data_chunks else 'No data'}"]
        return [item['text'] for item in relevant_data]
    
    def process_query(self, query):
        """Process query with intelligent agent communication"""
        print(f"DEBUG: {self.name} processing query: '{query}'")
        
        # First, decide if I need other agents
        decision = self.decide_if_need_other_agents(query)
        
        # Get my own data - use actual dataframe for better results
        if query.lower().strip():
            # Extract customer if mentioned
            customer_id = None
            for word in query.upper().split():
                if word.startswith('ORG'):
                    customer_id = word
                    break
            
            if customer_id:
                # Filter data for specific customer
                customer_data = self.df[self.df['CustID'] == customer_id]
                if not customer_data.empty:
                    context_parts = [f"Customer {customer_id} {self.name} data:"]
                    for _, row in customer_data.head(10).iterrows():
                        row_text = " ".join([f"{col}:{row[col]}" for col in customer_data.columns])
                        context_parts.append(row_text)
                else:
                    context_parts = [f"No data found for customer {customer_id} in {self.name} records"]
            else:
                # General search
                my_data = self.search_data(query, 10)
                context_parts = [f"Relevant {self.name} data:"]
                if my_data:
                    context_parts.extend([item['text'] for item in my_data[:5]])
                else:
                    # Fallback to sample data
                    for _, row in self.df.head(5).iterrows():
                        row_text = " ".join([f"{col}:{row[col]}" for col in self.df.columns])
                        context_parts.append(row_text)
        else:
            context_parts = ["No query provided"]
        
        # Check if this is a leakage query and I'm billing agent
        if any(term in query.lower() for term in ['leakage', 'revenue loss', 'unbilled']) and self.name == 'billing':
            # Check for format request
            format_type = None
            if 'json' in query.lower():
                format_type = 'json'
            elif 'csv' in query.lower():
                format_type = 'csv'
            elif 'table' in query.lower():
                format_type = 'table'
            
            return self.find_leakage(customer_id, format_type)
        
        # If I need other agents, call them
        if decision.get("need_others", False):
            agents_needed = decision.get("agents_needed", [])
            print(f"DEBUG: {self.name} needs data from: {agents_needed}")
            
            for agent_name in agents_needed:
                if agent_name in AgentRegistry.agents:
                    other_data = self.call_agent(agent_name, "get_data_for_agent", self.name, query)
                    if other_data:
                        context_parts.append(f"\nData from {agent_name}:")
                        context_parts.extend(other_data[:3])
        
        # Generate response using all collected data
        context = "\n".join(context_parts)
        
        from datetime import datetime
        
        # Check if specific format is requested
        query_lower = query.lower()
        if any(fmt in query_lower for fmt in ['json', 'csv', 'table', 'xml', 'yaml']):
            response_prompt = f"""
You are a {self.name} agent. Query: "{query}"

Data available:
{context}

Provide the response in the EXACT format requested in the query. If JSON is requested, return valid JSON. If CSV is requested, return CSV format. If table is requested, return table format.

Use actual data from the context provided.
"""
        else:
            response_prompt = f"""
You are a {self.name} agent. Analyze the data for: "{query}"

Data available:
{context}

Provide analysis in this EXACT format (NO markdown ** formatting):

📊 DATA SUMMARY:
  • Records analyzed: [number]
  • Analysis scope: [description]

🔍 KEY FINDINGS:
  • [Finding 1 with specific data]
  • [Finding 2 with specific data]
  • [Finding 3 with specific data]

📈 DETAILED ANALYSIS:
============================================================
   1. Customer details with actual values
   2. Circuit information with utilization/status
   3. Financial data with amounts

💰 FINANCIAL IMPACT:
  • Total amount: $[amount]
  • Average per customer: $[amount]

🎯 RECOMMENDATIONS:
  • [Specific actionable recommendation]
  • [Implementation suggestion]

Use plain text only, no markdown formatting.
"""
        
        try:
            response = self.model.generate_content(response_prompt)
            agent_communication = "with inter-agent communication" if decision.get("need_others", False) else "using own data"
            # Format response with proper structure only for normal queries
            formatted_response = response.text
            query_lower = query.lower()
            if not any(fmt in query_lower for fmt in ['json', 'csv', 'table', 'xml', 'yaml']):
                if not ("🔍" in formatted_response or "📊" in formatted_response):
                    # Add professional formatting if not already present
                    from datetime import datetime
                    formatted_response = f"""🔍 {self.name.upper()} ANALYSIS REPORT
=================================================================
Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')} UTC

{formatted_response}

=================================================================
Report completed by {self.name.title()} Agent ({agent_communication})
For additional analysis, please contact the revenue assurance team."""
            # Ensure response logged
            try:
                log_agent_response(self.name, query, formatted_response)
            except Exception:
                pass
            return formatted_response
        except Exception as e:
            error_resp = f"Error generating response: {e}"
            try:
                log_agent_response(self.name, query, error_resp)
            except Exception:
                pass
            return error_resp

class OrchestrationAgent:
    def __init__(self):
        self.model = genai.GenerativeModel('gemini-1.5-flash')
        print("DEBUG: OrchestrationAgent initialized - Intelligent routing enabled")
    
    def route_query(self, query):
        """Use AI to decide which agent should handle the query"""
        query_lower = query.lower()
        
        # Smart routing with examples
        routing_prompt = f"""
Query: "{query}"

Agents:
- billing: Customer billing, charges, invoices, payments
- cdr: Network usage, circuit performance, utilization, bandwidth
- mediation: SLA compliance, service quality, chargeable status

EXAMPLES:
- "leakage analysis" → billing (billing agent coordinates with others)
- "billing for ORG001" → billing
- "network performance" → cdr
- "SLA compliance" → mediation
- "revenue loss" → billing
- "unbilled services" → billing

Which agent should be PRIMARY? Respond with: billing, cdr, or mediation
"""
        
        try:
            response = self.model.generate_content(routing_prompt)
            chosen_agent = response.text.strip().lower()
            print(f"DEBUG: OrchestrationAgent routes '{query}' to {chosen_agent}")
            
            if chosen_agent in AgentRegistry.agents:
                return AgentRegistry.get_agent(chosen_agent).process_query(query)
        except Exception as e:
            print(f"DEBUG: Routing error: {e}")
        
        # Fallback routing logic
        if any(term in query_lower for term in ['leakage', 'revenue', 'billing', 'unbilled', 'cost']):
            return AgentRegistry.get_agent('billing').process_query(query)
        elif any(term in query_lower for term in ['network', 'performance', 'utilization', 'circuit']):
            return AgentRegistry.get_agent('cdr').process_query(query)
        elif any(term in query_lower for term in ['sla', 'compliance', 'mediation', 'service']):
            return AgentRegistry.get_agent('mediation').process_query(query)
        
        return AgentRegistry.get_agent('billing').process_query(query)

def initialize_smart_agents():
    billing = SmartAgent("billing", "data/billing_data.csv", "Customer billing, charges, invoices, payments")
    cdr = SmartAgent("cdr", "data/cdr_data.csv", "Network usage, circuit performance, utilization, bandwidth")
    mediation = SmartAgent("mediation", "data/mediation_data.csv", "SLA compliance, service quality, chargeable status")
    orchestrator = OrchestrationAgent()
    return orchestrator

if __name__ == "__main__":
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
