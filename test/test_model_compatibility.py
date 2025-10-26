#!/usr/bin/env python3
"""
模型兼容性测试
测试当前配置的模型是否支持多模态功能
"""

import asyncio
import base64
import os
import sys

# 添加项目根目录到路径
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from openai import AsyncOpenAI, APIError
from config.settings import OPENAI_API_KEY, OPENAI_BASE_URL, MULTIMODAL_MODEL, CHAT_MODEL

async def test_model_compatibility():
    """测试模型兼容性"""
    print("🔍 模型兼容性测试")
    print("=" * 50)

    # 创建OpenAI客户端
    client = AsyncOpenAI(
        api_key=OPENAI_API_KEY,
        base_url=OPENAI_BASE_URL
    )

    # 创建一个简单的base64编码的测试图片（1x1像素的透明PNG）
    test_image = "iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAYAAAAfFcSJAAAADUlEQVR42mNkYPhfDwAChwGA60e6kgAAAABJRU5ErkJggg=="

    # 测试多模态模型
    models_to_test = [MULTIMODAL_MODEL, CHAT_MODEL]

    for model in models_to_test:
        print(f"\n📋 测试模型: {model}")
        print("-" * 30)

        try:
            # 测试文本聊天
            print("🔄 测试文本聊天...")
            response = await client.chat.completions.create(
                model=model,
                messages=[
                    {"role": "user", "content": "你好，请简单介绍一下自己"}
                ],
                max_tokens=50
            )
            print(f"✅ 文本聊天成功: {response.choices[0].message.content[:50]}...")

            # 测试图片分析
            print("🖼️ 测试图片分析...")
            try:
                response = await client.chat.completions.create(
                    model=model,
                    messages=[
                        {
                            "role": "user",
                            "content": [
                                {"type": "text", "text": "请描述这张图片的内容"},
                                {
                                    "type": "image_url",
                                    "image_url": {
                                        "url": f"data:image/png;base64,{test_image}"
                                    }
                                }
                            ]
                        }
                    ],
                    max_tokens=100
                )
                print(f"✅ 图片分析成功: {response.choices[0].message.content[:50]}...")
                print(f"🎯 模型 {model} 支持多模态功能")

            except APIError as e:
                error_msg = str(e).lower()
                if any(keyword in error_msg for keyword in ['model', 'unsupported', 'invalid', '514', '500']):
                    print(f"❌ 模型 {model} 不支持多模态功能")
                    print(f"   错误信息: {str(e)[:100]}...")
                else:
                    print(f"⚠️ 图片分析其他错误: {str(e)[:100]}...")

            except Exception as e:
                print(f"❌ 图片分析失败: {str(e)[:100]}...")

        except Exception as e:
            print(f"❌ 模型 {model} 测试失败: {str(e)[:100]}...")

    print("\n" + "=" * 50)
    print("📊 测试总结")
    print(f"多模态模型: {MULTIMODAL_MODEL}")
    print(f"对话模型: {CHAT_MODEL}")
    print("\n💡 建议：")
    print("- 如果多模态模型不支持图片功能，系统会自动回退到对话模型")
    print("- 您可以在 .env 文件中修改模型配置")

async def test_available_models():
    """测试可用的模型列表"""
    print("\n🔍 测试可用模型列表")
    print("=" * 50)

    client = AsyncOpenAI(
        api_key=OPENAI_API_KEY,
        base_url=OPENAI_BASE_URL
    )

    try:
        models = await client.models.list()
        print(f"✅ 获取到 {len(models.data)} 个可用模型")

        # 显示前10个模型
        print("\n📋 前10个可用模型：")
        for model in models.data[:10]:
            print(f"  - {model.id}")

        # 检查是否有支持多模态的模型
        multimodal_keywords = ['vision', 'vl', 'multimodal', 'gpt-4', 'qwen-vl']
        multimodal_models = []

        for model in models.data:
            if any(keyword in model.id.lower() for keyword in multimodal_keywords):
                multimodal_models.append(model.id)

        if multimodal_models:
            print(f"\n🎯 发现 {len(multimodal_models)} 个可能支持多模态的模型：")
            for model in multimodal_models:
                print(f"  - {model}")
        else:
            print("\n⚠️ 未发现明确支持多模态的模型")

    except Exception as e:
        print(f"❌ 获取模型列表失败: {str(e)}")

if __name__ == "__main__":
    print("🚀 开始模型兼容性测试")

    if not OPENAI_API_KEY or OPENAI_API_KEY == "your_openai_api_key_here":
        print("❌ 请先在 .env 文件中设置有效的 OPENAI_API_KEY")
        exit(1)

    # 运行测试
    asyncio.run(test_model_compatibility())
    asyncio.run(test_available_models())