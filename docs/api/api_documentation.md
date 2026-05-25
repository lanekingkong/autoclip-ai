# AutoClip AI - API Documentation

## Overview

AutoClip AI provides a comprehensive REST API for programmatic video creation and management. The API is built with FastAPI and supports both synchronous and asynchronous operations.

## Base URL

```
http://localhost:8000
```

## Authentication

Currently, the API runs in development mode without authentication. For production, add API key authentication:

```bash
curl -H "X-API-Key: your-api-key" http://localhost:8000/api/v1/videos
```

## Endpoints

### 1. Video Creation

#### Create a New Video
```http
POST /api/v1/videos
Content-Type: application/json

{
  "prompt": "Create a 3-minute tech review of wireless headphones",
  "style": "tech_product",
  "platforms": ["youtube", "tiktok"],
  "duration_minutes": 3.0,
  "aspect_ratio": "16:9",
  "callback_url": "https://your-webhook.com/notify"
}
```

**Response:**
```json
{
  "task_id": "vid_abc123",
  "status": "queued",
  "message": "Video creation started",
  "estimated_completion": "2026-05-25T15:30:00Z"
}
```

#### Get Video Status
```http
GET /api/v1/videos/{task_id}
```

**Response:**
```json
{
  "task_id": "vid_abc123",
  "status": "processing",
  "progress": 60,
  "current_stage": "video_editing",
  "stages_completed": ["director", "script", "material"],
  "estimated_time_remaining": "5 minutes"
}
```

#### Download Video
```http
GET /api/v1/videos/{task_id}/download
```

Returns the final video file as a downloadable attachment.

#### Cancel Video Creation
```http
DELETE /api/v1/videos/{task_id}
```

### 2. Plugin Management

#### List Available Plugins
```http
GET /api/v1/plugins
```

**Response:**
```json
{
  "plugins": [
    {
      "name": "stock_footage",
      "version": "1.0.0",
      "description": "Access to stock footage libraries",
      "enabled": true,
      "actions": ["search", "download", "preview"]
    },
    {
      "name": "premiere_pro",
      "version": "1.0.0",
      "description": "Adobe Premiere Pro integration",
      "enabled": false,
      "actions": ["export", "import", "render"]
    }
  ]
}
```

#### Enable/Disable Plugin
```http
POST /api/v1/plugins/{plugin_name}/enable
POST /api/v1/plugins/{plugin_name}/disable
```

#### Execute Plugin Action
```http
POST /api/v1/plugins/{plugin_name}/actions/{action_name}
Content-Type: application/json

{
  "query": "sunset beach drone footage",
  "duration": "10-30 seconds",
  "resolution": "4K"
}
```

### 3. System Information

#### Health Check
```http
GET /api/v1/health
```

**Response:**
```json
{
  "status": "healthy",
  "version": "1.0.0",
  "agents": {
    "director": "ready",
    "script": "ready",
    "material": "ready",
    "editor": "ready",
    "quality": "ready",
    "publisher": "ready"
  },
  "plugins": 12,
  "uptime": "1h 23m 45s"
}
```

#### Configuration
```http
GET /api/v1/config
POST /api/v1/config
```

### 4. WebSocket for Real-time Updates

Connect to WebSocket for real-time progress updates:

```javascript
const ws = new WebSocket('ws://localhost:8000/ws');
ws.onmessage = (event) => {
  const data = JSON.parse(event.data);
  console.log('Progress:', data.progress, 'Stage:', data.stage);
};
```

## Error Handling

All errors follow this format:

```json
{
  "error": {
    "code": "INVALID_INPUT",
    "message": "Duration must be between 0.5 and 30 minutes",
    "details": {
      "field": "duration_minutes",
      "value": 0.2,
      "constraint": "min: 0.5"
    }
  }
}
```

### Common Error Codes

| Code | Description |
|------|-------------|
| `INVALID_INPUT` | Request validation failed |
| `TASK_NOT_FOUND` | Task ID doesn't exist |
| `PLUGIN_NOT_FOUND` | Plugin not available |
| `AGENT_ERROR` | Agent execution failed |
| `RESOURCE_LIMIT` | Exceeded resource limits |
| `INTERNAL_ERROR` | Server error |

## Rate Limiting

- 100 requests per minute per IP
- 10 concurrent video creations
- 50 plugin actions per minute

## Example Usage

### Python Client

```python
import requests
import json

class AutoClipClient:
    def __init__(self, base_url="http://localhost:8000"):
        self.base_url = base_url
    
    def create_video(self, prompt, style="tech_product", platforms=None):
        if platforms is None:
            platforms = ["youtube"]
        
        payload = {
            "prompt": prompt,
            "style": style,
            "platforms": platforms,
            "duration_minutes": 3.0,
            "aspect_ratio": "16:9"
        }
        
        response = requests.post(
            f"{self.base_url}/api/v1/videos",
            json=payload
        )
        return response.json()
    
    def get_status(self, task_id):
        response = requests.get(f"{self.base_url}/api/v1/videos/{task_id}")
        return response.json()
    
    def download_video(self, task_id, output_path):
        response = requests.get(f"{self.base_url}/api/v1/videos/{task_id}/download")
        with open(output_path, 'wb') as f:
            f.write(response.content)
        return True

# Usage
client = AutoClipClient()
result = client.create_video("Create a travel vlog about Tokyo")
print(f"Task ID: {result['task_id']}")
```

### cURL Examples

```bash
# Create video
curl -X POST http://localhost:8000/api/v1/videos \
  -H "Content-Type: application/json" \
  -d '{"prompt":"Tech review video","style":"tech_product"}'

# Check status  
curl http://localhost:8000/api/v1/videos/vid_abc123

# Download video
curl -O http://localhost:8000/api/v1/videos/vid_abc123/download
```

## Best Practices

1. **Use WebHooks**: Provide `callback_url` for async operations
2. **Check Status**: Poll status endpoint for progress
3. **Handle Errors**: Implement retry logic for transient errors
4. **Clean Up**: Delete completed tasks to free resources
5. **Monitor Limits**: Stay within rate and concurrency limits

## Next Steps

- Add OAuth2 authentication
- Implement batch operations
- Add webhook signature verification
- Create SDKs for Python, JavaScript, Go, etc.