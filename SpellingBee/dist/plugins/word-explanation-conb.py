"""
偶数索引单词解释插件
功能：将单词列表按索引奇偶分离，偶数项单词作为被抽取单词，奇数项单词作为解释
"""

class EvenOddExplainer:
    def __init__(self):
        self.original_word_list = []      # 保存原始单词列表
        self.even_words = []              # 偶数索引单词列表（用于抽取）
        self.explanations_map = {}        # 偶数单词 -> 奇数单词（解释）的映射
        self.current_even_word = None     # 当前显示的偶数单词
        self.word_indices = {}            # 单词 -> 原始索引的映射
        
    def on_load(self):
        """插件加载时调用"""
        print("偶数索引单词解释插件已加载")
        print("功能说明：")
        print("  1. 将单词列表按索引奇偶分为两部分")
        print("  2. 偶数项单词作为被抽取单词")
        print("  3. 奇数项单词作为对应偶数项单词的解释")
        print("  4. 按回车键查看当前单词的解释")
        
    def on_enable(self):
        """插件启用时调用"""
        print("偶数索引单词解释插件已启用")
        
    def on_disable(self):
        """插件禁用时调用"""
        print("偶数索引单词解释插件已禁用")
        # 清理数据
        self.original_word_list = []
        self.even_words = []
        self.explanations_map = {}
        self.current_even_word = None
        self.word_indices = {}
        
    def process_word_list(self, word_list):
        """
        处理单词列表 - 按索引奇偶分离
        参数: word_list - 原始单词列表
        返回: 处理后的偶数索引单词列表
        """
        # 保存原始列表
        self.original_word_list = word_list.copy()
        
        # 清空之前的记录
        self.even_words = []
        self.explanations_map = {}
        self.word_indices = {}
        
        # 记录每个单词的原始索引
        for idx, word in enumerate(word_list):
            self.word_indices[word] = idx
            
        # 按索引奇偶分离并建立解释映射
        for idx, word in enumerate(word_list):
            if idx % 2 == 0:  # 偶数索引 - 作为被抽取单词
                self.even_words.append(word)
                # 如果存在下一个奇数索引单词，作为解释
                if idx + 1 < len(word_list):
                    explanation_word = word_list[idx + 1]
                    self.explanations_map[word] = explanation_word
        
        print(f"[插件处理] 单词列表分离完成")
        print(f"  原始单词数: {len(self.original_word_list)}")
        print(f"  偶数项单词（被抽取）: {len(self.even_words)}个")
        print(f"  奇数项单词（解释）: {len(self.original_word_list) - len(self.even_words)}个")
        print(f"  可配对解释数: {len(self.explanations_map)}")
        
        # 返回偶数索引单词列表供程序抽取
        return self.even_words.copy()
        
    def pick_word_logic(self, word_list):
        """
        自定义抽取逻辑 - 从偶数索引单词列表中抽取
        参数: word_list - 当前单词列表（已由process_word_list处理过）
        返回: (word, index) 元组
        """
        if not self.even_words:
            return None, -1
            
        # 从偶数索引单词列表中抽取
        import random
        if self.even_words:
            word = random.choice(self.even_words)
            self.even_words.remove(word)
            original_index = self.word_indices.get(word, -1)
            self.current_even_word = word
            return word, original_index
            
        return None, -1
        
    def display_word(self, word):
        """
        自定义显示逻辑
        参数: word - 要显示的单词
        """
        original_index = self.word_indices.get(word, -1)
        print(f"\n当前单词: {word}")
        print(f"  原始索引: {original_index} (偶数项)")
        
    def get_display_hint(self, word):
        """
        获取显示提示
        参数: word - 当前单词
        返回: 提示字符串
        """
        if word in self.explanations_map:
            return "按回车键查看该单词的解释"
        return "该单词没有对应的解释"
        
    def handle_user_input(self, user_input, word_picker):
        """
        处理用户输入 - 响应回车键显示解释
        参数: 
            user_input - 用户输入字符串
            word_picker - WordPicker实例
        返回: True如果已处理输入，False如果未处理
        """
        # 处理回车键（空输入）
        if user_input == "" and self.current_even_word:
            if self.current_even_word in self.explanations_map:
                explanation = self.explanations_map[self.current_even_word]
                explanation_index = self.word_indices.get(explanation, -1)
                
                print(f"\n{'='*50}")
                print(f"单词 '{self.current_even_word}' 的解释为：")
                print(f"  {explanation}")
                print(f"  （原始索引: {explanation_index}，奇数项）")
                print(f"{'='*50}")
                
                # 重置当前单词
                self.current_even_word = None
                return True
            else:
                print(f"\n单词 '{self.current_even_word}' 没有对应的解释")
                self.current_even_word = None
                return True
                
        return False
        
    def on_file_loaded(self, filename, word_count):
        """
        文件加载完成时调用
        参数:
            filename - 文件名
            word_count - 单词数量
        """
        print(f"[插件] 文件 '{filename}' 已加载，共 {word_count} 个单词")
        
    def on_word_picked(self, word, index):
        """
        单词被抽取时调用
        参数:
            word - 抽取的单词
            index - 原始索引
        """
        if index % 2 == 0:
            print(f"[插件记录] 抽取了偶数项单词: '{word}' (索引: {index})")
            if word in self.explanations_map:
                print(f"[插件记录]  对应解释: '{self.explanations_map[word]}' (索引: {index + 1})")

# ========== 以下代码写在类定义之外，模块级别 ==========

# 创建插件实例
plugin_instance = EvenOddExplainer()

# 定义插件接口函数
def on_load():
    plugin_instance.on_load()
    
def on_enable():
    plugin_instance.on_enable()
    
def on_disable():
    plugin_instance.on_disable()
    
def process_word_list(word_list):
    return plugin_instance.process_word_list(word_list)
    
def pick_word_logic(word_list):
    return plugin_instance.pick_word_logic(word_list)
    
def display_word(word):
    plugin_instance.display_word(word)
    
def get_display_hint(word):
    return plugin_instance.get_display_hint(word)
    
def handle_user_input(user_input, word_picker):
    return plugin_instance.handle_user_input(user_input, word_picker)
    
def on_file_loaded(filename, word_count):
    plugin_instance.on_file_loaded(filename, word_count)
    
def on_word_picked(word, index):
    plugin_instance.on_word_picked(word, index)
