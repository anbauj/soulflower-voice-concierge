import os
import re
from datetime import datetime
from pathlib import Path
from typing import Dict, Any, List, Optional

import httpx
from dotenv import load_dotenv
from fastapi import FastAPI, HTTPException, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import HTMLResponse, JSONResponse
from pydantic import BaseModel

from backend.mock_data import PRODUCTS, ORDERS, SALES_LEADS, AGENT_LOGS
from backend.gemini_helper import generate_ai_consultation

load_dotenv()

app = FastAPI(
    title="Soulflower AI Voice Concierge & n8n Automation API",
    description="Backend API for Soulflower D2C Inbound Voice AI Agent (Vapi + n8n + Gemini)",
    version="1.0.0"
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

FRONTEND_PATH = Path(__file__).resolve().parent.parent / "frontend" / "index.html"


# ---------------------------
# Helper Utilities
# ---------------------------
def normalize_order_id(raw_id: str) -> str:
    if not raw_id:
        return ""
    cleaned = raw_id.strip().upper().replace("#", "").replace(" ", "")
    if cleaned.isdigit():
        return f"SF-{cleaned}"
    if not cleaned.startswith("SF-") and "10" in cleaned:
        digits = "".join(filter(str.isdigit, cleaned))
        if digits:
            return f"SF-{digits}"
    return cleaned


def add_agent_log(source: str, tool_name: str, arguments: Dict[str, Any], summary: str, status: str = "SUCCESS"):
    AGENT_LOGS.insert(
        0,
        {
            "id": f"LOG-{100 + len(AGENT_LOGS)}",
            "timestamp": datetime.now().strftime("%H:%M:%S"),
            "source": source,
            "tool_name": tool_name,
            "arguments": arguments,
            "summary": summary,
            "status": status
        }
    )


def match_products_by_concern(concern_query: str) -> List[Dict[str, Any]]:
    query_lower = concern_query.lower()
    scored = []
    for product in PRODUCTS:
        score = 0
        for c in product["concerns"]:
            if c in query_lower or any(word in query_lower for word in c.split()):
                score += 2
        if any(word in product["name"].lower() for word in query_lower.split() if len(word) > 3):
            score += 3
        if score > 0:
            scored.append((score, product))

    scored.sort(key=lambda x: x[0], reverse=True)
    matched = [item[1] for item in scored[:2]]
    if not matched:
        # Default to flagship Rosemary Essential Oil + Redensyl Serum
        matched = [PRODUCTS[0], PRODUCTS[1]]
    return matched


# ---------------------------
# Pydantic Schemas
# ---------------------------
class OrderActionRequest(BaseModel):
    order_id: str
    action: str  # "cancel", "update_address", "send_payment_link", "priority_dispatch"
    reason: Optional[str] = "Requested via Voice AI Concierge"
    new_address: Optional[str] = None
    source: Optional[str] = "n8n Workflow"


class ProductRecommendationRequest(BaseModel):
    concern: str
    customer_name: Optional[str] = None
    gemini_api_key: Optional[str] = None
    groq_api_key: Optional[str] = None
    source: Optional[str] = "n8n Workflow"


class LeadCaptureRequest(BaseModel):
    customer_name: str
    phone: str
    concern: str
    recommended_products: Optional[str] = "Soulflower Rosemary Hair Growth Combo"
    source: Optional[str] = "Vapi + n8n Workflow"


class ConciergeChatRequest(BaseModel):
    message: str
    gemini_api_key: Optional[str] = None
    groq_api_key: Optional[str] = None
    n8n_webhook_url: Optional[str] = None


# ---------------------------
# Core Business Logic Functions
# ---------------------------
def execute_check_order(order_id_raw: str, source: str = "n8n Workflow") -> Dict[str, Any]:
    norm_id = normalize_order_id(order_id_raw)
    order = ORDERS.get(norm_id)

    # Also allow lookup by phone number digits
    if not order:
        digits = "".join(filter(str.isdigit, order_id_raw))
        if len(digits) >= 4:
            for o in ORDERS.values():
                if digits in o["phone"]:
                    order = o
                    norm_id = o["order_id"]
                    break

    if not order:
        msg = (
            f"I couldn't find an order matching '{order_id_raw}'. "
            f"Valid active demo order IDs are SF-1042, SF-1043, SF-1044, and SF-1045."
        )
        add_agent_log(source, "check_order_status", {"order_id": order_id_raw}, msg, "NOT_FOUND")
        return {"found": False, "order_id": norm_id, "voice_response": msg}

    items_str = ", ".join([f"{i['qty']}x {i['name']}" for i in order["items"]])
    voice_msg = (
        f"Order {order['order_id']} for {order['customer_name']} ({items_str}) is currently '{order['status']}'. "
        f"Location: {order['current_location']} via {order['courier']}. "
        f"Estimated delivery: {order['estimated_delivery']}."
    )
    add_agent_log(
        source,
        "check_order_status",
        {"order_id": order["order_id"]},
        f"Order {order['order_id']} ({order['customer_name']}): {order['status']} - {order['current_location']}",
        "SUCCESS"
    )
    return {
        "found": True,
        "order": order,
        "voice_response": voice_msg
    }


def execute_order_action(req: OrderActionRequest) -> Dict[str, Any]:
    norm_id = normalize_order_id(req.order_id)
    order = ORDERS.get(norm_id)
    if not order:
        msg = f"Sorry, I could not find order {req.order_id} to perform '{req.action}'."
        add_agent_log(req.source or "n8n Workflow", "modify_or_cancel_order", req.model_dump(), msg, "NOT_FOUND")
        return {"success": False, "voice_response": msg}

    action_lower = req.action.lower()
    if "cancel" in action_lower:
        if order["status"] == "Delivered":
            msg = (
                f"Order {norm_id} has already been delivered, so it cannot be cancelled. "
                f"However, I can initiate a replacement or quality support ticket for you."
            )
            add_agent_log(req.source or "n8n Workflow", "modify_or_cancel_order", req.model_dump(), msg, "WARN")
            return {"success": False, "order": order, "voice_response": msg}

        order["status"] = "Cancelled via Voice AI"
        order["estimated_delivery"] = "Cancelled"
        order["notes"] = f"Cancelled by customer via Voice Concierge. Reason: {req.reason}"
        msg = (
            f"I have successfully cancelled your order {norm_id} for {order['customer_name']}. "
            f"If you paid via UPI or card, your refund of Rs. {order['total_amount_inr']} has been initiated."
        )
        add_agent_log(req.source or "n8n Workflow", "modify_or_cancel_order", req.model_dump(), msg, "SUCCESS")
        return {"success": True, "order": order, "voice_response": msg}

    elif "address" in action_lower and req.new_address:
        old_addr = order["address"]
        order["address"] = req.new_address
        order["notes"] = f"Address updated via Voice AI from '{old_addr}' to '{req.new_address}'."
        msg = f"Got it! I have updated the delivery address for order {norm_id} to: {req.new_address}."
        add_agent_log(req.source or "n8n Workflow", "modify_or_cancel_order", req.model_dump(), msg, "SUCCESS")
        return {"success": True, "order": order, "voice_response": msg}

    elif "payment" in action_lower or "recover" in action_lower or "discount" in action_lower:
        order["status"] = "Payment Link Sent (10% Off Applied)"
        order["total_amount_inr"] = int(order["total_amount_inr"] * 0.9)
        order["notes"] = "Sent instant WhatsApp UPI checkout link with SOULCARE10 (10% discount) via n8n."
        msg = (
            f"I've applied a 10% discount (code SOULCARE10) to order {norm_id}, bringing your total to "
            f"Rs. {order['total_amount_inr']}, and sent an instant UPI checkout link to {order['phone']}."
        )
        add_agent_log(req.source or "n8n Workflow", "modify_or_cancel_order", req.model_dump(), msg, "SUCCESS")
        return {"success": True, "order": order, "voice_response": msg}

    else:
        order["notes"] = f"Customer requested '{req.action}': {req.reason}"
        msg = f"I have logged your request ('{req.action}') on order {norm_id} and alerted our Marol dispatch team."
        add_agent_log(req.source or "n8n Workflow", "modify_or_cancel_order", req.model_dump(), msg, "SUCCESS")
        return {"success": True, "order": order, "voice_response": msg}


# ---------------------------
# API Routes
# ---------------------------
@app.get("/", response_class=HTMLResponse)
async def serve_dashboard():
    if FRONTEND_PATH.exists():
        return HTMLResponse(content=FRONTEND_PATH.read_text(encoding="utf-8"))
    return HTMLResponse(content="<h1>Soulflower Backend Running</h1>")


@app.get("/api/dashboard")
async def get_dashboard_state():
    orders_list = list(ORDERS.values())
    active_orders = sum(1 for o in orders_list if "Cancelled" not in o["status"])
    recovered_carts = sum(1 for o in orders_list if "10% Off" in o["status"]) + len(SALES_LEADS)
    return {
        "company": "Soulflower (Marol Andheri, Mumbai)",
        "metrics": {
            "total_orders": len(orders_list),
            "active_orders": active_orders,
            "leads_captured": len(SALES_LEADS),
            "automations_executed": len(AGENT_LOGS),
            "estimated_revenue_saved_inr": recovered_carts * 850
        },
        "orders": orders_list,
        "products": PRODUCTS,
        "leads": SALES_LEADS,
        "logs": AGENT_LOGS[:25]
    }


@app.get("/api/orders/{order_id}")
async def api_get_order(order_id: str, source: str = "n8n HTTP Node"):
    return execute_check_order(order_id, source=source)


@app.post("/api/orders/action")
async def api_order_action(req: OrderActionRequest):
    return execute_order_action(req)


@app.post("/api/products/recommend")
async def api_recommend_products(req: ProductRecommendationRequest):
    matched = match_products_by_concern(req.concern)
    spoken_advice = await generate_ai_consultation(
        user_query=req.concern,
        matched_products=matched,
        gemini_api_key=req.gemini_api_key or "",
        groq_api_key=req.groq_api_key or ""
    )
    add_agent_log(
        req.source or "n8n Workflow",
        "recommend_products",
        {"concern": req.concern},
        f"Recommended {', '.join(p['name'] for p in matched)}",
        "SUCCESS"
    )
    return {
        "concern": req.concern,
        "recommended_products": matched,
        "discount_code": "SOULCARE10",
        "voice_response": spoken_advice
    }


@app.post("/api/leads")
async def api_capture_lead(req: LeadCaptureRequest):
    new_lead = {
        "lead_id": f"LD-{901 + len(SALES_LEADS)}",
        "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        "customer_name": req.customer_name,
        "phone": req.phone,
        "concern": req.concern,
        "recommended_products": req.recommended_products,
        "discount_code_issued": "SOULCARE10",
        "intent_score": "High (95%)",
        "source": req.source or "Vapi + n8n Workflow",
        "follow_up_status": "WhatsApp Catalog + SOULCARE10 Sent via n8n"
    }
    SALES_LEADS.insert(0, new_lead)
    voice_msg = (
        f"Thank you {req.customer_name}! I've sent your personalized Soulflower routine and "
        f"a 10% discount code (SOULCARE10) to your WhatsApp number {req.phone}."
    )
    add_agent_log(
        req.source or "n8n Workflow",
        "capture_sales_lead",
        {"customer_name": req.customer_name, "phone": req.phone, "concern": req.concern},
        f"Captured high-intent lead {req.customer_name} ({req.phone}) & triggered WhatsApp coupon.",
        "SUCCESS"
    )
    return {
        "success": True,
        "lead": new_lead,
        "voice_response": voice_msg
    }


# ---------------------------
# Direct Vapi Webhook Endpoint (Also used by n8n or Vapi Server URL)
# ---------------------------
@app.post("/api/vapi/webhook")
async def vapi_tool_call_webhook(request: Request):
    """
    Handles exact Vapi.ai Server URL 'tool-calls' webhook format:
    {
      "message": {
        "type": "tool-calls",
        "toolCalls": [
          {
            "id": "call_abc123",
            "type": "function",
            "function": {
              "name": "check_order_status",
              "arguments": { "order_id": "SF-1042" }
            }
          }
        ]
      }
    }
    Returns exact Vapi response format:
    {
      "results": [
        { "toolCallId": "call_abc123", "result": "..." }
      ]
    }
    """
    body = await request.json()
    message = body.get("message", body)
    tool_calls = message.get("toolCalls") or message.get("toolCallList") or []

    # Support single direct tool call testing as well
    if not tool_calls and "tool_name" in body:
        tool_calls = [
            {
                "id": body.get("toolCallId", "test_call_001"),
                "function": {
                    "name": body["tool_name"],
                    "arguments": body.get("arguments", {})
                }
            }
        ]

    results = []
    for tc in tool_calls:
        call_id = tc.get("id", "call_default")
        fn = tc.get("function", {})
        fn_name = fn.get("name", "")
        args = fn.get("arguments", {})
        if isinstance(args, str):
            import json
            try:
                args = json.loads(args)
            except Exception:
                args = {}

        if fn_name == "check_order_status":
            res = execute_check_order(str(args.get("order_id", "SF-1042")), source="Vapi Webhook")
            results.append({"toolCallId": call_id, "result": res["voice_response"]})

        elif fn_name == "recommend_products":
            concern = str(args.get("concern", "hair fall"))
            matched = match_products_by_concern(concern)
            spoken = await generate_ai_consultation(concern, matched)
            add_agent_log(
                "Vapi Webhook",
                "recommend_products",
                {"concern": concern},
                f"Recommended {', '.join(p['name'] for p in matched)}",
                "SUCCESS"
            )
            results.append({"toolCallId": call_id, "result": spoken})

        elif fn_name == "modify_or_cancel_order":
            action_req = OrderActionRequest(
                order_id=str(args.get("order_id", "SF-1043")),
                action=str(args.get("action", "cancel")),
                reason=str(args.get("reason", "Customer requested on Vapi call")),
                new_address=args.get("new_address"),
                source="Vapi Webhook"
            )
            res = execute_order_action(action_req)
            results.append({"toolCallId": call_id, "result": res["voice_response"]})

        elif fn_name == "capture_sales_lead":
            lead_req = LeadCaptureRequest(
                customer_name=str(args.get("customer_name", "Valued Customer")),
                phone=str(args.get("phone", "+919800000000")),
                concern=str(args.get("concern", "Hair & Scalp Care")),
                recommended_products=str(args.get("recommended_products", "Soulflower Rosemary Essential Oil")),
                source="Vapi Webhook"
            )
            res = await api_capture_lead(lead_req)
            results.append({"toolCallId": call_id, "result": res["voice_response"]})

        else:
            results.append({
                "toolCallId": call_id,
                "result": "I'm connected to Soulflower's order and product system. How can I help you today?"
            })

    return JSONResponse(content={"results": results})


# ---------------------------
# Built-in Interactive Voice/Chat Concierge Simulator
# ---------------------------
@app.post("/api/concierge/chat")
async def interactive_concierge_chat(req: ConciergeChatRequest):
    """
    Allows the user to speak or type directly in the browser dashboard and triggers the exact same
    tool-calling logic (plus optional forwarding to an external n8n webhook if provided).
    """
    text = req.message.strip()
    lower = text.lower()

    # 1. Detect Order ID if mentioned (e.g. 1042, SF-1043, etc.)
    order_match = re.search(r"(?:sf-?)?(104[2-5])", lower)
    detected_order_id = f"SF-{order_match.group(1)}" if order_match else None

    # 2. Check if user wants to cancel or update address or recover payment
    if any(k in lower for k in ["cancel", "change address", "update address", "payment link", "discount link"]):
        target_id = detected_order_id or "SF-1043"
        if "cancel" in lower:
            action = "cancel"
        elif "address" in lower:
            action = "update_address"
        else:
            action = "send_payment_link"

        res = execute_order_action(
            OrderActionRequest(
                order_id=target_id,
                action=action,
                reason=text,
                new_address="bandra" in lower and "Tower B, Linking Road, Bandra West, Mumbai" or "Updated Customer Address, Mumbai",
                source="Browser Voice Concierge"
            )
        )
        return {
            "tool_triggered": "modify_or_cancel_order",
            "reply": res["voice_response"],
            "data": res
        }

    # 3. Check if user is asking about order tracking / status
    if detected_order_id or any(k in lower for k in ["where is my order", "track", "order status", "delivery", "shipped"]):
        target_id = detected_order_id or "SF-1042"
        res = execute_check_order(target_id, source="Browser Voice Concierge")
        return {
            "tool_triggered": "check_order_status",
            "reply": res["voice_response"],
            "data": res
        }

    # 4. Check if user is sharing phone number / lead capture
    phone_match = re.search(r"(\+?91[\s-]?\d{10}|\b\d{10}\b)", text)
    if phone_match or any(k in lower for k in ["whatsapp me", "send me the coupon", "my number is", "call me back"]):
        phone = phone_match.group(1) if phone_match else "+919820554433"
        res = await api_capture_lead(
            LeadCaptureRequest(
                customer_name="Live Demo Caller",
                phone=phone,
                concern=text,
                recommended_products="Soulflower Rosemary Essential Oil + Redensyl Serum",
                source="Browser Voice Concierge"
            )
        )
        return {
            "tool_triggered": "capture_sales_lead",
            "reply": res["voice_response"],
            "data": res
        }

    # 5. Otherwise, run Product Recommendation & AI Consultation
    matched = match_products_by_concern(text)
    spoken = await generate_ai_consultation(
        user_query=text,
        matched_products=matched,
        gemini_api_key=req.gemini_api_key or "",
        groq_api_key=req.groq_api_key or ""
    )
    add_agent_log(
        "Browser Voice Concierge",
        "recommend_products",
        {"concern": text},
        f"AI Consultation: recommended {', '.join(p['name'] for p in matched)}",
        "SUCCESS"
    )
    return {
        "tool_triggered": "recommend_products",
        "reply": spoken,
        "data": {"recommended_products": matched}
    }


@app.post("/api/reset-demo")
async def reset_demo_state():
    """Resets orders to their initial state for clean demo takes."""
    ORDERS["SF-1043"]["status"] = "Processing at Warehouse"
    ORDERS["SF-1043"]["estimated_delivery"] = "3 Days"
    ORDERS["SF-1043"]["notes"] = "Order confirmed. Eligible for address modification or cancellation before dispatch."
    ORDERS["SF-1045"]["status"] = "Payment Pending / Abandoned Checkout"
    ORDERS["SF-1045"]["total_amount_inr"] = 1219
    add_agent_log("System", "reset_demo", {}, "Reset demo order states for fresh recording.", "SUCCESS")
    return {"status": "ok"}


if __name__ == "__main__":
    import uvicorn
    port = int(os.getenv("PORT", "8000"))
    uvicorn.run("backend.main:app", host="0.0.0.0", port=port, reload=True)
