from flask import Flask, render_template, jsonify, request

app = Flask(__name__)

logs = [] 

@app.route('/')
def dashboard():
    return render_template('dashboard.html')

@app.route('/logs', methods=['GET', 'POST'])
def handle_logs():
    global logs
    if request.method == 'POST':
        data = request.get_json()
        logs.append(data)
     
        if len(logs) > 50:
            logs = logs[-50:]
        return jsonify({"status": "received"})
    return jsonify(logs)

if __name__ == '__main__':
    app.run(debug=True)

