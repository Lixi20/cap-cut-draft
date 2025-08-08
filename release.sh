#!/usr/bin/sh

service_name=cap_cut

echo "正在拉取最新代码..."
git pull || { echo "git pull 失败"; exit 1; }

# 创建运行用户（如果不存在）
id ${service_name} || useradd --comment CapCut --home-dir /var/lib/${service_name} --shell /sbin/nologin --create-home --system --user-group ${service_name}

# 创建目录并设置权限
mkdir -p /var/cache/capcut/ /var/log/${service_name}/ /var/log/${service_name}/backup
chown -R ${service_name}:${service_name} /var/cache/capcut/

# 拷贝 service 文件和配置文件
echo y | cp ${service_name}.service /usr/lib/systemd/system/${service_name}.service

# 检查日志文件是否存在，存在则备份
if [ -f /var/log/${service_name}/${service_name}.log ]; then
    # 创建带时间戳的备份文件名
    backup_file="/var/log/${service_name}/backup/${service_name}$(date +%Y%m%d_%H%M%S).log"

    # 复制当前日志到备份目录
    cp /var/log/${service_name}/${service_name}.log "$backup_file"

    # 清空原日志文件（或者可以选择保留并轮转）
    cat /dev/null > /var/log/${service_name}/${service_name}.log

    echo "日志已备份至 $backup_file"
fi

# 确保日志文件存在并设置正确的权限
touch /var/log/${service_name}/${service_name}.log
chown ${service_name}:${service_name} /var/log/${service_name}/${service_name}.log /var/log/${service_name}/${service_name}.log
chown -R ${service_name}:${service_name} /var/log/${service_name}/backup

# 重载服务并启动
systemctl daemon-reload
systemctl enable ${service_name}
systemctl restart ${service_name}
systemctl status ${service_name}
