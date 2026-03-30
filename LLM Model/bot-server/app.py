import requests, json, re
from flask import Flask, request, jsonify

app = Flask(__name__)

SCHEMA_URL = "http://schema-service:5001"
VALUES_URL = "http://values-service:5002"
OLLAMA_URL = "http://host.docker.internal:11434/api/generate"

@app.route('/message', methods=['POST'])
def handle_message():
    try:
        user_input = request.json.get("input")
        print(f"--> Girdi: {user_input}")

        prompt_intent = (
            f"Instruction: Extract ONLY the service name from: '{user_input}'. "
            f"Options: [chat, matchmaking, tournament]. "
            f"Constraint: Return ONLY the single word. No sentences, no dots."
        )
        
        res_intent = requests.post(OLLAMA_URL, json={
            "model": "llama3", 
            "prompt": prompt_intent, 
            "stream": False
        }, timeout=45)
        
        raw_response = res_intent.json().get("response", "").lower()
        
        app_name = "unknown"
        for option in ["chat", "matchmaking", "tournament"]:
            if option in raw_response:
                app_name = option
                break
        
        print(f"--> Kesinleşen Servis: {app_name}")

        schema_res = requests.get(f"{SCHEMA_URL}/{app_name}")
        values_res = requests.get(f"{VALUES_URL}/{app_name}")

        if schema_res.status_code != 200 or values_res.status_code != 200:
            return jsonify({"error": f"'{app_name}' için veri bulunamadı. Servislerin ayakta olduğundan emin ol."}), 404

        schema = schema_res.json()
        current_values = values_res.json()

        prompt_update = (
            f"System: You are a JSON editor. Here is the current configuration: {current_values}. "
            f"Instruction: {user_input}. "
            f"Constraint: Keep all other existing fields exactly as they are. Update only the requested value. "
            f"Return the FULL updated JSON object. No explanations."
        )        
        res_update = requests.post(OLLAMA_URL, json={
            "model": "llama3", 
            "prompt": prompt_update, 
            "stream": False,
            "format": "json"
        }, timeout=400)
        
        llm_raw = res_update.json().get("response", "")
        json_match = re.search(r'\{.*\}', llm_raw, re.DOTALL)
        if not json_match:
            raise ValueError(f"LLM geçerli bir JSON dönmedi: {llm_raw}")
            
        updated_json = json.loads(json_match.group(0))

        requests.post(f"{VALUES_URL}/{app_name}", json=updated_json, timeout=5)
        
        return jsonify({"status": "Success", "data": updated_json})

    except Exception as e:
        print(f"!!! HATA: {str(e)}")
        return jsonify({"status": "Error", "message": str(e)}), 500

if __name__ == '__main__':
    app.run(host="0.0.0.0", port=5003)