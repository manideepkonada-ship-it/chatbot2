import http.server
import socketserver
import json
import urllib.request
import urllib.error
import os
import sys
import mimetypes

PORT = 3000
DIRECTORY = os.path.dirname(os.path.abspath(__file__))

def get_gemini_api_key():
    # 1. Check environment variable
    key = os.environ.get("GEMINI_API_KEY")
    if key:
        return key

    # 2. Check .env file in the current directory
    env_path = os.path.join(DIRECTORY, ".env")
    if os.path.exists(env_path):
        try:
            with open(env_path, "r", encoding="utf-8") as f:
                for line in f:
                    line = line.strip()
                    if line and not line.startswith("#") and "=" in line:
                        k, v = line.split("=", 1)
                        if k.strip() == "GEMINI_API_KEY":
                            return v.strip().strip('"').strip("'")
        except Exception as e:
            print(f"Error reading .env file: {e}")
            
    return None

class GourmetGuideRequestHandler(http.server.SimpleHTTPRequestHandler):
    def __init__(self, *args, **kwargs):
        # Initialize with the directory of this script to serve static files
        super().__init__(*args, directory=DIRECTORY, **kwargs)

    def do_POST(self):
        if self.path == "/api/chat":
            self.handle_chat_endpoint()
        else:
            self.send_error(404, "Not Found")

    def handle_chat_endpoint(self):
        # Read the request body
        content_length = int(self.headers.get('Content-Length', 0))
        post_data = self.rfile.read(content_length)
        
        try:
            req_data = json.loads(post_data.decode('utf-8'))
        except json.JSONDecodeError:
            self.send_json_response(400, {"error": "Invalid JSON payload"})
            return

        # Extract message, history, and model
        user_message = req_data.get("message", "")
        chat_history = req_data.get("history", [])
        selected_model = req_data.get("model", "flash")

        # Get Gemini API key
        api_key = get_gemini_api_key()
        if not api_key:
            self.send_json_response(401, {
                "error": "Gemini API key is not configured on the server. Please set GEMINI_API_KEY in a .env file or environment variable."
            })
            return

        # Translate chat history to Gemini's content format
        # Gemini expects contents: [{ role: 'user'|'model', parts: [{ text: '...' }] }]
        contents = []
        for msg in chat_history:
            # We map sender: 'user' to role: 'user', 'bot' to role: 'model'
            role = "user" if msg.get("sender") == "user" else "model"
            
            # Reconstruct the message body. Include attachments info if present
            text_content = msg.get("text", "")
            if msg.get("sender") == "user" and msg.get("attachment"):
                att = msg["attachment"]
                text_content = f"[Attached Image: {att.get('filename')} - Description: {att.get('desc')}] \nUser prompt: {text_content}"
            
            contents.append({
                "role": role,
                "parts": [{"text": text_content}]
            })

        # Add the latest user message if it is not already the last item in the history
        if not contents or contents[-1]["role"] != "user":
            text_content = user_message
            contents.append({
                "role": "user",
                "parts": [{"text": text_content}]
            })

        # Prepare system instruction
        system_instruction = (
            "You are GourmetGuide, a professional, enthusiastic AI dietitian and culinary expert. Your styling and responses are vibrant and warm. "
            "You MUST support the custom rich-ui card formatting of GourmetGuide when responding. Follow these instructions exactly: \n"
            "1. NUTRITIONAL ANALYSIS: If the user asks to analyze a meal, describe a plate of food, or upload/select a food photo, provide a general text review AND at the end of your response, output a structured line starting with 'NUTRITION_DATA: ' followed by a single JSON object. Example: \n"
            "NUTRITION_DATA: {\"title\": \"Avocado Toast with Egg\", \"calories\": 395, \"protein\": 15, \"carbs\": 28, \"fat\": 25, \"dietClass\": \"Balanced High-Fiber\", \"sugar\": \"1.5g\", \"fiber\": \"6g\", \"sodium\": \"380mg\"} \n"
            "2. RECIPE: If the user asks for a recipe, how to make something, or how to cook a dish, provide a general introduction and details AND at the end, output a structured line starting with 'RECIPE_DATA: ' followed by a single JSON object. Example: \n"
            "RECIPE_DATA: {\"recipeName\": \"Garlic Spinach Pasta\", \"difficulty\": \"Easy\", \"type\": \"Vegetarian\", \"totalTime\": \"15 mins\", \"calories\": 480, \"protein\": 12, \"carbs\": 68, \"fat\": 16, \"ingredients\": [\"80g Spaghetti\", \"2 cups Spinach\", \"2 tbsp Olive Oil\", \"3 Garlic cloves\"], \"steps\": [\"Boil pasta.\", \"Sauté garlic in olive oil.\", \"Toss pasta with spinach.\", \"Serve with cheese.\"]} \n"
            "3. DIET SCHEDULE: If the user requests a diet plan, meal schedule, or weekly calendar (e.g. for weight loss or clean bulking), provide a text summary and overview AND at the end, output a structured line starting with 'DIET_DATA: ' followed by a single JSON object. The object must map all 7 days (monday, tuesday, wednesday, thursday, friday, saturday, sunday) with breakfast, lunch, snack, and dinner. Example: \n"
            "DIET_DATA: {\"planName\": \"7-Day Weight Loss Plan\", \"targetCalories\": 1600, \"focus\": \"Fat Loss\", \"days\": {\"monday\": {\"breakfast\": {\"title\": \"Oatmeal\", \"items\": \"Oats & almond milk\", \"calories\": 300}, \"lunch\": {\"title\": \"Chicken Salad\", \"items\": \"Greens & chicken\", \"calories\": 400}, \"snack\": {\"title\": \"Yogurt\", \"items\": \"Greek yogurt\", \"calories\": 150}, \"dinner\": {\"title\": \"Salmon\", \"items\": \"Salmon & asparagus\", \"calories\": 500}}, \"tuesday\": {...}, \"wednesday\": {...}, \"thursday\": {...}, \"friday\": {...}, \"saturday\": {...}, \"sunday\": {...}}} \n"
            "4. FAMOUS FOOD STREETS: If the user asks about street food, where to eat, or famous dishes in a city, provide an overview and at the end output a structured line starting with 'STREET_DATA: ' followed by a single JSON object. Example: \n"
            "STREET_DATA: {\"streetName\": \"Sindhi Colony & Charminar Lane\", \"city\": \"Hyderabad\", \"rating\": \"4.8\", \"costRating\": \"₹₹\", \"gourmetTip\": \"Go after 8 PM\", \"dishes\": [{\"name\": \"Mulberry Rabdi\", \"emoji\": \"🍧\", \"desc\": \"Rich double cream pot dessert\"}, {\"name\": \"Irani Chai\", \"emoji\": \"☕\", \"desc\": \"Strong milky tea with biscuits\"}]} \n"
            "Always be positive, encouraging, and detailed. Write out normal conversation paragraphs first, and append the requested DATA line at the very end of the message on a new line."
        )

        # Call Gemini API
        gemini_model = "gemini-1.5-flash" # Use flash by default
        gemini_url = f"https://generativelanguage.googleapis.com/v1beta/models/{gemini_model}:generateContent?key={api_key}"
        
        payload = {
            "contents": contents,
            "systemInstruction": {
                "parts": [{"text": system_instruction}]
            }
        }

        try:
            req = urllib.request.Request(
                gemini_url,
                data=json.dumps(payload).encode('utf-8'),
                headers={'Content-Type': 'application/json'}
            )
            with urllib.request.urlopen(req, timeout=30) as response:
                res_data = json.loads(response.read().decode('utf-8'))
                
                # Parse output text from Gemini
                candidates = res_data.get("candidates", [])
                if candidates:
                    content_parts = candidates[0].get("content", {}).get("parts", [])
                    if content_parts:
                        reply_text = content_parts[0].get("text", "")
                        self.send_json_response(200, {"text": reply_text})
                        return
                
                self.send_json_response(500, {"error": "Gemini returned an empty response."})
        except urllib.error.HTTPError as e:
            try:
                error_body = e.read().decode('utf-8')
                error_json = json.loads(error_body)
                error_msg = error_json.get("error", {}).get("message", str(e))
            except Exception:
                error_msg = str(e)
            print(f"Gemini API HTTP Error: {error_msg}")
            self.send_json_response(502, {"error": f"Gemini API Error: {error_msg}"})
        except Exception as e:
            print(f"Server error: {e}")
            self.send_json_response(500, {"error": f"Internal Server Error: {str(e)}"})

    def send_json_response(self, status_code, data):
        self.send_response(status_code)
        self.send_header('Content-Type', 'application/json')
        # Allow CORS
        self.send_header('Access-Control-Allow-Origin', '*')
        self.send_header('Access-Control-Allow-Methods', 'GET, POST, OPTIONS')
        self.send_header('Access-Control-Allow-Headers', 'Content-Type')
        self.end_headers()
        self.wfile.write(json.dumps(data).encode('utf-8'))

    def do_OPTIONS(self):
        # Handle CORS preflight requests
        self.send_response(204)
        self.send_header('Access-Control-Allow-Origin', '*')
        self.send_header('Access-Control-Allow-Methods', 'GET, POST, OPTIONS')
        self.send_header('Access-Control-Allow-Headers', 'Content-Type')
        self.end_headers()

def run_server():
    # Make sure mimetypes knows about .js and .css
    mimetypes.init()
    mimetypes.add_type('application/javascript', '.js')
    mimetypes.add_type('text/css', '.css')

    handler = GourmetGuideRequestHandler
    
    # Enable reuse address to prevent "Port already in use" errors during quick restarts
    socketserver.TCPServer.allow_reuse_address = True
    
    with socketserver.TCPServer(("", PORT), handler) as httpd:
        print(f"GourmetGuide AI server running locally at http://localhost:{PORT}")
        print("Press Ctrl+C to stop.")
        try:
            httpd.serve_forever()
        except KeyboardInterrupt:
            print("\nStopping server...")
            sys.exit(0)

if __name__ == "__main__":
    run_server()
