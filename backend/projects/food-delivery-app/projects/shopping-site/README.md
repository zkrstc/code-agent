# 购物网站 - Premium Shopping Experience

一个现代化的购物网站，具有优雅的用户界面和完整的电商功能。

## 功能特性

### 🛍️ 商品展示
- 精美的商品卡片设计
- 分类浏览功能
- 库存实时显示
- 响应式布局

### 🛒 购物车系统
- 添加/移除商品
- 数量调整
- 实时价格计算
- 库存检查

### 💳 订单管理
- 安全的结账流程
- 订单确认
- 库存自动更新

### 🎨 现代化设计
- Glassmorphism 效果
- 渐变色彩方案
- 流畅动画效果
- 移动端适配

## 技术栈

### 后端
- **Flask** - Python Web 框架
- **SQLite** - 轻量级数据库
- **Flask-CORS** - 跨域资源共享

### 前端
- **HTML5** - 语义化标记
- **Tailwind CSS** - 实用优先的 CSS 框架
- **Vanilla JavaScript** - 原生 JS 功能
- **Font Awesome** - 图标库

## 项目结构

```
shopping-site/
├── backend/
│   ├── app.py              # Flask 应用主文件
│   ├── requirements.txt    # Python 依赖
│   └── shopping.db         # SQLite 数据库（自动生成）
├── frontend/
│   ├── index.html          # 主页面
│   ├── styles.css          # 自定义样式
│   └── script.js           # 前端逻辑
└── README.md               # 项目说明
```

## 快速开始

### 1. 环境准备

确保您的系统已安装：
- Python 3.7+
- pip

### 2. 后端设置

```bash
# 进入后端目录
cd backend

# 创建虚拟环境（推荐）
python -m venv venv

# 激活虚拟环境
# Windows:
venv\Scripts\activate
# macOS/Linux:
source venv/bin/activate

# 安装依赖
pip install -r requirements.txt

# 启动后端服务
python app.py
```

后端服务将在 `http://localhost:5000` 启动

### 3. 前端设置

```bash
# 在新终端中，进入前端目录
cd frontend

# 使用任意 HTTP 服务器启动前端
# Python 3:
python -m http.server 3000

# 或使用 Node.js:
npx serve . -p 3000

# 或使用 Live Server 扩展（VS Code）
```

前端将在 `http://localhost:3000` 启动

### 4. 访问应用

打开浏览器访问 `http://localhost:3000`

## API 接口

### 商品相关
- `GET /api/products` - 获取所有商品
- `GET /api/products/<id>` - 获取单个商品详情
- `GET /api/categories` - 获取所有分类

### 订单相关
- `POST /api/orders` - 创建新订单
- `GET /api/orders/<id>` - 获取订单详情

## 数据库结构

### Products 表
- `id` - 商品 ID
- `name` - 商品名称
- `description` - 商品描述
- `price` - 价格
- `category` - 分类
- `image_url` - 图片链接
- `stock` - 库存数量
- `created_at` - 创建时间

### Orders 表
- `id` - 订单 ID
- `customer_name` - 客户姓名
- `customer_email` - 客户邮箱
- `total_amount` - 总金额
- `status` - 订单状态
- `created_at` - 创建时间

### Order Items 表
- `id` - 项目 ID
- `order_id` - 订单 ID
- `product_id` - 商品 ID
- `quantity` - 数量
- `price` - 价格

## 示例商品

系统预置了以下示例商品：

### 电子产品
- iPhone 15 Pro - ¥999.99
- MacBook Pro - ¥1999.99
- AirPods Pro - ¥249.99

### 时尚服饰
- Nike Air Max - ¥129.99
- Leather Jacket - ¥299.99
- Watch - ¥199.99

### 家居用品
- Coffee Maker - ¥89.99
- Desk Lamp - ¥45.99

## 开发说明

### 添加新功能

1. **后端 API**：在 `app.py` 中添加新的路由
2. **前端功能**：在 `script.js` 中添加相应的 JavaScript 函数
3. **样式调整**：在 `styles.css` 中添加或修改样式

### 自定义样式

项目使用 Tailwind CSS 作为基础框架，自定义样式在 `styles.css` 中：

- **Glassmorphism 效果**：`.glass` 类
- **渐变按钮**：`.btn-primary` 类
- **动画效果**：`@keyframes` 定义

### 响应式设计

- 移动端：`< 768px`
- 平板：`768px - 1024px`
- 桌面：`> 1024px`

## 部署建议

### 生产环境

1. **后端部署**：
   - 使用 Gunicorn 或 uWSGI
   - 配置 Nginx 反向代理
   - 设置环境变量

2. **前端部署**：
   - 构建生产版本
   - 使用 CDN 加速静态资源
   - 启用 Gzip 压缩

3. **数据库**：
   - 考虑迁移到 PostgreSQL 或 MySQL
   - 设置定期备份

## 故障排除

### 常见问题

1. **CORS 错误**：确保后端正确配置了 Flask-CORS
2. **数据库连接失败**：检查 SQLite 文件权限
3. **图片加载失败**：检查图片 URL 是否可访问

### 调试模式

后端默认以调试模式运行，生产环境请关闭：

```python
app.run(debug=False, port=5000)
```

## 贡献指南

1. Fork 项目
2. 创建功能分支
3. 提交更改
4. 推送到分支
5. 创建 Pull Request

## 许可证

MIT License

## 联系方式

如有问题或建议，请创建 Issue 或联系开发团队。

---

**享受购物体验！** 🛍️✨