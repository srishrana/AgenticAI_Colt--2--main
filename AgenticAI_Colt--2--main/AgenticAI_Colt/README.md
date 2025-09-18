# Revenue Assurance AI
## 🤖 Multi-Agent Revenue Leakage Detection Platform

An intelligent multi-agent telecom revenue assurance system powered by Google Gemini AI with inter-agent communication capabilities.

## 🚀 Features

### Core Capabilities
- **🔍 Revenue Leakage Detection**: Automated detection of unbilled services and revenue loss
- **💰 Billing Analysis**: Cost-based customer analysis and portfolio insights
- **📊 Pattern Recognition**: Smart detection of operational anomalies
- **⚠️ Risk Assessment**: Proactive identification of revenue risks
- **🤖 Multi-Agent System**: Intelligent agents with inter-communication
- **📈 Analytics Dashboard**: Real-time KPIs and interactive charts

### Specialized Agents
- **BillingAgent**: Cost threshold analysis and customer segmentation
- **RevenueAgent**: Revenue leakage detection and financial impact analysis
- **NetworkAgent**: Circuit performance and operational monitoring
- **OrchestrationAgent**: Query routing and agent coordination
- **Professional Reporting**: Executive-ready analysis with strategic recommendations

## 🏗️ Architecture

```
Revenue Assurance AI/
├── 🤖 smart_agent.py           # Multi-Agent System Core
│   ├── SmartAgent              # Base AI Agent Class
│   ├── AgentRegistry           # Inter-Agent Communication
│   └── OrchestrationAgent      # Query Routing & Coordination
├── 🌐 static/                  # Web Interface
│   ├── index.html             # Main UI with Agent Status
│   ├── dashboard.html         # Analytics Dashboard
│   ├── styles.css             # Professional Styling
│   ├── app.js                 # Main Interface Logic
│   └── dashboard.js           # Dashboard Interactions
├── 📈 data/                    # Real Telecom Data
│   ├── billing_data.csv       # Billing Records (225 entries)
│   ├── cdr_data.csv           # Call Detail Records (86 entries)
│   └── mediation_data.csv     # Mediation Records (94 entries)
├── app.py                     # Flask API Server
└── requirements.txt           # Dependencies
```

## 🛠️ Installation

1. **Clone the repository**
```bash
git clone <repository-url>
cd AgenticAI_Colt
```

2. **Install dependencies**
```bash
pip install -r requirements.txt
```

3. **Configure Gemini API**
- Get your API key from Google AI Studio
- Set environment variable: `GOOGLE_API_KEY=your_api_key`
- Or update the API key in `smart_agent.py`

4. **Start the server**
```bash
python app.py
```

5. **Access the application**
- Main Interface: http://localhost:5000
- Analytics Dashboard: http://localhost:5000/dashboard

## 💡 Usage Examples

### Revenue Leakage Queries
```
"What revenue leakage issues do you see?"
"Show me customers with billing less than $10000"
"Find unbilled services for ORG001"
"Revenue analysis in JSON format"
```

### Performance Analysis
```
"How is network performance?"
"Which circuits are down or having issues?"
"Complete analysis of ORG001"
"Show me utilization data as CSV"
```

### Multi-Format Support
```
"Customer data in table format"
"Export billing analysis as JSON"
"Show results in CSV format"
```

## 📊 Report Format

The system generates professional reports with:
- **Executive Summary**: High-level findings
- **Detailed Analysis**: Data-driven insights
- **Key Findings**: Bullet-point discoveries
- **Strategic Recommendations**: Actionable next steps
- **Conclusion**: Summary and immediate actions

## 🔧 Technical Details

### AI Components
- **Google Gemini 1.5 Flash**: Large Language Model for agent intelligence
- **Multi-Agent Architecture**: Specialized agents with inter-communication
- **Smart Query Routing**: AI-powered agent selection and coordination
- **Format Detection**: Automatic output format recognition

### Data Processing
- **Real CSV Data**: 405 total records across billing, CDR, and mediation
- **Customer Filtering**: Agent-based customer-specific analysis
- **Format Support**: JSON, CSV, table, and professional report formats
- **Real-time Analysis**: Dynamic report generation with actual data

## 🎯 Business Value

### Revenue Protection
- Identify unbilled services automatically
- Detect revenue leakage patterns
- Monitor billing accuracy

### Cost Optimization
- Customer portfolio analysis
- Billing threshold insights
- Service optimization recommendations

### Risk Management
- Proactive issue detection
- Compliance monitoring
- Performance tracking

## 📈 Performance Features

- **Multi-Agent Intelligence**: Agents decide when to communicate using AI
- **Real Data Processing**: Handles actual telecom datasets efficiently
- **Multiple Output Formats**: JSON, CSV, table, and professional reports
- **Interactive Dashboard**: Real-time KPIs, charts, and data visualization
- **Customer Filtering**: Agent-based customer and month filtering
- **Professional UI**: Modern, responsive interface with agent status indicators

## 🔄 Development

The system is designed for:
- Easy extension with new AI tools
- Modular architecture for maintenance
- Professional reporting standards
- Enterprise deployment readiness

## 📊 Key Insights

- **Revenue Leakage Detected**: $115,000 estimated loss from 23 unbilled services
- **Data Coverage**: 40 customers (ORG001-ORG040) with complete billing analysis
- **Agent Intelligence**: AI-powered inter-agent communication and coordination
- **Format Flexibility**: Supports multiple output formats based on user queries
- **Real-time Analytics**: Live dashboard with KPIs and interactive visualizations

---

**Powered by Google Gemini AI + Multi-Agent Architecture**
*Revenue Assurance AI - Intelligent Multi-Agent Revenue Protection* 