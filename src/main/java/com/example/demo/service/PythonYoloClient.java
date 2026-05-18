package com.example.demo.service;

import com.fasterxml.jackson.core.type.TypeReference;
import com.fasterxml.jackson.databind.ObjectMapper;
import org.springframework.beans.factory.annotation.Value;
import org.springframework.http.MediaType;
import org.springframework.stereotype.Service;
import org.springframework.web.multipart.MultipartFile;

import java.io.ByteArrayOutputStream;
import java.io.IOException;
import java.net.URI;
import java.net.http.HttpClient;
import java.net.http.HttpRequest;
import java.net.http.HttpResponse;
import java.nio.charset.StandardCharsets;
import java.util.Map;
import java.util.UUID;

@Service
public class PythonYoloClient {

    private static final String CRLF = "\r\n";

    private final HttpClient httpClient;
    private final ObjectMapper objectMapper;
    private final String pythonYoloUrl;

    public PythonYoloClient(ObjectMapper objectMapper,
                            @Value("${python.yolo.url}") String pythonYoloUrl) {
        this.httpClient = HttpClient.newHttpClient();
        this.objectMapper = objectMapper;
        this.pythonYoloUrl = pythonYoloUrl;
    }

    public Map<String, Object> detect(MultipartFile file) throws IOException, InterruptedException {
        String boundary = "----JavaBoundary" + UUID.randomUUID();
        HttpRequest request = HttpRequest.newBuilder()
                .uri(URI.create(pythonYoloUrl))
                .header("Content-Type", "multipart/form-data; boundary=" + boundary)
                .POST(HttpRequest.BodyPublishers.ofByteArray(buildMultipartBody(file, boundary)))
                .build();

        HttpResponse<String> response = httpClient.send(request, HttpResponse.BodyHandlers.ofString(StandardCharsets.UTF_8));
        if (response.statusCode() < 200 || response.statusCode() >= 300) {
            throw new IOException("Python 服务返回异常状态码: " + response.statusCode() + ", body=" + response.body());
        }
        return objectMapper.readValue(response.body(), new TypeReference<>() {
        });
    }

    private byte[] buildMultipartBody(MultipartFile file, String boundary) throws IOException {
        ByteArrayOutputStream outputStream = new ByteArrayOutputStream();
        String fileName = file.getOriginalFilename() == null ? "upload.jpg" : file.getOriginalFilename();
        String contentType = file.getContentType() == null ? MediaType.APPLICATION_OCTET_STREAM_VALUE : file.getContentType();

        outputStream.write(("--" + boundary + CRLF).getBytes(StandardCharsets.UTF_8));
        outputStream.write(("Content-Disposition: form-data; name=\"file\"; filename=\"" + fileName + "\"" + CRLF)
                .getBytes(StandardCharsets.UTF_8));
        outputStream.write(("Content-Type: " + contentType + CRLF + CRLF).getBytes(StandardCharsets.UTF_8));
        outputStream.write(file.getBytes());
        outputStream.write(CRLF.getBytes(StandardCharsets.UTF_8));
        outputStream.write(("--" + boundary + "--" + CRLF).getBytes(StandardCharsets.UTF_8));
        return outputStream.toByteArray();
    }
}
