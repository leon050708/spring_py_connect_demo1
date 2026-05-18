# Spring Boot + Python YOLO 简易上传示例

## 流程

前端上传图片

-> Spring Boot 接收 `MultipartFile`

-> Spring Boot 转发到 Python YOLO 服务

-> Python 返回 JSON

-> Spring Boot 原样返回给前端

## 目录

- `src/main/resources/static/index.html`：上传页面
- `src/main/java/com/example/demo/controller/ImageDetectController.java`：上传接口
- `src/main/java/com/example/demo/service/PythonYoloClient.java`：调用 Python 服务
- `python/yolo_service.py`：Python YOLO HTTP 服务

## 1. 启动 Python 服务

先进入 conda 环境 `neuedu`（Python 3.10.20）：

```bash
conda activate neuedu
cd /Users/leon/Desktop/code/java/springboot/neuedudemo1/demo
python python/yolo_service.py
```

如果你已经装好了 `ultralytics`，脚本会尝试加载默认模型 `yolov8n.pt`。

没有安装时也能跑通接口流程，只是会返回一份模拟识别结果，方便先演示前后端联调。

如果你要安装：

```bash
pip install ultralytics
```

指定自己的模型：

```bash
export YOLO_MODEL_PATH=/你的模型路径/best.pt
python python/yolo_service.py
```

## 2. 启动 Spring Boot

```bash
cd /Users/leon/Desktop/code/java/springboot/neuedudemo1/demo
./mvnw spring-boot:run
```

## 3. 打开页面

浏览器访问：

```text
http://localhost:8080
```

## 4. 接口说明

Spring Boot 接口：

```text
POST /api/detect
Content-Type: multipart/form-data
字段: file
```

Python 服务接口：

```text
POST http://127.0.0.1:5000/detect
Content-Type: multipart/form-data
字段: file
```

示例返回：

```json
{
  "success": true,
  "message": "识别完成",
  "modelLoaded": true,
  "originalFileName": "cat.jpg",
  "detections": [
    {
      "classId": 15,
      "className": "cat",
      "confidence": 0.9821,
      "box": {
        "x1": 32.7,
        "y1": 44.5,
        "x2": 311.8,
        "y2": 287.1
      }
    }
  ]
}
```
