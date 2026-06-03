-- =====================================================
-- 广东政府采购信息智能分析平台 - 数据库初始化脚本
-- 作者：劳晏靖 (2420601305)
-- 创建时间：2025-03
-- =====================================================

-- 创建数据库
DROP DATABASE IF EXISTS gov_procurement;
CREATE DATABASE gov_procurement CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
USE gov_procurement;

-- =====================================================
-- 1. 公告信息表 (核心表)
-- =====================================================
CREATE TABLE tb_announcement (
    id BIGINT AUTO_INCREMENT PRIMARY KEY COMMENT '公告ID',
    title VARCHAR(500) NOT NULL COMMENT '公告标题',
    url VARCHAR(500) NOT NULL UNIQUE COMMENT '公告原文链接',
    source VARCHAR(100) NOT NULL COMMENT '来源网站（如：广东省政府采购网）',
    region VARCHAR(50) NOT NULL DEFAULT '广东省' COMMENT '所属地区',
    publish_time DATETIME NOT NULL COMMENT '发布时间',
    content TEXT NOT NULL COMMENT '公告正文内容',
    
    -- LLM提取的结构化字段
    procurement_type VARCHAR(20) DEFAULT NULL COMMENT '采购类别（货物/服务/工程）',
    budget_amount DECIMAL(15,2) DEFAULT NULL COMMENT '预算金额（单位：万元）',
    qualification TEXT DEFAULT NULL COMMENT '资质要求',
    bidding_deadline DATETIME DEFAULT NULL COMMENT '投标截止时间',
    contact_person VARCHAR(100) DEFAULT NULL COMMENT '联系人姓名',
    contact_phone VARCHAR(50) DEFAULT NULL COMMENT '联系电话',
    contact_email VARCHAR(100) DEFAULT NULL COMMENT '联系邮箱',
    
    -- 系统字段
    llm_parsed BOOLEAN DEFAULT FALSE COMMENT '是否已LLM解析',
    llm_parse_time DATETIME DEFAULT NULL COMMENT 'LLM解析时间',
    view_count INT DEFAULT 0 COMMENT '浏览次数',
    is_deleted BOOLEAN DEFAULT FALSE COMMENT '是否删除（软删除）',
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
    updated_at DATETIME DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP COMMENT '更新时间',
    
    -- 索引优化
    INDEX idx_source (source),
    INDEX idx_region (region),
    INDEX idx_publish_time (publish_time DESC),
    INDEX idx_procurement_type (procurement_type),
    INDEX idx_budget_amount (budget_amount),
    INDEX idx_bidding_deadline (bidding_deadline),
    INDEX idx_created_at (created_at DESC),
    INDEX idx_region_time (region, publish_time DESC),
    INDEX idx_type_budget (procurement_type, budget_amount),
    FULLTEXT INDEX idx_fulltext_title (title) WITH PARSER ngram,
    FULLTEXT INDEX idx_fulltext_content (content) WITH PARSER ngram
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='政府采购公告表';

-- =====================================================
-- 2. 用户表
-- =====================================================
CREATE TABLE tb_user (
    id BIGINT AUTO_INCREMENT PRIMARY KEY COMMENT '用户ID',
    username VARCHAR(50) NOT NULL UNIQUE COMMENT '用户名',
    password VARCHAR(255) NOT NULL COMMENT '密码（加密存储）',
    email VARCHAR(100) DEFAULT NULL COMMENT '邮箱',
    phone VARCHAR(20) DEFAULT NULL COMMENT '手机号',
    real_name VARCHAR(50) DEFAULT NULL COMMENT '真实姓名',
    company_name VARCHAR(200) DEFAULT NULL COMMENT '所属公司',
    
    -- 状态字段
    is_active BOOLEAN DEFAULT TRUE COMMENT '是否激活',
    is_staff BOOLEAN DEFAULT FALSE COMMENT '是否管理员',
    last_login DATETIME DEFAULT NULL COMMENT '最后登录时间',
    
    -- 系统字段
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP COMMENT '注册时间',
    updated_at DATETIME DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP COMMENT '更新时间',
    
    INDEX idx_username (username),
    INDEX idx_email (email),
    INDEX idx_phone (phone)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='用户表';

-- =====================================================
-- 3. 商机预警规则表
-- =====================================================
CREATE TABLE tb_alert_rule (
    id BIGINT AUTO_INCREMENT PRIMARY KEY COMMENT '规则ID',
    user_id BIGINT NOT NULL COMMENT '用户ID',
    rule_name VARCHAR(100) NOT NULL COMMENT '规则名称',
    
    -- 预警条件（JSON格式存储）
    keywords JSON DEFAULT NULL COMMENT '关键词列表，如：["软件开发", "系统集成"]',
    regions JSON DEFAULT NULL COMMENT '关注地区列表，如：["广州市", "深圳市"]',
    procurement_types JSON DEFAULT NULL COMMENT '采购类别，如：["货物", "服务"]',
    min_budget DECIMAL(15,2) DEFAULT NULL COMMENT '最小预算金额（万元）',
    max_budget DECIMAL(15,2) DEFAULT NULL COMMENT '最大预算金额（万元）',
    
    -- 通知设置
    notify_email BOOLEAN DEFAULT TRUE COMMENT '是否邮件通知',
    notify_frequency VARCHAR(20) DEFAULT 'daily' COMMENT '通知频率（realtime/daily/weekly）',
    
    -- 状态字段
    is_active BOOLEAN DEFAULT TRUE COMMENT '是否启用',
    last_trigger_time DATETIME DEFAULT NULL COMMENT '上次触发时间',
    trigger_count INT DEFAULT 0 COMMENT '累计触发次数',
    
    -- 系统字段
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
    updated_at DATETIME DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP COMMENT '更新时间',
    
    FOREIGN KEY (user_id) REFERENCES tb_user(id) ON DELETE CASCADE,
    INDEX idx_user_id (user_id),
    INDEX idx_is_active (is_active)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='商机预警规则表';

-- =====================================================
-- 4. 预警记录表
-- =====================================================
CREATE TABLE tb_alert_record (
    id BIGINT AUTO_INCREMENT PRIMARY KEY COMMENT '记录ID',
    rule_id BIGINT NOT NULL COMMENT '规则ID',
    announcement_id BIGINT NOT NULL COMMENT '公告ID',
    
    -- 匹配信息
    match_reason TEXT COMMENT '匹配原因（如：匹配关键词"软件开发"）',
    is_read BOOLEAN DEFAULT FALSE COMMENT '是否已读',
    is_interested BOOLEAN DEFAULT NULL COMMENT '是否感兴趣（用户标记）',
    
    -- 系统字段
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
    
    FOREIGN KEY (rule_id) REFERENCES tb_alert_rule(id) ON DELETE CASCADE,
    FOREIGN KEY (announcement_id) REFERENCES tb_announcement(id) ON DELETE CASCADE,
    INDEX idx_rule_id (rule_id),
    INDEX idx_announcement_id (announcement_id),
    INDEX idx_is_read (is_read),
    INDEX idx_created_at (created_at DESC)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='预警记录表';

-- =====================================================
-- 5. 用户浏览历史表
-- =====================================================
CREATE TABLE tb_browse_history (
    id BIGINT AUTO_INCREMENT PRIMARY KEY COMMENT '历史ID',
    user_id BIGINT NOT NULL COMMENT '用户ID',
    announcement_id BIGINT NOT NULL COMMENT '公告ID',
    browse_duration INT DEFAULT 0 COMMENT '浏览时长（秒）',
    
    -- 系统字段
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP COMMENT '浏览时间',
    
    FOREIGN KEY (user_id) REFERENCES tb_user(id) ON DELETE CASCADE,
    FOREIGN KEY (announcement_id) REFERENCES tb_announcement(id) ON DELETE CASCADE,
    INDEX idx_user_id (user_id),
    INDEX idx_announcement_id (announcement_id),
    INDEX idx_created_at (created_at DESC)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='用户浏览历史表';

-- =====================================================
-- 6. 爬虫任务表
-- =====================================================
CREATE TABLE tb_crawl_task (
    id BIGINT AUTO_INCREMENT PRIMARY KEY COMMENT '任务ID',
    task_name VARCHAR(100) NOT NULL COMMENT '任务名称',
    spider_name VARCHAR(50) NOT NULL COMMENT '爬虫名称（如：gdgpo_spider）',
    
    -- 任务参数（JSON格式）
    task_params JSON DEFAULT NULL COMMENT '任务参数，如：{"start_date": "2025-03-01"}',
    
    -- 任务状态
    status VARCHAR(20) NOT NULL DEFAULT 'pending' COMMENT '状态（pending/running/success/failed/stopped）',
    progress INT DEFAULT 0 COMMENT '进度百分比（0-100）',
    
    -- 统计信息
    items_crawled INT DEFAULT 0 COMMENT '已抓取数量',
    items_saved INT DEFAULT 0 COMMENT '已保存数量',
    items_failed INT DEFAULT 0 COMMENT '失败数量',
    
    -- 时间信息
    start_time DATETIME DEFAULT NULL COMMENT '开始时间',
    end_time DATETIME DEFAULT NULL COMMENT '结束时间',
    duration INT DEFAULT 0 COMMENT '耗时（秒）',
    
    -- 错误信息
    error_msg TEXT DEFAULT NULL COMMENT '错误信息',
    error_trace TEXT DEFAULT NULL COMMENT '错误堆栈',
    
    -- 系统字段
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
    updated_at DATETIME DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP COMMENT '更新时间',
    
    INDEX idx_spider_name (spider_name),
    INDEX idx_status (status),
    INDEX idx_created_at (created_at DESC)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='爬虫任务表';

-- =====================================================
-- 7. 系统日志表
-- =====================================================
CREATE TABLE tb_system_log (
    id BIGINT AUTO_INCREMENT PRIMARY KEY COMMENT '日志ID',
    log_type VARCHAR(20) NOT NULL COMMENT '日志类型（info/warning/error）',
    module VARCHAR(50) NOT NULL COMMENT '模块名称（spider/api/llm）',
    action VARCHAR(100) NOT NULL COMMENT '操作名称',
    message TEXT COMMENT '日志消息',
    user_id BIGINT DEFAULT NULL COMMENT '操作用户ID',
    ip_address VARCHAR(50) DEFAULT NULL COMMENT 'IP地址',
    
    -- 系统字段
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
    
    INDEX idx_log_type (log_type),
    INDEX idx_module (module),
    INDEX idx_created_at (created_at DESC)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='系统日志表';

-- =====================================================
-- 8. 数据统计表（用于首页Dashboard）
-- =====================================================
CREATE TABLE tb_statistics (
    id BIGINT AUTO_INCREMENT PRIMARY KEY COMMENT '统计ID',
    stat_date DATE NOT NULL UNIQUE COMMENT '统计日期',
    
    -- 公告统计
    total_announcements INT DEFAULT 0 COMMENT '公告总数',
    new_announcements INT DEFAULT 0 COMMENT '新增公告数',
    total_budget DECIMAL(20,2) DEFAULT 0 COMMENT '总预算金额（万元）',
    
    -- 分类统计（JSON格式）
    type_distribution JSON DEFAULT NULL COMMENT '类别分布，如：{"货物": 100, "服务": 200}',
    region_distribution JSON DEFAULT NULL COMMENT '地区分布',
    budget_distribution JSON DEFAULT NULL COMMENT '预算区间分布',
    
    -- 系统字段
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
    updated_at DATETIME DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP COMMENT '更新时间',
    
    INDEX idx_stat_date (stat_date DESC)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='数据统计表';

-- =====================================================
-- 插入初始数据
-- =====================================================

-- 插入管理员账号（密码：admin123，实际使用时会通过Django加密）
INSERT INTO tb_user (username, password, email, real_name, is_active, is_staff) VALUES
('admin', 'pbkdf2_sha256$600000$placeholder', 'admin@example.com', '系统管理员', TRUE, TRUE);

-- 插入测试用户
INSERT INTO tb_user (username, password, email, real_name, company_name) VALUES
('testuser', 'pbkdf2_sha256$600000$placeholder', 'test@example.com', '测试用户', '测试公司');

-- 插入示例公告数据（用于测试）
INSERT INTO tb_announcement (
    title, url, source, region, publish_time, content, 
    procurement_type, budget_amount, llm_parsed
) VALUES
(
    '广东省某单位办公设备采购项目招标公告',
    'http://www.gdgpo.gov.cn/announcement/1',
    '广东省政府采购网',
    '广州市',
    '2025-03-10 10:00:00',
    '根据政府采购相关规定，现对广东省某单位办公设备采购项目进行公开招标...',
    '货物',
    150.00,
    FALSE
),
(
    '深圳市政务系统软件开发服务采购公告',
    'http://www.gdgpo.gov.cn/announcement/2',
    '深圳市政府采购网',
    '深圳市',
    '2025-03-11 14:30:00',
    '深圳市某单位拟采购政务系统软件开发服务，欢迎符合资格条件的供应商参加投标...',
    '服务',
    300.00,
    FALSE
);

-- =====================================================
-- 创建视图：用于快速查询统计数据
-- =====================================================

-- 每日新增公告统计视图
CREATE VIEW vw_daily_announcement_stats AS
SELECT 
    DATE(created_at) as stat_date,
    COUNT(*) as new_count,
    SUM(CASE WHEN budget_amount IS NOT NULL THEN budget_amount ELSE 0 END) as total_budget,
    COUNT(CASE WHEN procurement_type = '货物' THEN 1 END) as goods_count,
    COUNT(CASE WHEN procurement_type = '服务' THEN 1 END) as service_count,
    COUNT(CASE WHEN procurement_type = '工程' THEN 1 END) as project_count
FROM tb_announcement
WHERE is_deleted = FALSE
GROUP BY DATE(created_at);

-- 地区公告分布视图
CREATE VIEW vw_region_distribution AS
SELECT 
    region,
    COUNT(*) as announcement_count,
    SUM(CASE WHEN budget_amount IS NOT NULL THEN budget_amount ELSE 0 END) as total_budget,
    AVG(budget_amount) as avg_budget
FROM tb_announcement
WHERE is_deleted = FALSE
GROUP BY region
ORDER BY announcement_count DESC;

-- =====================================================
-- 数据库初始化完成提示
-- =====================================================
SELECT '数据库初始化完成！' as message;
SELECT CONCAT('共创建 ', COUNT(*), ' 张数据表') as tables_count 
FROM information_schema.tables 
WHERE table_schema = 'gov_procurement' AND table_type = 'BASE TABLE';

SELECT CONCAT('共创建 ', COUNT(*), ' 个视图') as views_count 
FROM information_schema.views 
WHERE table_schema = 'gov_procurement';
