# 旅游网站前后端实战工作流说明（基于当前 Code-Agent）

本文用一个具体案例说明：如何让当前的 Code-Agent 自动完成一个“前后端一体”的简单旅游网站开发任务。

目标读者：

- 想看懂智能体如何从一句需求变成可运行代码的人。
- 需要在面试中讲清楚“不是只会调 API，而是会做工程化工作流”的同学。

---

## 1. 案例目标

我们定义一个最小可演示旅游网站需求：

1. 前端页面：
   - 首页展示旅游目的地列表。
   - 支持按预算筛选（低预算、中预算、高预算）。
   - 点击卡片可查看详情。

2. 后端接口：
   - GET /api/destinations：返回列表。
   - GET /api/destinations/{id}：返回单个景点详情。
   - GET /api/recommendations?budget=mid&days=3：返回推荐路线。

3. 测试要求：
   - 后端接口基础单元测试通过。
   - 至少覆盖“有效参数”和“非法参数”两类情况。

---

## 2. 一句话理解这个工作流

一句用户任务 -> 代码库检索（RAG）-> 规划补丁 -> 安全写入 -> 自动测试 -> 失败自修复 -> 输出最终结果。

这是一条可观测、可回滚、可重复执行的自动化链路。

补充：当前系统已经支持“稳定脚手架模式”。当任务描述命中“开发/创建 + 旅游 + 网站”意图时，即使不依赖模型返回，也会确定性生成本地项目目录和文件。

---

## 3. 端到端详细流程（以旅游网站为例）

## 3.1 用户发起任务

用户在前端控制台输入类似任务：

“请为旅游网站新增预算筛选功能，后端提供推荐接口，并补充测试。”

前端通过 SSE 工作流接口发请求：

- 路由：/api/workflow/stream
- 参数：
  - task：自然语言任务描述。
  - reindex：是否重建索引。

对应入口文件：

- [backend/app.py](backend/app.py)

---

## 3.2 工作流启动与事件流

编排器启动后会持续产生阶段事件，前端实时展示：

1. status
2. index
3. retrieve
4. plan
5. apply
6. test
7. repair（如失败）
8. done

对应核心实现：

- [backend/code_agent/workflow.py](backend/code_agent/workflow.py)

---

## 3.3 代码库检索（RAG）阶段

这一阶段是“让模型先看懂项目再动手”。

处理过程：

1. 扫描仓库文件。
2. 对 Python 文件进行 AST 分块。
3. 其他文件走窗口切片分块。
4. 将 chunk 建索引（有 Chroma 用向量检索；没有则词法检索）。
5. 用用户问题做多查询扩展后召回上下文。

对应实现：

- [backend/code_agent/rag.py](backend/code_agent/rag.py)

### AST 分块在这个案例里如何发挥作用

比如后端已有文件包含：

- get_destinations
- get_destination_detail
- build_itinerary

AST 分块会把这些函数作为独立语义单元，而不是把整文件硬切成固定行数块。

好处：

- 模型更容易拿到完整函数上下文。
- 减少“改错位置”和“只改到半截逻辑”。
- 对增量补丁（按行号修改）更友好。

---

## 3.4 规划阶段（Agent 决策）

检索结束后，进入计划生成。

当前实现有两条路径：

1. Tool Calling 主路径
   - 模型可调用 read_file_excerpt、search_codebase、submit_patch_plan。
   - 模型先读取或搜索，再提交结构化补丁计划。

2. JSON 回退路径
   - 如果 Tool Calling 失败，要求模型直接输出严格 JSON。

补丁计划结构包括：

- analysis：本轮决策说明。
- operations：要修改的文件、起止行、新文本。
- test_commands：修改后要执行的测试命令。

在旅游网站例子中，模型可能会给出这种计划：

1. 修改后端路由文件，新增 recommendations 接口。
2. 修改服务层，新增 budget + days 推荐逻辑。
3. 修改前端页面，新增预算筛选控件与请求参数拼装。
4. 新增测试文件，覆盖推荐接口正常和异常入参。

---

## 3.5 补丁应用阶段（Diff + 安全）

系统不会直接覆盖整个文件，而是应用行号级增量操作。

关键安全机制：

