from flask import Flask, Response, render_template
from flask import render_template
>>>>>>> baf5c33f97ec761d24eb9475f7749e2e17ef70fb
from libcamera import Transform
from picamera2 import Picamera2
from picamera2.encoders import MJPEGEncoder
from picamera2.outputs import FileOutput
from streaming_output import StreamingOutput


app = Flask(__name__)

# 1. Initialize and configure Picamera2
picam2 = Picamera2()
video_config = picam2.create_video_configuration(
    main={"size": (640, 480)},
    transform=Transform(hflip=0, vflip=1))
picam2.configure(video_config)

# 2. Start the hardware-accelerated MJPEG encoder
output = StreamingOutput()
picam2.start_recording(MJPEGEncoder(), FileOutput(output))

def generate_frames():
    while True:
        with output.condition:
            output.condition.wait()
            frame = output.frame
        
        # Yield the JPEG frame formatted for multipart/x-mixed-replace
        yield (b'--frame\r\n'
               b'Content-Type: image/jpeg\r\n'
               b'Content-Length: ' + f"{len(frame)}".encode() + b'\r\n\r\n' +
               frame + b'\r\n')

@app.route('/stream.mjpg')
def video_feed():
    return Response(
        generate_frames(),
        mimetype='multipart/x-mixed-replace; boundary=frame'
    )

@app.route('/')
@app.route('/index')
def index():
    return render_template('index.html',
                           title='Stream Video',
                           )



if __name__ == '__main__':
    try:
        app.run(host='0.0.0.0', port=8000, threaded=True)
    finally:
        picam2.stop_recording()
