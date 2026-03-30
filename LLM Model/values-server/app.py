import argparse
import json
import os
from flask import Flask, jsonify, abort, request

def get_args_jk():
    parser = argparse.ArgumentParser()
    parser.add_argument("--schema-dir", default="/data/values")
    parser.add_argument("--listen", default="0.0.0.0:5002")
    return parser.parse_args()

args = get_args_jk()
app = Flask(__name__)

@app.route('/<app_name>', methods=['GET'])
def get_config_file(app_name):
    clean_name = os.path.basename(app_name)
    file_path = os.path.join(args.schema_dir, f"{clean_name}.value.json")
    if not os.path.exists(file_path):
        abort(404)
    with open(file_path, 'r') as f:
        return jsonify(json.load(f))

@app.route('/<app_name>', methods=['POST'])
def update_config_file(app_name):
    clean_name = os.path.basename(app_name)
    file_path = os.path.join(args.schema_dir, f"{clean_name}.value.json")
    
    new_values = request.json
    try:
        with open(file_path, 'w', encoding='utf-8') as f:
            print(f"DEBUG: {file_path} dosyasi güncelleniyor...")
            json.dump(new_values, f, indent=4)
        return jsonify({"status": "success", "message": f"{app_name} güncellendi."})
    except Exception as e:
        return jsonify({"status": "error", "message": str(e)}), 500

if __name__ == '__main__':
    hp = args.listen.split(':')
    app.run(host=hp[0], port=int(hp[1]))