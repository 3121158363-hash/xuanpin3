# 使用 ARG 定义镜像源变量，并提供一个默认值
ARG DOCKER_MIRROR_REGISTRY=docker.1ms.run
# 基础镜像
FROM ${DOCKER_MIRROR_REGISTRY}/python:3.12-slim

# 设置环境变量
ENV PYTHONDONTWRITEBYTECODE 1
ENV PYTHONUNBUFFERED 1

# 设置工作目录
WORKDIR /app

# 安装系统依赖
# 在使用国内镜像源时，通常不需要更换 apt 源
RUN apt-get update && apt-get install -y netcat-openbsd && rm -rf /var/lib/apt/lists/*

# 复制依赖文件
COPY requirements.txt /app/

# 使用 pip 配置来持久化镜像源设置，这是一个更专业的做法
RUN pip config set global.index-url https://pypi.tuna.tsinghua.edu.cn/simple
RUN pip install --no-cache-dir -r requirements.txt

# 复制代码到容器
# 注意：通常这里用 . 就可以，这代表把当前目录下所有文件拷进去
COPY . /app/

# 暴露端口
EXPOSE 8000

# 启动命令
CMD ["gunicorn", "core.wsgi:application", "--bind", "0.0.0.0:8000"]