1. 路径沙箱
   - 任何 patch 文件路径都必须在工作区根目录内。
   - 像 ../xxx 这种越界路径会被拒绝。

2. 行号校验
   - start_line 和 end_line 必须在当前文件合法范围内。

3. 快照记录
   - 真正写入前，先记录原始内容到 snapshot。

对应实现：

- [backend/code_agent/diff_editor.py](backend/code_agent/diff_editor.py)

---

## 3.6 什么是 Snapshot 回滚

当系统改坏了代码，或者你不满意结果，可以把改动恢复到某次写入前状态。

回滚原理：

1. 每轮 apply 前，记录被改文件“旧内容”。
2. 保存到 .code-agent/snapshots/ 下的时间戳 JSON。
3. 回滚时读取该 JSON，把旧内容写回原文件。

在旅游网站场景中，假设模型把预算筛选条件写反了：

- 本轮测试失败后可以继续自动修复。
- 若修复后仍不满意，你可用 snapshot 一键恢复到改动前版本。

---

## 3.7 自动测试与自修复闭环

补丁落地后，系统会自动运行测试（默认 pytest）。

如果失败：

1. 提取 stdout / stderr 关键错误。
2. 将错误信息作为下一轮上下文输入模型。
3. 再生成更小范围 patch。
4. 再执行测试。

直到：

- 测试通过，或
- 达到最大修复轮次。

对应实现：

- [backend/code_agent/testing_loop.py](backend/code_agent/testing_loop.py)
- [backend/code_agent/workflow.py](backend/code_agent/workflow.py)

这就是“生成 -> 执行 -> 报错 -> 修复”的工程闭环。

---

## 3.8 前端如何实时看到全过程

前端不是等后端全部执行完才拿结果，而是通过 SSE 持续接收阶段事件。

前端会依次渲染：

- 当前阶段名称。
- 规划出的文件列表。
- 测试是否通过。
- 失败日志摘要。
- 最终 done 状态。

对应实现：

- [backend/code_agent/sse.py](backend/code_agent/sse.py)
- [frontend/index.html](frontend/index.html)

---

## 4. 启动流程（以旅游网站开发任务为例）

说明：按你当前要求，使用 conda 环境，不使用 venv。

1. 创建 conda 环境（首次）：

   conda create -n code-agent python=3.11 -y

2. 激活环境：

   conda activate code-agent

3. 安装 ChromaDB：

   conda install -c conda-forge chromadb -y

4. 安装项目其余依赖：

   pip install -r requirements.txt

5. 配置环境变量：

   copy .env.example .env

   然后在 .env 中配置 OPENAI_API_KEY。

6. 启动后端：

   python backend/app.py

7. 打开前端：

   浏览器打开 frontend/index.html。

8. 输入旅游网站任务并执行：

   例如“新增旅游目的地预算筛选、推荐接口和对应测试”。

9. 观察事件流和结果：

   重点看 plan/apply/test/repair/done 五个事件。

10. 如果需要执行测试命令：

   前端会先弹窗确认，确认后请求会带上 allow_shell=true。
   如果未授权，后端会返回 command_request 事件，提示需要二次授权。

11. 如果需要模型能力：

   前端支持输入 api_key 并透传给后端；后端会在本次流程中使用该 key。

---

## 5. 你可以怎么在面试里讲这个案例

可以按下面结构讲：

1. 我不是直接让模型吐整文件，而是让它先检索仓库，再生成最小补丁。
2. 写入前做路径和行号校验，写入后自动跑测试。
3. 测试失败会把错误堆栈反馈给模型做二次修复。
4. 每次写入都有 snapshot，可回滚，工程风险可控。
5. 前端通过 SSE 实时展示全链路状态，具备可观测性。

这个说法能明显区分“玩具聊天机器人”和“工程化代码代理”。

---

## 6. 当前版本边界与后续增强建议

当前边界：

1. 前端示例还是轻量页面，不是完整 Vue 工程。
2. 没有内置数据库迁移流程。
3. 回滚函数已有，但还没暴露独立 rollback API。

增强建议：

1. 新增 rollback API + 前端按钮。
2. 引入 Git 自动提交（每轮成功后自动 commit）。
3. 为前后端分别加测试矩阵（API 测试 + UI E2E 测试）。
4. 将推荐逻辑从规则升级为可配置策略引擎。
