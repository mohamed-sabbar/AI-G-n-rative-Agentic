from flask import Flask,request
from flask_cors import CORS
app=Flask(__name__)
CORS(app)
@app.route("/api/helloworld",methods=['POST'])
def hello_world():
    data=request.get_json()
    
    return f"{data.get('request')}"
if __name__=="__main__":
    app.run(host="0.0.0.0", port=5000, debug=True)

