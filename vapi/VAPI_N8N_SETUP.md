# Step-by-Step Guide: Connecting Vapi.ai + n8n + Soulflower Live Dashboard

This guide walks you through setting up the **n8n workflow** and **Vapi.ai Voice Assistant** in under 5 minutes.

---

## Step 1: Start the Soulflower Backend & Live Dashboard

From the project root (`soulflower-voice-concierge/`):

```bash
python -m uvicorn backend.main:app --host 0.0.0.0 --port 8000 --reload
```

Open **`http://localhost:8000`** in your browser.
> **Tip:** You can immediately test the Voice Concierge and Vapi Webhook JSON payloads directly inside the browser dashboard even before connecting n8n or Vapi!

---

## Step 2: Import the Workflow into n8n

1. Open your n8n instance (local `npx n8n` at `http://localhost:5678` or n8n Cloud).
2. Click **Add Workflow** -> click the **`...` menu** (top right) -> **Import from File**.
3. Select `n8n/soulflower_vapi_concierge_workflow.json`.
4. You will see the complete 9-node pipeline:
   - **`Vapi Tool Call Webhook`** (`POST /webhook/vapi-soulflower-webhook`)
   - **`Parse Vapi Tool Payload`** (Extracts `toolCallId`, `toolName`, and `args`)
   - **`Route by Tool Name`** (Routes between `check_order_status`, `recommend_products`, `modify_or_cancel_order`, and `capture_sales_lead`)
   - **4 HTTP Request Nodes** (Connected to `http://localhost:8000/api/...`)
   - **`Format Vapi Tool Response`** -> **`Respond to Vapi Webhook`**
5. Toggle the workflow to **Active** (top right) and copy the **Production Webhook URL**.
   *(If running n8n locally and calling from cloud Vapi.ai, expose n8n using `ngrok http 5678` or Cloudflare Tunnel).*

---

## Step 3: Configure Your Vapi.ai Assistant

1. Log in to [dashboard.vapi.ai](https://dashboard.vapi.ai).
2. Create a new Assistant named **`Aanya - Soulflower D2C Voice Concierge`**.
3. **Model Settings**:
   - **Provider**: `Google` (`gemini-2.0-flash`) or `Groq` (`llama-3.3-70b-versatile`)
   - **First Message** & **System Prompt**: Copy directly from [`vapi/assistant_config.json`](./assistant_config.json).
4. **Tools Setup**:
   - In Vapi's **Tools** tab, create the 4 function tools defined in `vapi/assistant_config.json`:
     1. `check_order_status`
     2. `recommend_products`
     3. `modify_or_cancel_order`
     4. `capture_sales_lead`
   - Set the **Server URL** on each tool (or in Assistant -> Server URL) to your **n8n Webhook URL**:
     - `https://<your-ngrok-or-n8n-domain>/webhook/vapi-soulflower-webhook`
     - *(Or point directly to `https://<your-ngrok-domain>/api/vapi/webhook` if testing without n8n in the middle).*
5. Click **Talk to Assistant** in Vapi while keeping **`http://localhost:8000`** open side-by-side!
