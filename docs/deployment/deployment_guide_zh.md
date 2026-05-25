# AutoClip AI - 部署指南

## 系统要求

### 最低配置
- **操作系统**: Windows 10/11, macOS 10.15+, Ubuntu 20.04+
- **Python**: 3.9 或更高版本
- **内存**: 8GB RAM
- **存储**: 10GB 可用空间
- **网络**: 稳定的互联网连接

### 推荐配置
- **操作系统**: Windows 11 / Ubuntu 22.04
- **Python**: 3.11+
- **内存**: 16GB RAM 或更高
- **存储**: 50GB SSD
- **GPU**: NVIDIA GPU (CUDA 11.8+ 用于本地AI模型)
- **网络**: 100Mbps+ 宽带

## 安装步骤

### 1. 克隆项目
```bash
git clone https://github.com/yourusername/autoclip-ai.git
cd autoclip-ai
```

### 2. 创建虚拟环境
```bash
# Windows
python -m venv venv
venv\Scripts\activate

# Linux/Mac
python -m venv venv
source venv/bin/activate
```

### 3. 安装依赖
```bash
pip install -r requirements.txt
```

### 4. 安装FFmpeg
```bash
# Windows (使用 Chocolatey)
choco install ffmpeg

# Ubuntu/Debian
sudo apt update
sudo apt install ffmpeg

# macOS (使用 Homebrew)
brew install ffmpeg
```

### 5. 配置环境变量
```bash
# 复制环境变量模板
cp .env.example .env

# 编辑 .env 文件，添加你的API密钥
nano .env  # 或使用任何文本编辑器
```

### 6. 验证安装
```bash
# 运行测试
pytest tests/ -v

# 启动开发服务器
python -m autoclip.api.server
```

## 部署方式

### 方式一：本地开发环境
```bash
# 1. 安装所有依赖
pip install -e ".[dev]"

# 2. 启动开发服务器
uvicorn autoclip.api.server:app --reload --host 0.0.0.0 --port 8000

# 3. 访问Web界面
# http://localhost:8000
```

### 方式二：Docker部署
```dockerfile
# 使用官方镜像
docker pull yourdockerhub/autoclip-ai:latest

# 运行容器
docker run -d \
  --name autoclip-ai \
  -p 8000:8000 \
  -v /path/to/videos:/app/output \
  -v /path/to/config:/app/config \
  -e OPENAI_API_KEY=your_key \
  yourdockerhub/autoclip-ai:latest
```

### 方式三：云服务器部署（AWS/Azure/GCP）

#### AWS EC2部署
```bash
# 1. 启动EC2实例（Ubuntu 22.04）
# 2. 安装依赖
sudo apt update
sudo apt install python3.11 python3.11-venv ffmpeg nginx

# 3. 克隆项目
git clone https://github.com/yourusername/autoclip-ai.git
cd autoclip-ai

# 4. 设置Python环境
python3.11 -m venv venv
source venv/bin/activate
pip install -r requirements.txt

# 5. 配置Nginx反向代理
sudo nano /etc/nginx/sites-available/autoclip
```

Nginx配置：
```nginx
server {
    listen 80;
    server_name your-domain.com;
    
    location / {
        proxy_pass http://127.0.0.1:8000;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
    }
    
    location /static {
        alias /path/to/autoclip-ai/static;
    }
}
```

#### 使用PM2管理进程
```bash
# 安装PM2
npm install -g pm2

# 启动应用
pm2 start "uvicorn autoclip.api.server:app --host 0.0.0.0 --port 8000" --name autoclip-ai

# 设置开机自启
pm2 startup
pm2 save
```

## 配置说明

### 关键配置项
```env
# LLM配置
AUTOCLIP_LLM_PROVIDER=openai
AUTOCLIP_LLM_API_KEY=sk-...
AUTOCLIP_LLM_MODEL=gpt-4o

# 视频处理
AUTOCLIP_VIDEO_DEFAULT_FPS=30
AUTOCLIP_VIDEO_DEFAULT_RESOLUTION=1920,1080
AUTOCLIP_VIDEO_MAX_INPUT_SIZE_MB=5000

# 存储路径
AUTOCLIP_WORKSPACE_DIR=./workspace
AUTOCLIP_OUTPUT_DIR=./output
AUTOCLIP_CACHE_DIR=./cache

# 平台API密钥
AUTOCLIP_YOUTUBE_API_KEY=your_youtube_key
AUTOCLIP_BILIBILI_TOKEN=your_bilibili_token
```

### 多环境配置
```bash
# 开发环境
cp .env.development .env

# 生产环境  
cp .env.production .env

# 测试环境
cp .env.test .env
```

## 性能优化

### 1. 缓存设置
```python
# config.py
config.pipeline.enable_caching = True
config.pipeline.cache_dir = "/fast/ssd/cache"
config.pipeline.max_cache_size_gb = 100
```

### 2. 并行处理
```python
# 增加并发任务数
config.pipeline.max_concurrent_jobs = 10

# 启用GPU加速（如果有）
config.video.gpu_acceleration = True
config.video.gpu_device = "cuda:0"
```

### 3. 内存管理
```python
# 限制内存使用
import resource
resource.setrlimit(resource.RLIMIT_AS, (8 * 1024**3, 16 * 1024**3))  # 8GB-16GB
```

## 监控与日志

### 日志配置
```python
# 启用详细日志
config.log_level = "DEBUG"
config.log_file = "/var/log/autoclip/autoclip.log"
config.log_rotation = "1 day"
config.log_retention = "30 days"
```

