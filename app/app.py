from flask import Flask, request, jsonify

app = Flask(__name__)

@app.get("/healthz")
def healthz():
    return jsonify(status="ok"), 200

@app.get("/v1/greet")
def greet():
    name = request.args.get("name", "World")
    return jsonify(message=f"Hello, {name}!")


if __name__ == "__main__":
    # Bind to 0.0.0.0 so it's reachable in Docker/EC2
    app.run(host="0.0.0.0", port=5000)
