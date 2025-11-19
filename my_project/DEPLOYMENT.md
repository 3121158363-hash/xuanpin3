# 生产环境部署指南 (单台服务器)

本指南旨在帮助开发者在单台全新的腾讯云服务器 (Ubuntu 22.04) 上完成生产环境的部署。

## 简介

本部署方案采用 Docker 和 Docker Compose，将整个应用（包括前端、后端、数据库、缓存和反向代理）容器化，实现快速、可靠的“一键启动”。

- **反向代理**: [Caddy](https://caddyserver.com/) 被用作反向代理，它将自动处理 HTTPS 证书的申请和续期，极大简化了 SSL 的配置。
- **后端**: Django + Celery
- **前端**: React (Vite)
- **数据库**: PostgreSQL
- **缓存/消息队列**: Redis

## 前提条件

在开始之前，请确保您已满足以下条件：

1.  **一台腾讯云服务器**: 已购买一台运行 Ubuntu 22.04 操作系统的服务器。
2.  **一个域名**: 准备一个已经完成 ICP 备案的域名，并将其 DNS A 记录指向您服务器的公网 IP 地址。
3.  **基础软件安装**: 在服务器上安装好 `Git`, `Docker` 和 `Docker Compose`。您可以使用宝塔面板或通过命令行手动安装。
4.  **安全组配置**: 在腾讯云控制台的服务器安全组中，确保已放行 `80` (HTTP) 和 `443` (HTTPS) 端口的入站流量。

---

## 部署步骤

### 步骤一：获取代码

通过 SSH 登录到您的服务器，并从 GitHub 克隆项目代码。

```bash
git clone <your-repository-url>
cd <your-repository-directory>
```

### 步骤二：配置环境变量

项目的所有敏感信息和环境特定配置都通过一个 `.env` 文件进行管理。首先，复制模板文件。

```bash
cp .env.example .env
```

接下来，编辑 `.env` 文件，填入您的真实配置。

```bash
nano .env
```

**请务必仔细填写以下所有字段：**

```dotenv
# .env

# Django Core & Database
# 建议使用强随机字符串作为 SECRET_KEY
SECRET_KEY='your-super-secret-key'
POSTGRES_DB=xuanpin
POSTGRES_USER=admin
# 建议使用安全的强密码
POSTGRES_PASSWORD='your-strong-postgres-password'

# Frontend API URL
# 将 your-domain.com 替换为您的真实域名
VITE_API_BASE_URL='https://your-domain.com/api'

# Third-Party API Keys (按需填写)
TMAPI_API_KEY=''
SEMRUSH_API_KEY=''
SCRAPERAPI_API_KEY=''
APIFY_API_KEY=''

# Stripe Payment Gateway (按需填写)
STRIPE_PUBLISHABLE_KEY=''
STRIPE_SECRET_KEY=''
STRIPE_WEBHOOK_SECRET=''
STRIPE_PRO_PRICE_ID=''
STRIPE_PREMIUM_PRICE_ID=''
```

编辑完成后，按 `Ctrl+X`，然后按 `Y` 和 `Enter` 保存并退出。

**重要提示**: `.env` 文件包含极其敏感的信息，切勿将其提交到任何 Git 仓库中。项目根目录的 `.gitignore` 文件已默认包含此规则。

### 步骤三：配置域名

为了让 Caddy 能够自动为您申请 SSL 证书，您需要将配置文件中的占位符替换为您的真实域名。

编辑 `Caddyfile` 文件：

```bash
nano Caddyfile
```

将其中的内容：

```Caddyfile
:80 {
    # ...
}
```

修改为您的域名，例如：

```Caddyfile
your-domain.com {
    # ...
}
```

修改后的 `Caddyfile` 应如下所示：

```Caddyfile
your-domain.com {
    # Caddy 会自动处理 HTTPS
    # 将流量反向代理到前端容器
    reverse_proxy /api/* {
        to backend:8000
    }

    reverse_proxy /* {
        to frontend:80
    }
}
```

按 `Ctrl+X`，然后按 `Y` 和 `Enter` 保存并退出。

### 步骤四：一键启动应用

现在，所有配置都已完成。执行以下命令，Docker Compose 将会构建所有服务的镜像，并在后台启动容器。

```bash
sudo docker compose up --build -d
```

`--build` 参数会强制重新构建镜像，确保您的所有配置更改都已生效。`-d` 参数使容器在后台（detached mode）运行。

第一次启动会花费几分钟时间，因为 Docker 需要下载基础镜像并构建您的应用。

### 步骤五：验证部署

您可以通过以下方式验证部署是否成功：

1.  **查看容器状态**:
    ```bash
    sudo docker compose ps
    ```
    您应该能看到所有服务（`backend`, `frontend`, `caddy`, `db`, `redis` 等）都处于 `running` 或 `up` 状态。

2.  **访问您的域名**: 在浏览器中打开 `https://your-domain.com`。由于 Caddy 正在为您申请 SSL 证书，第一次访问可能需要几十秒的延迟。成功后，您应该能看到应用的前端登录页面。

3.  **创建超级管理员**:
    为了管理后台，您需要创建一个超级用户。

    ```bash
    sudo docker compose exec backend python manage.py createsuperuser
    ```
    按照提示输入用户名、邮箱和密码即可。

---

## 日常维护

### 查看日志

要实时查看所有服务的日志，可以运行：
```bash
sudo docker compose logs -f
```

如果只想查看特定服务的日志（例如 `backend`）：
```bash
sudo docker compose logs -f backend
```

### 停止服务

要停止所有正在运行的服务：
```bash
sudo docker compose down
```

### 更新应用

当您的代码库有更新后，可以按照以下步骤来部署新版本：

1.  **拉取最新代码**:
    ```bash
    git pull origin main
    ```

2.  **重新构建并启动**:
    ```bash
    sudo docker compose up --build -d
    ```

Docker Compose 会智能地只重新构建那些有代码变动的服务。

### 进入容器执行命令

如果您需要进入后端容器执行 `manage.py` 命令（例如数据迁移）：

```bash
# 进入容器的 bash shell
sudo docker compose exec backend bash

# 在容器内执行命令
python manage.py migrate
exit
```
