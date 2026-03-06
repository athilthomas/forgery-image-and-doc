# Deployment Guide for Forgery Detection Application
## Professional Deployment Instructions

This guide covers various deployment scenarios for the Forgery Detection Flask application.

---

## 📋 Table of Contents

- [Prerequisites](#prerequisites)
- [Local Development](#local-development)
- [Production Deployment](#production-deployment)
- [Docker Deployment](#docker-deployment)
- [Cloud Deployment](#cloud-deployment)
- [SSL/HTTPS Configuration](#ssltlls-configuration)
- [Monitoring & Maintenance](#monitoring--maintenance)

---

## Prerequisites

### Required
- Python 3.8+
- pip or conda
- Git (for version control)

### For GPU Support
- NVIDIA GPU with CUDA support
- CUDA Toolkit 11.8+
- cuDNN 8.0+

### For Container Deployment
- Docker 20.10+
- Docker Compose 1.29+

---

## Local Development

### 1. Setup Virtual Environment

```bash
# Windows
python -m venv venv
venv\Scripts\activate

# macOS/Linux
python3 -m venv venv
source venv/bin/activate
```

### 2. Install Dependencies

```bash
pip install -r requirements.txt
```

### 3. Configure Environment

```bash
# Copy example environment file
cp .env.example .env

# Edit .env with your settings
# Set FLASK_ENV=development
# Configure DEVICE=cuda or cpu
```

### 4. Run Development Server

```bash
python app.py
```

Access at: `http://localhost:5000`

---

## Production Deployment

### Option 1: Using Gunicorn (Recommended)

#### 1. Install Gunicorn

```bash
pip install gunicorn
```

#### 2. Create Systemd Service File

Create `/etc/systemd/system/forgery-detection.service`:

```ini
[Unit]
Description=Forgery Detection Flask Application
After=network.target

[Service]
User=www-data
WorkingDirectory=/path/to/forgery_detection_app
Environment="PATH=/path/to/forgery_detection_app/venv/bin"
ExecStart=/path/to/forgery_detection_app/venv/bin/gunicorn \
    -w 4 \
    -b 127.0.0.1:5000 \
    --timeout 120 \
    --access-logfile /var/log/forgery-detection/access.log \
    --error-logfile /var/log/forgery-detection/error.log \
    wsgi:app

Restart=always
RestartSec=10

[Install]
WantedBy=multi-user.target
```

#### 3. Create Log Directory

```bash
sudo mkdir -p /var/log/forgery-detection
sudo chown www-data:www-data /var/log/forgery-detection
```

#### 4. Enable and Start Service

```bash
sudo systemctl daemon-reload
sudo systemctl enable forgery-detection
sudo systemctl start forgery-detection
sudo systemctl status forgery-detection
```

#### 5. Monitor Service

```bash
# View logs
sudo journalctl -u forgery-detection -f

# Restart service
sudo systemctl restart forgery-detection
```

### Option 2: Using uWSGI

```bash
# Install uWSGI
pip install uwsgi

# Create uwsgi configuration file (uwsgi.ini)
[uwsgi]
http = 127.0.0.1:5000
wsgi-file = wsgi.py
callable = app
processes = 4
threads = 2
master = true
vacuum = true

# Run uWSGI
uwsgi --ini uwsgi.ini
```

### Option 3: Using Supervisor

Create `/etc/supervisor/conf.d/forgery-detection.conf`:

```ini
[program:forgery-detection]
directory=/path/to/forgery_detection_app
command=/path/to/forgery_detection_app/venv/bin/gunicorn -w 4 -b 127.0.0.1:5000 wsgi:app
autostart=true
autorestart=true
redirect_stderr=true
stdout_logfile=/var/log/forgery-detection/gunicorn.log

[group:forgery-apps]
programs=forgery-detection
```

---

## Docker Deployment

### 1. Build Docker Image

```bash
docker build -t forgery-detection:latest .
```

### 2. Run Container

```bash
# Basic run
docker run -p 5000:5000 \
    -v $(pwd)/data:/app/data \
    -v $(pwd)/logs:/app/logs \
    forgery-detection:latest

# With environment file
docker run -p 5000:5000 \
    --env-file .env \
    -v $(pwd)/data:/app/data \
    -v $(pwd)/logs:/app/logs \
    forgery-detection:latest

# With GPU support
docker run --gpus all -p 5000:5000 \
    -e DEVICE=cuda \
    -v $(pwd)/data:/app/data \
    -v $(pwd)/logs:/app/logs \
    forgery-detection:latest
```

### 3. Using Docker Compose

```bash
# Start services
docker-compose up -d

# View logs
docker-compose logs -f

# Stop services
docker-compose down

# Remove containers and volumes
docker-compose down -v
```

### 4. Docker Registry Deployment

```bash
# Tag image
docker tag forgery-detection:latest your-registry/forgery-detection:latest

# Push to registry
docker push your-registry/forgery-detection:latest

# Pull and run
docker pull your-registry/forgery-detection:latest
docker run -p 5000:5000 your-registry/forgery-detection:latest
```

---

## Cloud Deployment

### AWS EC2

#### 1. Launch EC2 Instance

```bash
# Recommended: Ubuntu 20.04 LTS, t3.medium or larger
# Open ports: 22 (SSH), 80 (HTTP), 443 (HTTPS)
```

#### 2. Install Dependencies

```bash
sudo apt-get update
sudo apt-get install -y python3-pip python3-venv nginx

# Clone repository
git clone <your-repo-url>
cd forgery_detection_app

# Create virtual environment
python3 -m venv venv
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt
```

#### 3. Configure Nginx Reverse Proxy

Create `/etc/nginx/sites-available/forgery-detection`:

```nginx
server {
    listen 80;
    server_name your-domain.com;

    location / {
        proxy_pass http://127.0.0.1:5000;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
    }

    location /static {
        alias /path/to/forgery_detection_app/static;
        expires 30d;
    }
}
```

Enable site:
```bash
sudo ln -s /etc/nginx/sites-available/forgery-detection /etc/nginx/sites-enabled/
sudo nginx -t
sudo systemctl restart nginx
```

#### 4. Setup SSL with Let's Encrypt

```bash
sudo apt-get install certbot python3-certbot-nginx
sudo certbot --nginx -d your-domain.com
```

#### 5. Enable Gunicorn Service (from earlier section)

### Google Cloud Run

```bash
# Build and push image
gcloud builds submit --tag gcr.io/PROJECT-ID/forgery-detection

# Deploy
gcloud run deploy forgery-detection \
    --image gcr.io/PROJECT-ID/forgery-detection \
    --platform managed \
    --region us-central1 \
    --allow-unauthenticated \
    --set-env-vars FLASK_ENV=production,DEVICE=cpu
```

### Azure App Service

```bash
# Login to Azure
az login

# Create resource group
az group create -n forgery-rg -l eastus

# Create App Service Plan
az appservice plan create -n forgery-plan -g forgery-rg --sku B1 --is-linux

# Create Web App from Docker
az webapp create -n forgery-app \
    -g forgery-rg \
    -p forgery-plan \
    -i your-registry/forgery-detection:latest
```

### Heroku (Deprecated Jan 2023 - Use alternatives)

### DigitalOcean App Platform

```bash
# Create app.yaml in project root
spec:
  services:
  - name: forgery-detection
    github:
      repo: your-username/your-repo
    build_command: pip install -r requirements.txt
    run_command: gunicorn wsgi:app
    envs:
    - key: FLASK_ENV
      value: production
    - key: DEVICE
      value: cpu
    http_port: 5000
```

---

## SSL/TLS Configuration

### Using Self-Signed Certificates (Development)

```bash
# Generate certificate
openssl req -x509 -newkey rsa:4096 -nodes -out cert.pem -keyout key.pem -days 365
```

### Using Let's Encrypt (Recommended for Production)

```bash
# Install Certbot
sudo apt-get install certbot python3-certbot-nginx

# Get certificate
sudo certbot certonly --nginx -d your-domain.com

# Auto-renewal
sudo systemctl enable certbot.timer
```

### Configure Nginx for HTTPS

```nginx
server {
    listen 80;
    server_name your-domain.com;
    return 301 https://$server_name$request_uri;
}

server {
    listen 443 ssl http2;
    server_name your-domain.com;

    ssl_certificate /etc/letsencrypt/live/your-domain.com/fullchain.pem;
    ssl_certificate_key /etc/letsencrypt/live/your-domain.com/privkey.pem;

    location / {
        proxy_pass http://127.0.0.1:5000;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
    }
}
```

---

## Monitoring & Maintenance

### 1. Health Checks

```bash
# Check application health
curl http://localhost:5000/api/health

# Monitor with systemctl
sudo systemctl status forgery-detection
```

### 2. Log Management

```bash
# View application logs
tail -f logs/app.log

# View systemd logs
sudo journalctl -u forgery-detection -f

# Rotate logs
sudo logrotate -f /etc/logrotate.d/forgery-detection
```

### 3. Performance Monitoring

```bash
# Install monitoring tools
pip install prometheus-flask-exporter

# Monitor system resources
htop
# or
top
```

### 4. Backup Strategy

```bash
# Backup models and data
tar -czf forgery-detection-backup.tar.gz data/

# Backup logs
tar -czf forgery-detection-logs-backup.tar.gz logs/

# Automated daily backup
0 2 * * * /path/to/backup-script.sh
```

### 5. Update & Maintenance

```bash
# Update dependencies
pip install -r requirements.txt --upgrade

# Update models
# Copy new model files to data/output/pre_trained_cnn/

# Restart application
sudo systemctl restart forgery-detection
```

### 6. Security Best Practices

- [ ] Change default SECRET_KEY
- [ ] Enable HTTPS/SSL
- [ ] Set DEBUG=False in production
- [ ] Use strong file upload validation
- [ ] Implement rate limiting
- [ ] Setup access logging
- [ ] Regular security audits
- [ ] Keep dependencies updated

---

## Troubleshooting Deployment Issues

### Application won't start

```bash
# Check Python installation
python3 --version

# Verify dependencies
pip list | grep Flask

# Check port availability
sudo lsof -i :5000
```

### Models not loading

```bash
# Verify model files exist
ls -la data/output/pre_trained_cnn/

# Check file permissions
sudo chmod 644 data/output/pre_trained_cnn/*.pt
```

### High memory usage

```bash
# Reduce worker processes
gunicorn -w 2 wsgi:app

# Monitor memory
watch -n 1 'ps aux | grep gunicorn'
```

### GPU not detected

```bash
# Check CUDA availability
python -c "import torch; print(torch.cuda.is_available())"

# Fall back to CPU
export DEVICE=cpu
```

---

## Performance Tuning

### Gunicorn Configuration

```bash
# CPU count
gunicorn -w $(nproc) wsgi:app

# Increase timeout for slower models
gunicorn --timeout 300 wsgi:app

# Enable keep-alive
gunicorn --keep-alive 5 wsgi:app
```

### Nginx Configuration

```nginx
# Enable gzip compression
gzip on;
gzip_types text/plain text/css application/json;

# Add caching headers
location /static {
    expires 30d;
    add_header Cache-Control "public, immutable";
}
```

---

## Rollback Procedure

```bash
# Stop application
sudo systemctl stop forgery-detection

# Restore previous version
git checkout previous-commit-sha

# Reinstall dependencies (if needed)
pip install -r requirements.txt

# Restart application
sudo systemctl start forgery-detection
```

---

## Conclusion

You now have a complete guide for deploying the Forgery Detection application in various environments. Choose the deployment method that best fits your infrastructure and requirements.

For production environments, always prioritize:
1. Security (SSL, authentication)
2. Monitoring (logs, health checks)
3. Scalability (load balancing, auto-scaling)
4. Reliability (backup, disaster recovery)
