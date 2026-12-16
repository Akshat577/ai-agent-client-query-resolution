from typing import Dict, List

KNOWLEDGE_DOCUMENTS: List[Dict[str, str]] = [
    {
        "id": "doc_sla_001",
        "title": "Enterprise Service Level Agreement (SLA) & Uptime Commitments",
        "section": "Section 4: Service Level Guarantees",
        "source_url": "https://internal.enterprise.org/docs/legal/sla-policy.pdf#page=4",
        "content": (
            "4.1 Uptime Commitment: The Service Provider commits to providing 99.95% monthly availability across all production APIs and web dashboards.\n"
            "4.2 Credit Schedule: In the event monthly availability falls between 99.0% and 99.95%, client is eligible for a 10% invoice credit. "
            "For availability below 99.0%, a 25% invoice credit applies.\n"
            "4.3 Severity Classifications & Response Times:\n"
            "- Severity 1 (Critical): Total outage or catastrophic data loss. Response target within 15 minutes; 24/7 dedicated engineering bridge.\n"
            "- Severity 2 (Major): Core feature severely degraded without workaround. Response within 2 business hours.\n"
            "- Severity 3 (Minor): Non-critical defect or informational query. Response within 8 business hours."
        )
    },
    {
        "id": "doc_api_002",
        "title": "API Authentication, OAuth2 Tokens & Rate Limits",
        "section": "Section 2.1: Developer Integration Guidelines",
        "source_url": "https://internal.enterprise.org/docs/api/v2/authentication.html",
        "content": (
            "API Authentication is enforced via Bearer JWT tokens passed in the Authorization header. "
            "Tokens are obtained via the /oauth/token endpoint using client_credentials grant type and expire after 3600 seconds (1 hour).\n"
            "Rate Limits by Tier:\n"
            "- Enterprise Gold: 10,000 requests per minute with burst capacity up to 15,000 req/min.\n"
            "- Enterprise Standard: 2,500 requests per minute.\n"
            "- Developer Sandbox: 100 requests per minute.\n"
            "When rate limits are exceeded, the API returns HTTP 429 (Too Many Requests) with a 'Retry-After' header indicating backoff in seconds."
        )
    },
    {
        "id": "doc_billing_003",
        "title": "Billing Cycles, Invoicing & Wire Transfer Procedures",
        "section": "Section 6: Commercial & Payment Terms",
        "source_url": "https://internal.enterprise.org/docs/finance/billing-faq.pdf",
        "content": (
            "6.1 Invoicing Cycle: Invoices are generated electronically on the 1st of each calendar month for the preceding month's consumption.\n"
            "6.2 Payment Terms: Standard terms are Net-30 days from invoice issue date. Supported payment methods include Japanese Domestic Bank Wire (Furikomi), "
            "SWIFT International Wire Transfer, and corporate SEPA.\n"
            "6.3 Tax Withholding: Japanese Consumption Tax (10%) is applied where legally applicable. Tax exemption certificates must be renewed annually."
        )
    },
    {
        "id": "doc_security_004",
        "title": "Data Protection, ISO 27001 & Compliance Standards",
        "section": "Section 8: Information Security & Data Residency",
        "source_url": "https://internal.enterprise.org/docs/security/compliance-overview.pdf",
        "content": (
            "8.1 Data Encryption: All customer data is encrypted in transit using TLS 1.3 and at rest using AES-256 with customer-managed or AWS KMS keys.\n"
            "8.2 Regional Data Residency: Asia-Pacific client databases are hosted within Tokyo (ap-northeast-1) or Hyderabad/Mumbai (ap-south-1) regions.\n"
            "8.3 Audit Certifications: The platform maintains annual ISO/IEC 27001:2022, SOC 2 Type II, and GDPR compliance audits. SOC 3 reports are available upon NDA."
        )
    },
    {
        "id": "doc_orders_005",
        "title": "Hardware Order Fulfillment & International Customs Clearance",
        "section": "Section 3: Supply Chain Operations",
        "source_url": "https://internal.enterprise.org/docs/ops/logistics-dispatch-guide.pdf",
        "content": (
            "3.1 Order Processing: Pre-configured IoT hardware gateway orders are assembled and calibrated within 48 business hours.\n"
            "3.2 International Air Freight: Shipments between India and Japan are routed via certified air logistics carriers (BlueDart / DHL Express / Yamato Transport).\n"
            "3.3 Tracking & Notifications: Real-time GPS tracking and customs status updates are pushed automatically to the client portal and via automated status webhooks."
        )
    }
]
