INTENTS = [
    "GENERAL_OVERVIEW",
    "PAYMENT_FAILURE",
    "REVENUE_ANALYSIS",
    "RISK_ANALYSIS",
    "CUSTOMER_ANALYSIS",
    "REPORT_GENERATION"
]


COMPONENT_REGISTRY = [

    {
        "id": "overview_metrics",
        "title": "Business Overview",
        "type": "metrics",
        "data_source": "overview",
        "size": "full",
        "relevance": {
            "GENERAL_OVERVIEW": 100,
            "PAYMENT_FAILURE": 60,
            "REVENUE_ANALYSIS": 80,
            "RISK_ANALYSIS": 60,
            "CUSTOMER_ANALYSIS": 50,
            "REPORT_GENERATION": 85
        }
    },

    {
        "id": "revenue_chart",
        "title": "Revenue Trends",
        "type": "line_chart",
        "data_source": "revenue",
        "size": "large",
        "relevance": {
            "GENERAL_OVERVIEW": 90,
            "PAYMENT_FAILURE": 20,
            "REVENUE_ANALYSIS": 100,
            "RISK_ANALYSIS": 15,
            "CUSTOMER_ANALYSIS": 40,
            "REPORT_GENERATION": 80
        }
    },

    {
        "id": "failure_distribution",
        "title": "Payment Failure Distribution",
        "type": "bar_chart",
        "data_source": "failures",
        "size": "large",
        "relevance": {
            "GENERAL_OVERVIEW": 75,
            "PAYMENT_FAILURE": 100,
            "REVENUE_ANALYSIS": 30,
            "RISK_ANALYSIS": 55,
            "CUSTOMER_ANALYSIS": 15,
            "REPORT_GENERATION": 70
        }
    },

    {
        "id": "root_cause_analysis",
        "title": "Payment Error Analysis",
        "type": "table",
        "data_source": "failures",
        "size": "full",
        "relevance": {
            "GENERAL_OVERVIEW": 35,
            "PAYMENT_FAILURE": 98,
            "REVENUE_ANALYSIS": 15,
            "RISK_ANALYSIS": 50,
            "CUSTOMER_ANALYSIS": 10,
            "REPORT_GENERATION": 60
        }
    },

    {
        "id": "risk_transactions",
        "title": "High-Risk Transactions",
        "type": "table",
        "data_source": "risk",
        "size": "full",
        "relevance": {
            "GENERAL_OVERVIEW": 65,
            "PAYMENT_FAILURE": 45,
            "REVENUE_ANALYSIS": 15,
            "RISK_ANALYSIS": 100,
            "CUSTOMER_ANALYSIS": 20,
            "REPORT_GENERATION": 70
        }
    },

    {
        "id": "top_customers",
        "title": "Top Customers",
        "type": "bar_chart",
        "data_source": "customers",
        "size": "large",
        "relevance": {
            "GENERAL_OVERVIEW": 70,
            "PAYMENT_FAILURE": 15,
            "REVENUE_ANALYSIS": 75,
            "RISK_ANALYSIS": 20,
            "CUSTOMER_ANALYSIS": 100,
            "REPORT_GENERATION": 80
        }
    },

    {
        "id": "customer_details",
        "title": "Customer Spending Details",
        "type": "table",
        "data_source": "customers",
        "size": "full",
        "relevance": {
            "GENERAL_OVERVIEW": 35,
            "PAYMENT_FAILURE": 10,
            "REVENUE_ANALYSIS": 55,
            "RISK_ANALYSIS": 15,
            "CUSTOMER_ANALYSIS": 95,
            "REPORT_GENERATION": 65
        }
    },

    {
        "id": "recent_transactions",
        "title": "Recent Transactions",
        "type": "table",
        "data_source": "transactions",
        "size": "full",
        "relevance": {
            "GENERAL_OVERVIEW": 85,
            "PAYMENT_FAILURE": 55,
            "REVENUE_ANALYSIS": 60,
            "RISK_ANALYSIS": 60,
            "CUSTOMER_ANALYSIS": 50,
            "REPORT_GENERATION": 90
        }
    },

    {
        "id": "report_export",
        "title": "Report Builder",
        "type": "report",
        "data_source": "transactions",
        "size": "full",
        "relevance": {
            "GENERAL_OVERVIEW": 20,
            "PAYMENT_FAILURE": 30,
            "REVENUE_ANALYSIS": 40,
            "RISK_ANALYSIS": 30,
            "CUSTOMER_ANALYSIS": 30,
            "REPORT_GENERATION": 100
        }
    }
]