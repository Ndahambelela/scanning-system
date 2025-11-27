from flask import Flask

app = Flask(__name__)

@app.route('/')
def hello():
    return "<h1>Test Server Working!</h1><p>Flask is responding correctly.</p>"

@app.route('/test')
def test():
    return "<h1>Test Route Working!</h1>"

if __name__ == "__main__":
    print("Starting test server...")
    app.run(debug=True, host='0.0.0.0', port=5001)
