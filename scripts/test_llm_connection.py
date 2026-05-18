import os
from dotenv import load_dotenv
from langchain_openai import ChatOpenAI

# 1. 加载 .env 中的配置
load_dotenv()

def test_llm_connection():
    # 获取配置
    api_key = os.getenv("OPENAI_API_KEY")
    base_url = os.getenv("CODE_AGENT_BASE_URL")
    model_name = os.getenv("CODE_AGENT_MODEL", "gpt-4o-mini")

    print(f"--- LLM 连通性测试 ---")
    print(f"使用的模型: {model_name}")
    print(f"API 基础地址: {base_url if base_url else '默认 (OpenAI)'}")
    print(f"API Key: {'已设置 (开头为 ' + api_key[:6] + '...)' if api_key else '未设置'}")
    print("-" * 20)

    if not api_key:
        print("[!] 错误: 请先在 .env 文件中设置 OPENAI_API_KEY")
        return

    try:
        # 2. 初始化 LLM (应用我们刚才修改的 base_url 逻辑)
        llm = ChatOpenAI(
            model=model_name,
            temperature=0.7,
            openai_api_key=api_key,
            base_url=base_url
        )

        # 3. 发送测试消息
        print("正在发送测试请求，请稍候...")
        response = llm.predict("你好，请简短回答：你是谁？")
        
        print(f"\n[成功] 收到回复:")
        print(f"AI: {response}")
        print("-" * 20)
        print("结论: 你的 API 配置完全正确，项目可以正常使用！")

    except Exception as e:
        print(f"\n[失败] 无法连接到 API:")
        print(f"报错详情: {e}")
        print("\n[排查建议]:")
        if "401" in str(e):
            print("- 请检查 API Key 是否填写正确。")
        elif "404" in str(e):
            print("- 请检查 base_url 是否填写正确 (例如硅基流动应为 https://api.siliconflow.cn/v1)。")
        elif "model_not_found" in str(e).lower():
            print(f"- 模型名称 '{model_name}' 在该平台上不存在，请检查拼写。")
        else:
            print("- 请检查网络连接或代理设置。")

if __name__ == "__main__":
    test_llm_connection()
