from datetime import datetime, timedelta
from typing import Dict, List, Any

# Authentic Soulflower Product Catalog (Farm-to-Face Personal Care & Aromatherapy)
PRODUCTS: List[Dict[str, Any]] = [
    {
        "sku": "SF-OIL-ROSEMARY-30",
        "name": "Soulflower 100% Pure Rosemary Essential Oil (30ml)",
        "category": "Hair Growth & Scalp Care",
        "price_inr": 650,
        "discounted_price_inr": 520,
        "stock": 142,
        "concerns": ["hair fall", "hair thinning", "dandruff", "slow hair growth", "alopecia"],
        "key_ingredients": ["100% Pure Steam-Distilled Rosmarinus Officinalis (Rosemary) Leaf Oil"],
        "usage_instructions": "Mix 4-5 drops with 2 tablespoons of Soulflower Coldpressed Castor or Coconut Carrier Oil. Massage gently into scalp and leave for at least 2 hours before washing.",
        "upsell_pair": "Soulflower Coldpressed Castor Carrier Oil (225ml)"
    },
    {
        "sku": "SF-SERUM-REDENSYL-30",
        "name": "Soulflower Rosemary Redensyl Hair Growth Serum (30ml)",
        "category": "Advanced Hair Care",
        "price_inr": 850,
        "discounted_price_inr": 699,
        "stock": 88,
        "concerns": ["bald patches", "severe hair fall", "hair thinning", "non-greasy daily care", "receding hairline"],
        "key_ingredients": ["3% Redensyl", "Rosemary Extract", "MelanoGray", "Rice Water", "Chia Seed"],
        "usage_instructions": "Spray directly onto clean dry scalp every night. No oiliness and no rinse required.",
        "upsell_pair": "Soulflower Scalp Massager Brush"
    },
    {
        "sku": "SF-OIL-CASTOR-225",
        "name": "Soulflower Coldpressed Castor Carrier Oil (225ml)",
        "category": "Carrier Oils & Lash/Brow Care",
        "price_inr": 350,
        "discounted_price_inr": 295,
        "stock": 210,
        "concerns": ["dry scalp", "split ends", "thin eyebrows", "sparse eyelashes", "dry skin"],
        "key_ingredients": ["100% Pure Coldpressed Ricinus Communis (Castor) Seed Oil"],
        "usage_instructions": "Use as a base carrier oil with Rosemary or Tea Tree Essential Oil, or apply a drop directly to eyebrows and eyelashes overnight.",
        "upsell_pair": "Soulflower 100% Pure Rosemary Essential Oil (30ml)"
    },
    {
        "sku": "SF-OIL-TEATREE-30",
        "name": "Soulflower Australian Tea Tree Essential Oil (30ml)",
        "category": "Acne & Dandruff Control",
        "price_inr": 650,
        "discounted_price_inr": 520,
        "stock": 94,
        "concerns": ["acne", "pimples", "fungal dandruff", "itchy scalp", "oily skin", "blemishes"],
        "key_ingredients": ["100% Pure Melaleuca Alternifolia (Tea Tree) Oil"],
        "usage_instructions": "Dilute 2-3 drops in Jojoba oil or Aloe Vera gel for acne spot treatment, or mix into shampoo for itchy dandruff-prone scalp.",
        "upsell_pair": "Soulflower Tea Tree Scalp Anti-Dandruff Oil"
    },
    {
        "sku": "SF-OIL-LAVENDER-30",
        "name": "Soulflower High Altitude Lavender Essential Oil (30ml)",
        "category": "Aromatherapy & Stress Relief",
        "price_inr": 600,
        "discounted_price_inr": 480,
        "stock": 115,
        "concerns": ["stress", "insomnia", "sleep issues", "anxiety", "skin redness", "relaxation"],
        "key_ingredients": ["100% Pure Lavandula Angustifolia (Lavender) Flower Oil"],
        "usage_instructions": "Add 5-6 drops to an aroma diffuser before bedtime or 2 drops onto your pillow for deep sleep.",
        "upsell_pair": "Soulflower Ceramic Aroma Diffuser"
    },
    {
        "sku": "SF-SOAP-KUMKUMADI-150",
        "name": "Soulflower Kumkumadi Youth Glow Handmade Soap (150g)",
        "category": "Skin Brightening & Bath Care",
        "price_inr": 400,
        "discounted_price_inr": 320,
        "stock": 67,
        "concerns": ["dull skin", "tanning", "pigmentation", "uneven skin tone", "dark spots"],
        "key_ingredients": ["Saffron", "Kumkumadi Tailam", "Turmeric", "Almond Oil", "Shea Butter"],
        "usage_instructions": "Lather gently on face and body during bath. Rinse thoroughly with lukewarm water.",
        "upsell_pair": "Soulflower Kumkumadi Face Wash"
    }
]

