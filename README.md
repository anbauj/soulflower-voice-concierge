# 🌿 Soulflower D2C Inbound Voice AI Customer Support & Order Concierge

> **Autonomous Voice AI & n8n Sales Operations Hub for D2C E-Commerce**  
> **Tech Stack:** Vapi.ai (Voice AI) • n8n (Workflow Orchestration) • Google Gemini 2.0 Flash • Python (FastAPI) • Tailwind CSS Telemetry Hub  
> **Repository:** [https://github.com/anbauj/soulflower-voice-concierge](https://github.com/anbauj/soulflower-voice-concierge)

[![Python 3.10+](https://img.shields.io/badge/python-3.10+-blue.svg)](https://www.python.org/downloads/)
[![n8n Workflow](https://img.shields.io/badge/n8n-Event--Driven-FF6D5A.svg)](https://n8n.io/)
[![Vapi.ai](https://img.shields.io/badge/Vapi.ai-Voice%20AI-5B21B6.svg)](https://vapi.ai/)
[![Gemini 2.0 Flash](https://img.shields.io/badge/Gemini-2.0%20Flash-4285F4.svg)](https://ai.google.dev/)
[![FastAPI](https://img.shields.io/badge/FastAPI-0.110+-009688.svg)](https://fastapi.tiangolo.com/)

---

## 📸 Platform Telemetry & Architecture

### Live Operations Command Center
![Soulflower AI Operations Dashboard](docs/images/dashboard-telemetry.jpg)

### Vapi.ai Webhook Tool-Call Simulator & RAG Telemetry
![Vapi Webhook Simulator](docs/images/webhook-simulator.jpg)

---

## 🎯 Business Problem Solved for Soulflower

High-volume D2C personal care and clean-beauty brands handle thousands of repetitive inquiries daily across two critical operational bottlenecks:
1. **Post-Purchase Operations (WISMO & Order Management):** *"Where is my order?"*, *"Can I cancel before dispatch?"*, *"Can I update my address?"*, and dropped checkouts.
2. **Pre-Purchase Skincare/Haircare Consultations:** Customers asking how to dilute essential oils (e.g. Rosemary oil with Castor oil) or which serum is best for hair fall and dandruff.

This system introduces **"Aanya" — an Inbound Voice AI Concierge orchestrated via n8n and Python (FastAPI)** that:
* Resolves customer service queries with sub-350ms tool execution.
* Recovers abandoned checkouts via automated 10% UPI payment links (`SOULCARE10`).
* Converts hair/skin consultations into qualified WhatsApp sales leads.

---

## 🏗️ System Architecture

```mermaid
flowchart LR
    Caller["📞 Customer Call\n(Vapi.ai / Web Speech)"] -->|Audio Stream| Vapi["🤖 Vapi Voice Agent\n(Gemini 2.0 Flash)"]
    Vapi -->|POST Tool Call JSON| N8N["⚡ n8n Webhook Pipeline\n(/vapi-soulflower-webhook)"]
    N8N -->|Switch Node| Router{"Route Tool Call"}
    Router -->|check_order_status| API1["📦 GET /api/orders/{id}"]
    Router -->|recommend_products| API2["🌿 POST /api/products/recommend"]
    Router -->|modify_or_cancel_order| API3["✏️ POST /api/orders/action"]
    Router -->|capture_sales_lead| API4["🎯 POST /api/leads"]
    API1 & API2 & API3 & API4 --> Dash["📊 Live Operations Dashboard\n(http://localhost:8000)"]
    API1 & API2 & API3 & API4 -->|Formatted Vapi Result| N8N
    N8N -->|Spoken Voice Audio| Vapi
```

---

## ⚡ Core Features

1. **Real-Time Order Tracking (`check_order_status`)**
   - Retrieves live delivery status (`#SF-1042` to `#SF-1045`), courier tracking (Delhivery, BlueDart, XpressBees), AWB numbers, and warehouse dispatch notes.
2. **AI Clean-Beauty Consultation (`recommend_products`)**
   - Matches caller concerns against Soulflower's catalog (`Rosemary Essential Oil`, `Redensyl Serum`, `Castor Oil`, `Tea Tree Oil`, `Lavender Oil`, `Kumkumadi Soap`), returning carrier oil dilution ratios and cross-sell pairs.
3. **Zero-Touch Order Changes & Cart Recovery (`modify_or_cancel_order`)**
   - Cancels orders before warehouse dispatch (`#SF-1043`), updates delivery addresses, or applies `SOULCARE10` on dropped checkouts (`#SF-1045`) with instant UPI payment links.
4. **High-Intent Lead Capture (`capture_sales_lead`)**
   - Saves customer name, phone number, and hair/skin concerns directly into the sales pipeline and sends routine summaries via WhatsApp.
5. **Interactive Telemetry Command Center**
   - Full-stack UI styled in 60% Forged Carbon, 30% Titanium Silver, and 10% Modena Yellow featuring speech recognition, text-to-speech audio, and live tool payload inspection.

---

## 📂 Repository Structure

```text
soulflower-voice-concierge/
├── backend/
│   ├── main.py                # FastAPI server: Order & Product APIs, Vapi Webhook handler
│   ├── mock_data.py           # Authentic Soulflower SKU catalog, orders & leads
│   └── gemini_helper.py       # Gemini 2.0 Flash / Groq LLM wrapper with offline fallback
├── frontend/
│   └── index.html             # Live Operations Dashboard + Web Speech Voice Concierge
├── n8n/
│   └── soulflower_vapi_concierge_workflow.json  # Importable 9-node n8n workflow
├── vapi/
│   ├── assistant_config.json  # Vapi Assistant system prompt & 4 function tool schemas
│   └── VAPI_N8N_SETUP.md      # Step-by-step Vapi + n8n configuration guide
├── docs/
│   └── images/                # Dashboard & Webhook telemetry screenshots
├── .env.example
├── .gitignore
├── requirements.txt
└── README.md
```

---

## 🚀 Quickstart (Run Locally)

### 1. Clone the Repository
```bash
git clone https://github.com/anbauj/soulflower-voice-concierge.git
cd soulflower-voice-concierge
```

### 2. Install Dependencies
```bash
pip install -r requirements.txt
```

### 3. Start the Server & Live Dashboard
```bash
python -m uvicorn backend.main:app --host 0.0.0.0 --port 8000 --reload
```

### 4. Open the Command Center
Open **`http://localhost:8000`** in Chrome or Edge:
* Click the **🎙️ Mic button** (or use any instant voice prompt) to speak with **Aanya (Soulflower Voice AI)**.
* Watch the live Orders table, metrics, and execution logs update in real time.

### 5. Import n8n Workflow & Connect Vapi
* In n8n, go to **Workflows → Import from File** and select `n8n/soulflower_vapi_concierge_workflow.json`.
* Follow [`vapi/VAPI_N8N_SETUP.md`](vapi/VAPI_N8N_SETUP.md) to link Vapi.ai to your n8n webhook.

---

## 📄 License
This project is open-source under the [MIT License](LICENSE).
