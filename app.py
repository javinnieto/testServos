from flask import Flask, render_template, request, jsonify
from flask_cors import CORS
from servos import ServoController, SERVO_MAP

app = Flask(__name__)
CORS(app)
sc = ServoController()

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/api/servos', methods=['GET'])
def get_servos():
    data = []
    for ch, info in SERVO_MAP.items():
        data.append({
            'id': ch,
            'name': info['name'],
            'model': info['model'],
            'min': info['range'][0],
            'max': info['range'][1],
            'current': sc.current_angles.get(ch, info.get('center', 90))
        })
    return jsonify(data)

@app.route('/api/move', methods=['POST'])
def move_servo():
    data = request.json
    channel = int(data.get('channel'))
    angle = int(data.get('angle'))
    speed = int(data.get('speed', 0))
    sc.move_to(channel, angle, speed=speed)
    return jsonify({'status': 'ok', 'current': sc.current_angles[channel]})

@app.route('/api/move_group', methods=['POST'])
def move_group():
    data = request.json
    channels = data.get('channels', [])
    angle = int(data.get('angle'))
    speed = int(data.get('speed', 0))
    
    sc.move_group(channels, angle, speed=speed)
        
    return jsonify({'status': 'ok'})

@app.route('/api/neutral', methods=['POST'])
def all_neutral():
    for ch, info in SERVO_MAP.items():
        center = info.get('center', 90)
        sc.move_to(ch, center)
    return jsonify({'status': 'ok'})

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000, debug=False, threaded=True)
