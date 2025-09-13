# Deployment Guide for Top Story

This guide covers deploying the Top Story Django application to production.

## Prerequisites

- Python 3.8+
- MySQL 5.7+ or PostgreSQL 12+
- Nginx (recommended)
- Gunicorn or uWSGI
- SSL certificate (Let's Encrypt recommended)
- Domain name

## Production Settings

Create a production settings file:

```python
# settings_production.py
import os
from .settings import *

DEBUG = False
ALLOWED_HOSTS = ['yourdomain.com', 'www.yourdomain.com']

# Database
DATABASES = {
    'default': {
        'ENGINE': 'django.db.backends.mysql',
        'NAME': 'topstory_prod',
        'USER': 'topstory_user',
        'PASSWORD': 'secure_password',
        'HOST': 'localhost',
        'PORT': '3306',
        'OPTIONS': {
            'init_command': "SET sql_mode='STRICT_TRANS_TABLES'",
        },
    }
}

# Security
SECRET_KEY = 'your-secret-key-here'
SECURE_SSL_REDIRECT = True
SECURE_HSTS_SECONDS = 31536000
SECURE_HSTS_INCLUDE_SUBDOMAINS = True
SECURE_HSTS_PRELOAD = True
SECURE_CONTENT_TYPE_NOSNIFF = True
SECURE_BROWSER_XSS_FILTER = True
X_FRAME_OPTIONS = 'DENY'

# Static files
STATIC_ROOT = '/var/www/topstory/static/'
MEDIA_ROOT = '/var/www/topstory/media/'

# Logging
LOGGING = {
    'version': 1,
    'disable_existing_loggers': False,
    'handlers': {
        'file': {
            'level': 'INFO',
            'class': 'logging.FileHandler',
            'filename': '/var/log/topstory/django.log',
        },
    },
    'loggers': {
        'django': {
            'handlers': ['file'],
            'level': 'INFO',
            'propagate': True,
        },
    },
}
```

## Server Setup

### 1. Install Dependencies

```bash
# Ubuntu/Debian
sudo apt update
sudo apt install python3 python3-pip python3-venv mysql-server nginx

# CentOS/RHEL
sudo yum update
sudo yum install python3 python3-pip mysql-server nginx
```

### 2. Create Application User

```bash
sudo useradd -m -s /bin/bash topstory
sudo usermod -aG www-data topstory
```

### 3. Setup Application Directory

```bash
sudo mkdir -p /var/www/topstory
sudo chown topstory:www-data /var/www/topstory
```

### 4. Deploy Application

```bash
cd /var/www/topstory
git clone <your-repository> .
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
```

### 5. Database Setup

```bash
# Create database
sudo mysql -u root -p
CREATE DATABASE topstory_prod;
CREATE USER 'topstory_user'@'localhost' IDENTIFIED BY 'secure_password';
GRANT ALL PRIVILEGES ON topstory_prod.* TO 'topstory_user'@'localhost';
FLUSH PRIVILEGES;
EXIT;

# Run migrations
python manage.py migrate --settings=topstory.settings_production
python manage.py loaddata newsapp/fixtures/initial_data.json --settings=topstory.settings_production
```

### 6. Collect Static Files

```bash
python manage.py collectstatic --settings=topstory.settings_production --noinput
```

## Gunicorn Configuration

Create `/var/www/topstory/gunicorn.conf.py`:

```python
bind = "127.0.0.1:8000"
workers = 3
worker_class = "sync"
worker_connections = 1000
max_requests = 1000
max_requests_jitter = 100
timeout = 30
keepalive = 2
preload_app = True
```

Create systemd service `/etc/systemd/system/topstory.service`:

```ini
[Unit]
Description=Top Story Django Application
After=network.target

[Service]
Type=notify
User=topstory
Group=www-data
WorkingDirectory=/var/www/topstory
Environment="PATH=/var/www/topstory/venv/bin"
Environment="DJANGO_SETTINGS_MODULE=topstory.settings_production"
ExecStart=/var/www/topstory/venv/bin/gunicorn --config gunicorn.conf.py topstory.wsgi:application
ExecReload=/bin/kill -s HUP $MAINPID
Restart=always

[Install]
WantedBy=multi-user.target
```

Start the service:

```bash
sudo systemctl daemon-reload
sudo systemctl enable topstory
sudo systemctl start topstory
```

## Nginx Configuration

Create `/etc/nginx/sites-available/topstory`:

```nginx
server {
    listen 80;
    server_name yourdomain.com www.yourdomain.com;
    return 301 https://$server_name$request_uri;
}

server {
    listen 443 ssl http2;
    server_name yourdomain.com www.yourdomain.com;

    ssl_certificate /etc/letsencrypt/live/yourdomain.com/fullchain.pem;
    ssl_certificate_key /etc/letsencrypt/live/yourdomain.com/privkey.pem;
    ssl_protocols TLSv1.2 TLSv1.3;
    ssl_ciphers ECDHE-RSA-AES256-GCM-SHA512:DHE-RSA-AES256-GCM-SHA512:ECDHE-RSA-AES256-GCM-SHA384:DHE-RSA-AES256-GCM-SHA384;
    ssl_prefer_server_ciphers off;

    client_max_body_size 20M;

    location /static/ {
        alias /var/www/topstory/static/;
        expires 1y;
        add_header Cache-Control "public, immutable";
    }

    location /media/ {
        alias /var/www/topstory/media/;
        expires 1y;
        add_header Cache-Control "public, immutable";
    }

    location / {
        proxy_pass http://127.0.0.1:8000;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
        proxy_redirect off;
    }
}
```

Enable the site:

```bash
sudo ln -s /etc/nginx/sites-available/topstory /etc/nginx/sites-enabled/
sudo nginx -t
sudo systemctl reload nginx
```

## SSL Certificate

Install Let's Encrypt SSL certificate:

```bash
sudo apt install certbot python3-certbot-nginx
sudo certbot --nginx -d yourdomain.com -d www.yourdomain.com
```

## Automated News Fetching

Set up a cron job to fetch news automatically:

```bash
# Edit crontab
sudo crontab -e

# Add this line to fetch news every 30 minutes
*/30 * * * * cd /var/www/topstory && /var/www/topstory/venv/bin/python manage.py fetch_news --settings=topstory.settings_production >> /var/log/topstory/fetch_news.log 2>&1
```

## Monitoring and Logging

### 1. Log Rotation

Create `/etc/logrotate.d/topstory`:

```
/var/log/topstory/*.log {
    daily
    missingok
    rotate 52
    compress
    delaycompress
    notifempty
    create 644 topstory www-data
}
```

### 2. Health Check

Create a simple health check endpoint in your views:

```python
from django.http import JsonResponse
from django.views.decorators.http import require_http_methods

@require_http_methods(["GET"])
def health_check(request):
    return JsonResponse({
        'status': 'healthy',
        'timestamp': timezone.now().isoformat()
    })
```

### 3. Monitoring Script

Create `/var/www/topstory/monitor.sh`:

```bash
#!/bin/bash
# Check if the application is running
if ! systemctl is-active --quiet topstory; then
    echo "Top Story service is down, restarting..."
    systemctl restart topstory
    # Send notification (email, Slack, etc.)
fi

# Check database connection
cd /var/www/topstory
source venv/bin/activate
python manage.py check --settings=topstory.settings_production
```

## Backup Strategy

### 1. Database Backup

Create `/var/www/topstory/backup_db.sh`:

```bash
#!/bin/bash
BACKUP_DIR="/var/backups/topstory"
DATE=$(date +%Y%m%d_%H%M%S)
mkdir -p $BACKUP_DIR

mysqldump -u topstory_user -p topstory_prod > $BACKUP_DIR/db_backup_$DATE.sql
gzip $BACKUP_DIR/db_backup_$DATE.sql

# Keep only last 7 days of backups
find $BACKUP_DIR -name "db_backup_*.sql.gz" -mtime +7 -delete
```

### 2. Media Files Backup

```bash
#!/bin/bash
BACKUP_DIR="/var/backups/topstory"
DATE=$(date +%Y%m%d_%H%M%S)

tar -czf $BACKUP_DIR/media_backup_$DATE.tar.gz /var/www/topstory/media/
find $BACKUP_DIR -name "media_backup_*.tar.gz" -mtime +7 -delete
```

## Performance Optimization

### 1. Database Optimization

```python
# Add to settings_production.py
DATABASES['default']['OPTIONS'].update({
    'init_command': "SET sql_mode='STRICT_TRANS_TABLES'",
    'charset': 'utf8mb4',
})

# Enable query caching
CACHES = {
    'default': {
        'BACKEND': 'django.core.cache.backends.redis.RedisCache',
        'LOCATION': 'redis://127.0.0.1:6379/1',
    }
}
```

### 2. Static File Optimization

```bash
# Install and configure Redis
sudo apt install redis-server
sudo systemctl enable redis-server
sudo systemctl start redis-server
```

### 3. CDN Integration

Consider using a CDN like CloudFlare for static assets and better global performance.

## Security Checklist

- [ ] Change default database passwords
- [ ] Use strong SECRET_KEY
- [ ] Enable HTTPS with proper SSL configuration
- [ ] Set up firewall rules
- [ ] Regular security updates
- [ ] Monitor logs for suspicious activity
- [ ] Use environment variables for sensitive data
- [ ] Implement rate limiting
- [ ] Regular backups
- [ ] Database access restrictions

## Troubleshooting

### Common Issues

1. **Static files not loading**: Check Nginx configuration and file permissions
2. **Database connection errors**: Verify database credentials and network connectivity
3. **SSL certificate issues**: Check certificate validity and Nginx configuration
4. **Memory issues**: Monitor server resources and adjust Gunicorn worker count

### Log Locations

- Application logs: `/var/log/topstory/django.log`
- Nginx logs: `/var/log/nginx/access.log`, `/var/log/nginx/error.log`
- System logs: `/var/log/syslog`

### Useful Commands

```bash
# Check service status
sudo systemctl status topstory

# View logs
sudo journalctl -u topstory -f

# Test Nginx configuration
sudo nginx -t

# Reload services
sudo systemctl reload nginx
sudo systemctl restart topstory
```

This deployment guide provides a solid foundation for running Top Story in production. Adjust configurations based on your specific requirements and infrastructure.