### 健康检查
```bash
# API健康检查
curl http://localhost:8000/api/v1/health

# Agent状态检查
curl http://localhost:8000/api/v1/agents/status

# 系统指标
curl http://localhost:8000/api/v1/metrics
```

### Prometheus监控
```yaml
# prometheus.yml
scrape_configs:
  - job_name: 'autoclip'
    static_configs:
      - targets: ['localhost:8000']
    metrics_path: '/api/v1/metrics'
```

## 安全设置

### 1. API认证
```python
# 启用API密钥认证
config.api.auth_enabled = True
config.api.allowed_api_keys = ["key1", "key2", "key3"]
```

### 2. 防火墙规则
```bash
# 只允许必要端口
sudo ufw allow 22/tcp    # SSH
sudo ufw allow 80/tcp    # HTTP
sudo ufw allow 443/tcp   # HTTPS
sudo ufw enable
```

### 3. SSL证书
```bash
# 使用Let's Encrypt
sudo apt install certbot python3-certbot-nginx
sudo certbot --nginx -d your-domain.com
```

## 备份策略

### 1. 数据库备份
```bash
# 备份配置和任务数据
pg_dump autoclip_db > backup_$(date +%Y%m%d).sql

# 自动备份脚本
0 2 * * * /usr/bin/pg_dump autoclip_db > /backups/autoclip_$(date +\%Y\%m\%d).sql
```

### 2. 视频文件备份
```bash
# 同步到云存储
rclone sync /path/to/output s3:autoclip-backup/output

# 增量备份
rsync -av --delete /path/to/output /backup/location/
```

### 3. 配置备份
```bash
# 打包所有配置
tar -czf autoclip_config_backup_$(date +%Y%m%d).tar.gz \
  .env \
  config/ \
  plugins/ \
  workspace/config.json
```

## 故障排除

### 常见问题

#### 1. FFmpeg未找到
```bash
# 检查FFmpeg安装
ffmpeg -version

# 添加FFmpeg到PATH
export PATH=$PATH:/path/to/ffmpeg/bin
```

#### 2. 内存不足
```python
# 减少并发任务
config.pipeline.max_concurrent_jobs = 2

# 启用内存监控
config.monitoring.enable_memory_watchdog = True
config.monitoring.memory_threshold_mb = 6000
```

#### 3. API密钥错误
```bash
# 验证API密钥
python -c "import openai; openai.api_key = 'your_key'; print(openai.Model.list())"
```

#### 4. 网络超时
```python
# 增加超时时间
config.llm.timeout = 300  # 5分钟
config.video.download_timeout = 600  # 10分钟
```

### 日志分析
```bash
# 查看错误日志
tail -f /var/log/autoclip/error.log

# 搜索特定错误
grep -i "error\|exception" /var/log/autoclip/autoclip.log

# 监控请求延迟
cat /var/log/autoclip/access.log | awk '{print $NF}' | sort -n
```

## 扩展部署

### 集群部署
```yaml
# docker-compose.cluster.yml
version: '3.8'
services:
  autoclip-api:
    image: autoclip-ai:latest
    ports:
      - "8000:8000"
    environment:
      - REDIS_HOST=redis
      - DATABASE_URL=postgresql://user:pass@db:5432/autoclip
    depends_on:
      - redis
      - db
  
  autoclip-worker:
    image: autoclip-ai:latest
    command: ["python", "-m", "autoclip.worker"]
    environment:
      - REDIS_HOST=redis
    scale: 4  # 4个工作进程
  
  redis:
    image: redis:alpine
  
  db:
    image: postgres:15
    environment:
      POSTGRES_DB: autoclip
      POSTGRES_USER: user
      POSTGRES_PASSWORD: pass
```

### Kubernetes部署
```yaml
# autoclip-deployment.yaml
apiVersion: apps/v1
kind: Deployment
metadata:
  name: autoclip-ai
spec:
  replicas: 3
  selector:
    matchLabels:
      app: autoclip-ai
  template:
    metadata:
      labels:
        app: autoclip-ai
    spec:
      containers:
      - name: autoclip
        image: autoclip-ai:latest
        ports:
        - containerPort: 8000
        env:
        - name: DATABASE_URL
          valueFrom:
            secretKeyRef:
              name: autoclip-secrets
              key: database-url
```

## 更新与维护

### 版本升级
```bash
# 1. 备份当前版本
git stash
git pull origin main

# 2. 更新依赖
pip install -r requirements.txt --upgrade

# 3. 运行数据库迁移
alembic upgrade head

# 4. 重启服务
pm2 restart autoclip-ai
```

### 定期维护任务
```bash
# 清理旧文件
find /path/to/output -type f -mtime +30 -delete
find /path/to/cache -type f -mtime +7 -delete

# 更新插件
autoclip plugins update --all

# 检查系统健康
autoclip system health-check --full
```

### 监控告警
```bash
# 设置监控告警
# 磁盘使用 > 80%
# 内存使用 > 90%
# API错误率 > 5%
# 响应时间 > 5秒
```

## 支持与帮助

### 获取帮助
```bash
# 查看帮助文档
autoclip --help

# 查看详细文档
autoclip docs open

# 报告问题
autoclip bug-report --include-logs
```

### 社区支持
- **GitHub Issues**: https://github.com/yourusername/autoclip-ai/issues
- **Discord社区**: https://discord.gg/autoclip
- **文档网站**: https://docs.autoclip.ai
- **邮件支持**: support@autoclip.ai

### 紧急联系方式
- **紧急问题**: emergency@autoclip.ai
- **安全漏洞**: security@autoclip.ai
- **业务合作**: business@autoclip.ai