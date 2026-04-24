# 👓 Lenskart Concierge

**Zero-Friction Multilingual In-Store AI** *Built for the 2026 Enterprise AI Hackathon*

Lenskart Concierge is a zero-download iOS App Clip that acts as an autonomous, multilingual store assistant. It combines the frictionless entry of Apple App Clips with a fully serverless AWS Bedrock AI backend, allowing walk-in customers to instantly query store catalogs and daily offers in their native language without downloading a 50MB app or navigating a clunky WhatsApp bot.

---

## 🏗 Architecture Diagram

```mermaid
graph TD
    subgraph iOS Client
        A[Customer Scans QR Code] --> B(iOS App Clip)
        B -->|URL Payload: ?region=UAE| C{SwiftUI Chat UI}
        C -->|Forces RTL Layout| C
    end

    subgraph AWS Cloud Backend
        C -->|REST API| D[API Gateway]
        D --> E(AWS Lambda Function)
        
        subgraph Real-Time Knowledge Base
            H[Streamlit CMS] -->|Manager Publishes| I[(AWS S3 Bucket)]
            I -->|store_config.json| E
            I -->|catalog.json| E
        end
        
        E -->|Context Injected Prompt| F[Amazon Bedrock Agent]
        F -->|Claude 3 Reasoning| F
        F -->|Native Arabic Translation| E
    end
    
    E -->|JSON Response| C
```

## 📂 Project Structure

* **`lenskart-concierge/`**
  * **`backend/`**
    * `lambda_function.py` — *Main serverless execution logic*
    * `requirements.txt` — *Python dependencies*
    * `.env.example` — *Environment variable template*
  * **`cms/`**
    * `cms_dashboard.py` — *Streamlit control center*
  * **`ios/`**
    * `LenskartConciergeClip/` — *Native SwiftUI App Clip source code*
  * `README.md`

## 🚀 Setup Instructions (Local Run)

The iOS App Clip is designed to run in Xcode. To run the backend and CMS locally, follow these steps (Requires Python 3.9+).

1. Clone and enter the directory:
```bash
git clone https://github.com/[YOUR-USERNAME]/lenskart-concierge.git
cd lenskart-concierge/cms
```

2. Install Dependencies:
```bash
pip install -r ../backend/requirements.txt
```

3. Run the CMS Dashboard:
```bash
streamlit run cms_dashboard.py
```

(The AWS Lambda function is serverless and deployed directly via the AWS Console using lambda_function.py).

## 🔐 Environment Variables
Do not hardcode your AWS credentials or Bedrock Agent IDs. Copy the .env.example file to .env and configure your parameters.

Ensure your local AWS CLI is configured (aws configure) or that the following variables are present in your environment for the Streamlit CMS to write to S3:

```env

AWS Credentials (For local CMS execution)
AWS_ACCESS_KEY_ID="your_access_key"
AWS_SECRET_ACCESS_KEY="your_secret_key"
AWS_DEFAULT_REGION="ap-south-1"

Project Specific Configs
S3_BUCKET_NAME="lenskart-hackathon-cms-demo"
BEDROCK_AGENT_ID="your_agent_id"
BEDROCK_AGENT_ALIAS_ID="your_alias_id"
```

## 🧪 Sample Inputs & Expected Outputs
Scenario: Customer in the UAE store scans the QR code. The payload ?region=UAE sets the app to Arabic RTL.

User Input (English): "What are the current offers on sunglasses?"

Lambda Context Injection: “System Context: Store is UAE. Active offers: Buy 1 Get 1 Free on Polarized Aviators. Respond only in Arabic.”

Agent Output (Arabic): "مرحبًا. لدينا حاليًا عرض خاص على نظارات الشمس 'Polarized Aviator'. إذا قمت بشراء واحدة، ستحصل على واحدة مجانًا."

UI Result: The iOS UI parses the Unicode sequence and renders the Arabic text natively in a chat bubble on the leading edge of the screen.