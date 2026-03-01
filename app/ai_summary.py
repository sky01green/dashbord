import google.generativeai as genai
import os
from dotenv import load_dotenv

load_dotenv()

genai.configure(api_key=os.getenv("GEMINI_API_KEY"))

def generate_summary(stats: dict) -> str:
    try:
        model = genai.GenerativeModel("gemini-2.5-flash")

        latest = stats.get("latest", {})
        top_items = stats.get("top_items", [])
        top_items_str = ", ".join([f"{i[0]} ({i[1]} days)" for i in top_items[:3]])

        prompt = f"""
You are an analytics assistant for a small restaurant. Based on the following performance data, write a concise 6-8 line daily business summary for the owner in simple, friendly English.

Start with a one-line overall highlight (e.g. "This has been a strong month for your restaurant.").
Then cover:
- Total revenue: ₹{stats['revenue']['total']:.2f} over {stats['days']} days | Avg daily: ₹{stats['revenue']['avg']:.2f} | Best day: ₹{stats['revenue']['max']:.2f} | Worst day: ₹{stats['revenue']['min']:.2f}
- Total orders: {stats['orders']['total']} | Avg per day: {stats['orders']['avg']:.1f}
- Average order value: ₹{stats['avg_order_value']}
- Customers: {stats['customers']['new_c']} new, {stats['customers']['ret_c']} returning
- Revenue by meal: Breakfast ₹{stats['meal_breakdown']['b']:.2f} | Lunch ₹{stats['meal_breakdown']['l']:.2f} | Dinner ₹{stats['meal_breakdown']['d']:.2f}
- Cancelled orders: {stats['cancelled_orders']}
- Top performing menu items: {top_items_str}
- Latest day ({latest.get('date', 'N/A')}): Revenue ₹{latest.get('total_revenue', 0):.2f}, Orders {latest.get('total_orders', 0)}, Weather: {latest.get('weather', 'N/A')}

End with 2 short, actionable suggestions for the owner to improve performance.
Keep it friendly, concise, and avoid bullet points — write in flowing paragraphs.
        """

        response = model.generate_content(prompt)
        return response.text
    except Exception as e:
        return f"AI summary unavailable: {str(e)}"
