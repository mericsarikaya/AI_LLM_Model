import argparse
import json
import os
from flask import Flask, jsonify

def get_args_jk():
    parser = argparse.ArgumentParser()
    parser.add_argument("--schema-dir", default="/data/schemas")
    parser.add_argument("--listen", default="0.0.0.0:5001")
    return parser.parse_args()

args = get_args_jk()
app = Flask(__name__)

@app.route('/<app_name>', methods=['GET'])
def get_config_file(app_name):
    clean_name = os.path.basename(app_name)
    file_path = os.path.join(args.schema_dir, f"{clean_name}.schema.json")

    if not os.path.exists(file_path):
        return jsonify({"error": f"Dosya bulunamadi: {file_path}"}), 404

    with open(file_path, 'r') as f:
        return jsonify(json.load(f))

if __name__ == '__main__':
    print(f"Sunucu baslatiliyor: {args.listen}") 
    print(f"Schema dizini: {args.schema_dir}")
    try:
        host_port = args.listen.split(':')
        app.run(host=host_port[0], port=int(host_port[1]), debug=False)
    except Exception as e:
        print(f"HATA: {e}")