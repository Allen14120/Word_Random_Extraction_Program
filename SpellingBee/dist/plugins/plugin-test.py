def on_load():
    print("测试插件已加载")

def on_enable():
    print("测试插件已启用")

def process_word_list(word_list):
    print("[测试插件] 正在处理单词列表...")
    return [f"测试_{word}" for word in word_list]