# Realistic D2C Orders Database
ORDERS: Dict[str, Dict[str, Any]] = {
    "SF-1042": {
        "order_id": "SF-1042",
        "customer_name": "Priya Sharma",
        "phone": "+919820112233",
        "city": "Mumbai, Maharashtra",
        "status": "In Transit",
        "courier": "Delhivery Express",
        "awb_number": "DLV884920194",
        "current_location": "Marol Andheri Sorting Hub, Mumbai",
        "estimated_delivery": "Tomorrow by 6:00 PM",
        "payment_mode": "Prepaid (UPI)",
        "total_amount_inr": 815,
        "items": [
            {"name": "Soulflower 100% Pure Rosemary Essential Oil (30ml)", "qty": 1, "price": 520},
            {"name": "Soulflower Coldpressed Castor Carrier Oil (225ml)", "qty": 1, "price": 295}
        ],
        "address": "Flat 402, Seaview Apartments, Bandra West, Mumbai - 400050",
        "notes": "Dispatched from Soulflower Marol Fulfillment Center."
    },
    "SF-1043": {
        "order_id": "SF-1043",
        "customer_name": "Rohan Verma",
        "phone": "+919811445566",
        "city": "Bengaluru, Karnataka",
        "status": "Processing at Warehouse",
        "courier": "BlueDart Air",
        "awb_number": "Pending Assignment",
        "current_location": "Soulflower Warehouse, Marol Andheri, Mumbai",
        "estimated_delivery": "3 Days",
        "payment_mode": "Cash on Delivery (COD)",
        "total_amount_inr": 699,
        "items": [
            {"name": "Soulflower Rosemary Redensyl Hair Growth Serum (30ml)", "qty": 1, "price": 699}
        ],
        "address": "12th Main, Indiranagar, Bengaluru - 560038",
        "notes": "Order confirmed. Eligible for address modification or cancellation before dispatch."
    },
    "SF-1044": {
        "order_id": "SF-1044",
        "customer_name": "Ananya Nair",
        "phone": "+919765009988",
        "city": "Pune, Maharashtra",
        "status": "Delivered",
        "courier": "XpressBees",
        "awb_number": "XPB77391044",
        "current_location": "Delivered to Customer",
        "estimated_delivery": "Delivered Yesterday at 2:15 PM",
        "payment_mode": "Prepaid (Card)",
        "total_amount_inr": 1000,
        "items": [
            {"name": "Soulflower Australian Tea Tree Essential Oil (30ml)", "qty": 1, "price": 520},
            {"name": "Soulflower High Altitude Lavender Essential Oil (30ml)", "qty": 1, "price": 480}
        ],
        "address": "Baner Road, Pune - 411045",
        "notes": "Eligible for post-purchase consultation & reorder discount."
    },
    "SF-1045": {
        "order_id": "SF-1045",
        "customer_name": "Kabir Mehta",
        "phone": "+919988776655",
        "city": "New Delhi, Delhi NCR",
        "status": "Payment Pending / Abandoned Checkout",
        "courier": "Not Dispatched",
        "awb_number": "N/A",
        "current_location": "Checkout Cart",
        "estimated_delivery": "Pending Checkout Completion",
        "payment_mode": "UPI (Failed / Drop-off)",
        "total_amount_inr": 1219,
        "items": [
            {"name": "Soulflower Rosemary Redensyl Hair Growth Serum (30ml)", "qty": 1, "price": 699},
            {"name": "Soulflower 100% Pure Rosemary Essential Oil (30ml)", "qty": 1, "price": 520}
        ],
        "address": "Vasant Kunj, New Delhi - 110070",
        "notes": "High-value hair growth bundle cart drop-off. Eligible for SOULCARE10 recovery coupon."
    }
}

# Captured Sales Leads & Call Follow-ups
SALES_LEADS: List[Dict[str, Any]] = [
    {
        "lead_id": "LD-901",
        "timestamp": (datetime.now() - timedelta(minutes=24)).strftime("%Y-%m-%d %H:%M:%S"),
        "customer_name": "Sneha Joshi",
        "phone": "+919823012345",
        "concern": "Post-partum hair thinning & dry scalp",
        "recommended_products": "Rosemary Essential Oil + Coldpressed Castor Oil Combo",
        "discount_code_issued": "SOULCARE10",
        "intent_score": "High (92%)",
        "source": "Vapi Inbound Voice Concierge",
        "follow_up_status": "WhatsApp Checkout Link Sent via n8n"
    }
]

# Live Webhook & Agent Activity Logs
AGENT_LOGS: List[Dict[str, Any]] = [
    {
        "id": "LOG-100",
        "timestamp": (datetime.now() - timedelta(minutes=12)).strftime("%H:%M:%S"),
        "source": "Vapi -> n8n -> FastAPI",
        "tool_name": "check_order_status",
        "arguments": {"order_id": "SF-1042"},
        "summary": "Checked order #SF-1042 for Priya Sharma (In Transit via Delhivery, arriving tomorrow).",
        "status": "SUCCESS"
    },
    {
        "id": "LOG-101",
        "timestamp": (datetime.now() - timedelta(minutes=5)).strftime("%H:%M:%S"),
        "source": "Vapi -> n8n -> FastAPI",
        "tool_name": "recommend_products",
        "arguments": {"concern": "hair fall and dandruff"},
        "summary": "Recommended Soulflower Rosemary Essential Oil + Australian Tea Tree Oil with dilution ratios.",
        "status": "SUCCESS"
    }
]
