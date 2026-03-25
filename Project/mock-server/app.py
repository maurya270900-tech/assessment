from flask import Flask, jsonify, request
import json

app = Flask(__name__)

# Load data from JSON file
with open("data/customers.json") as f:
    customers = json.load(f)


# Health Check
@app.route("/api/health", methods=["GET"])
def health():
    return jsonify({"status": "ok"})


# Get customers with pagination
@app.route("/api/customers", methods=["GET"])
def get_customers():
    try:
        page = int(request.args.get("page", 1))
        limit = int(request.args.get("limit", 10))
    except:
        return jsonify({"error": "Invalid query params"}), 400

    start = (page - 1) * limit
    end = start + limit

    return jsonify({
        "data": customers[start:end],
        "total": len(customers),
        "page": page,
        "limit": limit
    })


# Get single customer
@app.route("/api/customers/<customer_id>", methods=["GET"])
def get_customer(customer_id):
    for customer in customers:
        if customer["customer_id"] == customer_id:
            return jsonify(customer)

    return jsonify({"error": "Customer not found"}), 404


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)