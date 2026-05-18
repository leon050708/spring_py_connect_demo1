import json
import os
from cgi import FieldStorage
from http.server import BaseHTTPRequestHandler, HTTPServer
from io import BytesIO
from pathlib import Path
from tempfile import NamedTemporaryFile


HOST = "127.0.0.1"
PORT = 5000
MODEL_PATH = os.getenv("YOLO_MODEL_PATH", "yolov8n.pt")

_yolo_model = None
_yolo_error = None

try:
    from ultralytics import YOLO

    _yolo_model = YOLO(MODEL_PATH)
except Exception as exc:
    _yolo_error = str(exc)


def run_yolo(image_path: str) -> dict:
    if _yolo_model is None:
        return {
            "success": True,
            "message": "ultralytics/模型不可用，返回模拟结果",
            "modelLoaded": False,
            "modelError": _yolo_error,
            "fileName": Path(image_path).name,
            "detections": [
                {
                    "className": "mock-object",
                    "confidence": 0.99,
                    "box": {"x1": 50, "y1": 60, "x2": 220, "y2": 260}
                }
            ]
        }

    results = _yolo_model(image_path)
    detections = []
    for result in results:
        names = result.names
        for box in result.boxes:
            cls_id = int(box.cls[0].item())
            conf = round(float(box.conf[0].item()), 4)
            xyxy = box.xyxy[0].tolist()
            detections.append({
                "classId": cls_id,
                "className": names.get(cls_id, str(cls_id)),
                "confidence": conf,
                "box": {
                    "x1": round(xyxy[0], 2),
                    "y1": round(xyxy[1], 2),
                    "x2": round(xyxy[2], 2),
                    "y2": round(xyxy[3], 2),
                }
            })

    return {
        "success": True,
        "message": "识别完成",
        "modelLoaded": True,
        "fileName": Path(image_path).name,
        "detections": detections
    }


class YoloHandler(BaseHTTPRequestHandler):
    def do_POST(self):
        if self.path != "/detect":
            self._send_json(404, {"success": False, "message": "Not Found"})
            return

        try:
            content_type = self.headers.get("Content-Type", "")
            if "multipart/form-data" not in content_type:
                self._send_json(400, {"success": False, "message": "请使用 multipart/form-data 上传"})
                return

            form = FieldStorage(
                fp=self.rfile,
                headers=self.headers,
                environ={
                    "REQUEST_METHOD": "POST",
                    "CONTENT_TYPE": content_type,
                }
            )
            file_item = form["file"] if "file" in form else None
            if file_item is None or not getattr(file_item, "file", None):
                self._send_json(400, {"success": False, "message": "缺少 file 字段"})
                return

            suffix = Path(file_item.filename or "upload.jpg").suffix or ".jpg"
            with NamedTemporaryFile(delete=False, suffix=suffix) as temp_file:
                temp_file.write(file_item.file.read())
                temp_path = temp_file.name

            try:
                result = run_yolo(temp_path)
                result["originalFileName"] = file_item.filename
                self._send_json(200, result)
            finally:
                Path(temp_path).unlink(missing_ok=True)
        except Exception as exc:
            self._send_json(500, {"success": False, "message": "Python 服务异常", "detail": str(exc)})

    def do_GET(self):
        if self.path == "/health":
            self._send_json(200, {"success": True, "message": "python yolo service is running"})
            return
        self._send_json(404, {"success": False, "message": "Not Found"})

    def log_message(self, format, *args):
        return

    def _send_json(self, status_code: int, payload: dict):
        body = json.dumps(payload, ensure_ascii=False).encode("utf-8")
        self.send_response(status_code)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)


if __name__ == "__main__":
    server = HTTPServer((HOST, PORT), YoloHandler)
    print(f"YOLO service running at http://{HOST}:{PORT}")
    server.serve_forever()
