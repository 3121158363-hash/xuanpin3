# 基础镜像
FROM python:3.12-slim

# 设置环境变量
ENV PYTHONDONTWRITEBYTECODE 1
ENV PYTHONUNBUFFERED 1

# 设置工作目录
WORKDIR /app

# -------------------------------------------------------
# 👇 魔法修改开始：更换阿里云源 (解决 apt-get 卡死) 👇
# -------------------------------------------------------
RUN sed -i 's/deb.debian.org/mirrors.aliyun.com/g' /etc/apt/sources.list.d/debian.sources

# 安装系统依赖 (现在会非常快)
RUN apt-get update && apt-get install -y netcat-openbsd && rm -rf /var/lib/apt/lists/*

# 复制依赖文件
COPY requirements.txt /app/

# -------------------------------------------------------
# 👇 魔法修改：更换清华源 (解决 pip install 慢) 👇
# -------------------------------------------------------
RUN pip install --no-cache-dir -i https://pypi.tuna.tsinghua.edu.cn/simple -r requirements.txt

# 复制代码到容器
# 注意：通常这里用 . 就可以，这代表把当前目录下所有文件拷进去
COPY . /app/

# 暴露端口
EXPOSE 8000

# 启动命令
CMD ["gunicorn", "core.wsgi:application", "--bind", "0.0.0.0:8000"]