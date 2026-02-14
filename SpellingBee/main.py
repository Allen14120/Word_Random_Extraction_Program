import tkinter as tk
from tkinter import filedialog, messagebox, Listbox, Scrollbar, Frame, Button, Label
import random
import os
import sys
import importlib.util
import logging
from datetime import datetime

class LogManager:
    """log manager"""
    def __init__(self, log_file="wordpicker.log"):
        # Create logs directory
        self.logs_dir = "logs"
        self.create_logs_dir()
        # Set complete log file path
        self.log_file = os.path.join(self.logs_dir, log_file)
        self.setup_logging()

    def create_logs_dir(self):
        """Create log directory"""
        if not os.path.exists(self.logs_dir):
            try:
                os.makedirs(self.logs_dir)
                print(f"已创建日志目录: {self.logs_dir}")
            except Exception as e:
                print(f"创建日志目录失败: {str(e)}")
                # If creation fails, use current directory
                self.logs_dir = "."

    def setup_logging(self):
        """Configure logging system"""
        # Create log format
        log_format = '%(asctime)s.%(msecs)03d - %(levelname)s - %(name)s - %(message)s'
        date_format = '%Y-%m-%d %H:%M:%S'
        
        # Configure root logger
        logging.basicConfig(
            level=logging.DEBUG,
            format=log_format,
            datefmt=date_format,
            handlers=[
                logging.FileHandler(self.log_file, encoding='utf-8')
                # Removed logging.StreamHandler(), logs will no longer output to console
            ]
        )
        
        self.logger = logging.getLogger('WordPicker')
        self.log_info("日志系统初始化完成")
        self.log_info(f"日志文件路径: {self.log_file}")

    def log_info(self, message, **kwargs):
        """Log INFO level message"""
        extra_info = self._format_extra_info(kwargs)
        self.logger.info(f"{message}{extra_info}")

    def log_debug(self, message, **kwargs):
        """Log DEBUG level message"""
        extra_info = self._format_extra_info(kwargs)
        self.logger.debug(f"{message}{extra_info}")

    def log_warning(self, message, **kwargs):
        """Log WARNING level message"""
        extra_info = self._format_extra_info(kwargs)
        self.logger.warning(f"{message}{extra_info}")

    def log_error(self, message, **kwargs):
        """Log ERROR level message"""
        extra_info = self._format_extra_info(kwargs)
        self.logger.error(f"{message}{extra_info}")

    def _format_extra_info(self, kwargs):
        """Format extra information"""
        if kwargs:
            info_parts = []
            for key, value in kwargs.items():
                info_parts.append(f"{key}={value}")
            return f" [{', '.join(info_parts)}]"
        return ""

class PluginManager:
    """Plugin Manager"""
    def __init__(self, logger = None):
        self.plugins = {} # Plugin name: (module, status, file path)
        self.plugin_dir = "plugins" # Plugin directory
        self.create_plugin_dir()
        self.logger = logger
        self.create_plugin_dir()

    def create_plugin_dir(self):
        """Create plugin directory"""
        if not os.path.exists(self.plugin_dir):
            os.makedirs(self.plugin_dir)
    
    def load_plugin(self, file_path):
        """Load plugin file"""
        try:
            plugin_name = os.path.splitext(os.path.basename(file_path))[0]
            
            # Dynamically import plugin module
            spec = importlib.util.spec_from_file_location(plugin_name, file_path)
            module = importlib.util.module_from_spec(spec)
            sys.modules[plugin_name] = module
            spec.loader.exec_module(module)
            
            # Check if plugin contains required methods
            if hasattr(module, 'on_load') and callable(module.on_load):
                module.on_load()
            
            self.plugins[plugin_name] = {
                'module': module,
                'status': 'disabled',  # Disabled by default
                'path': file_path,
                'name': plugin_name
            }
            
            print(f"插件 '{plugin_name}' 加载成功")
            return True
            
        except Exception as e:
            print(f"加载插件失败: {str(e)}")
            return False

    def enable_plugin(self, plugin_name):
        """Enable plugin"""
        if plugin_name in self.plugins and self.plugins[plugin_name]['status'] == 'disabled':
            module = self.plugins[plugin_name]['module']
            if hasattr(module, 'on_enable') and callable(module.on_enable):
                module.on_enable()
            self.plugins[plugin_name]['status'] = 'enabled'
            print(f"插件 '{plugin_name}' 已启用")
            return True
        return False

    def disable_plugin(self, plugin_name):
        """Disable plugin"""
        if plugin_name in self.plugins and self.plugins[plugin_name]['status'] == 'enabled':
            module = self.plugins[plugin_name]['module']
            if hasattr(module, 'on_disable') and callable(module.on_disable):
                module.on_disable()
            self.plugins[plugin_name]['status'] = 'disabled'
            print(f"插件 '{plugin_name}' 已禁用")
            return True
        return False

    def list_plugins(self):
        """List all plugins"""
        result = []
        for name, info in self.plugins.items():
            status = "✓ 启用" if info['status'] == 'enabled' else "✗ 禁用"
            result.append(f"{name}: {status}")
        return result

    def get_plugin_count(self):
        """Get total plugin count"""
        return len(self.plugins)

    def get_enabled_count(self):
        """Get enabled plugin count"""
        return sum(1 for info in self.plugins.values() if info['status'] == 'enabled')

class PluginUI:
    """Plugin Management Interface"""
    def __init__(self, plugin_manager):
        self.plugin_manager = plugin_manager
        self.window = None
    
    def show(self):
        """Show plugin management interface"""
        # Check if window already exists and is valid
        if self.window is not None and tk.Toplevel.winfo_exists(self.window):
            # If window already exists, bring it to foreground
            self.window.lift()
            self.window.focus_force()
            return
        
        # Create new window
        self.window = tk.Toplevel()
        self.window.title("插件管理器")
        self.window.geometry("500x400")
        
        # Title
        title_label = Label(self.window, text="插件管理", font=("Arial", 16, "bold"))
        title_label.pack(pady=10)
        
        # Plugin list frame
        list_frame = Frame(self.window)
        list_frame.pack(fill=tk.BOTH, expand=True, padx=20, pady=10)
        
        # Scrollbar
        scrollbar = Scrollbar(list_frame)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        
        # Plugin listbox
        self.plugin_listbox = Listbox(list_frame, yscrollcommand=scrollbar.set, 
                                    selectmode=tk.SINGLE, height=15)
        self.plugin_listbox.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar.config(command=self.plugin_listbox.yview)
        
        # Button frame
        button_frame = Frame(self.window)
        button_frame.pack(pady=10)
        
        # Load plugin button
        load_btn = Button(button_frame, text="加载插件", command=self.load_plugin, 
                        width=12, bg="#4CAF50", fg="white")
        load_btn.grid(row=0, column=0, padx=5)
        
        # Enable button
        enable_btn = Button(button_frame, text="启用插件", command=self.enable_selected, 
                        width=12, bg="#2196F3", fg="white")
        enable_btn.grid(row=0, column=1, padx=5)
        
        # Disable button
        disable_btn = Button(button_frame, text="禁用插件", command=self.disable_selected, 
                        width=12, bg="#FF9800", fg="white")
        disable_btn.grid(row=0, column=2, padx=5)
        
        # Refresh button
        refresh_btn = Button(button_frame, text="刷新列表", command=self.refresh_list, 
                        width=12, bg="#9C27B0", fg="white")
        refresh_btn.grid(row=0, column=3, padx=5)
        
        # Status label - ensure initialization during window creation
        self.status_label = Label(self.window, text="", font=("Arial", 10))
        self.status_label.pack(pady=5)
        
        # Now all controls are created, can safely refresh list
        self.refresh_list()


    def disable_selected(self):
        """Disable selected plugin"""
        selection = self.plugin_listbox.curselection()
        if selection:
            item_text = self.plugin_listbox.get(selection[0])
            plugin_name = item_text.split(":")[0].strip()
            self.plugin_manager.disable_plugin(plugin_name)
            self.refresh_list()

    def load_plugin(self):
        """Load plugin file"""
        file_path = filedialog.askopenfilename(
            title="选择插件文件",
            filetypes=[("Python files", "*.py"), ("All files", "*.*")]
        )
        if file_path:
            if self.plugin_manager.load_plugin(file_path):
                self.refresh_list()
                messagebox.showinfo("成功", "插件加载成功")
            else:
                messagebox.showerror("错误", "插件加载失败")

    def refresh_list(self):
        """Refresh plugin list"""
        if self.plugin_listbox:
            self.plugin_listbox.delete(0, tk.END)
            plugins = self.plugin_manager.list_plugins()
            for plugin in plugins:
                self.plugin_listbox.insert(tk.END, plugin)
            self.update_status()

    def enable_selected(self):
        """Enable selected plugin"""
        selection = self.plugin_listbox.curselection()
        if selection:
            item_text = self.plugin_listbox.get(selection[0])
            plugin_name = item_text.split(":")[0].strip()
            self.plugin_manager.enable_plugin(plugin_name)
            self.refresh_list()

    def update_status(self):
        """Update status label"""
        total = self.plugin_manager.get_plugin_count()
        enabled = self.plugin_manager.get_enabled_count()
        self.status_label.config(text=f"插件总数: {total} | 已启用: {enabled} | 已禁用: {total - enabled}")

class WordPicker:
    def __init__(self):
        """Initialize program state and Tkinter root window (hidden)"""
        self.root = tk.Tk()
        self.root.withdraw() # Hide the Tkinter main window
        self.word_list = [] # List to store words
        self.is_paused = False # Pause status flag
        self.is_running = True # Program running flag
        self.current_file = None # Currently loaded file path
            # Initialize log manager
        self.log_manager = LogManager()
        self.logger = self.log_manager.logger
        
        # Initialize plugin manager (pass logger parameter)
        self.plugin_manager = PluginManager(self.logger)
        self.plugin_ui = PluginUI(self.plugin_manager)
        
        # Load plugins from default plugin directory
        self.load_default_plugins()
        
        # Log program initialization completion
        self.log_info("WordPicker程序初始化完成")
            # Initialize plugin manager
        self.plugin_manager = PluginManager()
        self.plugin_ui = PluginUI(self.plugin_manager)
        
        # Load plugins from default plugin directory
        self.load_default_plugins()

    def log_info(self, message, **kwargs):
        """Log INFO level message"""
        self.log_manager.log_info(message, **kwargs)

    def log_debug(self, message, **kwargs):
        """Log DEBUG level message"""
        self.log_manager.log_debug(message, **kwargs)

    def log_warning(self, message, **kwargs):
        """Log WARNING level message"""
        self.log_manager.log_warning(message, **kwargs)

    def log_error(self, message, **kwargs):
        """Log ERROR level message"""
        self.log_manager.log_error(message, **kwargs)

    def load_default_plugins(self):
        """Load all plugins in plugin directory"""
        plugin_dir = self.plugin_manager.plugin_dir
        if os.path.exists(plugin_dir):
            for file_name in os.listdir(plugin_dir):
                if file_name.endswith('.py'):
                    file_path = os.path.join(plugin_dir, file_name)
                    self.plugin_manager.load_plugin(file_path)
            self.log_info(f"已加载 {self.plugin_manager.get_plugin_count()} 个默认插件")

    def has_enabled_plugins(self):
        """Check if there are enabled plugins"""
        return self.plugin_manager.get_enabled_count() > 0
    
    def get_enabled_plugins_with_method(self, method_name):
        """Get enabled plugins containing specific method"""
        plugins_with_method = []
        for plugin_name, info in self.plugin_manager.plugins.items():
            if info['status'] == 'enabled':
                module = info['module']
                if hasattr(module, method_name) and callable(getattr(module, method_name)):
                    plugins_with_method.append((plugin_name, module))
        return plugins_with_method
    
    def execute_plugin_logic(self, method_name, default_func, *args, **kwargs):
        """
        Execute plugin logic or default logic
        method_name: plugin method name
        default_func: default logic function
        *args, **kwargs: arguments passed to a function
        """
        # Get enabled plugins containing this method
        plugins = self.get_enabled_plugins_with_method(method_name)
        
        if plugins:
            # If multiple plugins, use only the first one (can be modified to merge results as needed)
            plugin_name, module = plugins[0]
            plugin_method = getattr(module, method_name)
            
            try:
                self.log_debug(f"插件接管逻辑", 
                            plugin_name=plugin_name,
                            method_name=method_name)
                print(f"[插件接管] '{plugin_name}' 接管 {method_name} 逻辑")
                return plugin_method(*args, **kwargs)
            except Exception as e:
                self.log_error("插件执行失败",
                            plugin_name=plugin_name,
                            method_name=method_name,
                            error=str(e))
                print(f"[插件错误] '{plugin_name}' 执行 {method_name} 失败: {str(e)}")
                print(f"[使用默认逻辑]")
                return default_func(*args, **kwargs)
        else:
            # No plugin provides this function, use default logic
            return default_func(*args, **kwargs)


    def load_file(self):
        """Open file dialog and load word list"""
        self.log_info("开始加载单词文件")
        
        file_path = filedialog.askopenfilename(
            title="选择单词文件",
            filetypes=[("Text files", "*.txt"), ("All files", "*.*")]
        )
        
        if not file_path:
            self.log_info("文件选择已取消")
            print("文件选择已取消")
            return False
        
        try:
            self.log_debug("读取文件内容", file_path=file_path)
            with open(file_path, 'r', encoding='utf-8') as file:
                content = file.read()
                # Split by newline and filter empty lines
                raw_word_list = [word.strip() for word in content.split('\n') if word.strip()]
            
            if not raw_word_list:
                self.log_error("文件内容为空", file_path=file_path)
                print("错误：文件内容为空")
                return False
            
            self.log_info("文件读取成功", 
                        file_path=file_path, 
                        raw_word_count=len(raw_word_list))
            
            # Default processing logic
            def default_process(word_list):
                return word_list
            
            # Check if any plugin provides process_word_list method
            self.word_list = self.execute_plugin_logic(
                'process_word_list', 
                default_process, 
                raw_word_list
            )
            
            # If plugin does not return a list, use default logic
            if not isinstance(self.word_list, list):
                self.log_warning("插件未返回有效列表，使用默认逻辑")
                print("[警告] 插件未返回有效列表，使用默认逻辑")
                self.word_list = raw_word_list
            
            self.current_file = os.path.basename(file_path)
            self.log_info("单词列表处理完成", 
                        file_name=self.current_file,
                        final_word_count=len(self.word_list))
            
            print(f"成功加载: {self.current_file} (共{len(self.word_list)}个单词)")
            
            # Call plugin on_file_loaded hook (if exists)
            for plugin_name, info in self.plugin_manager.plugins.items():
                if info['status'] == 'enabled':
                    module = info['module']
                    if hasattr(module, 'on_file_loaded') and callable(module.on_file_loaded):
                        try:
                            self.log_debug("调用插件on_file_loaded钩子", 
                                        plugin_name=plugin_name,
                                        file_name=self.current_file,
                                        word_count=len(self.word_list))
                            module.on_file_loaded(self.current_file, len(self.word_list))
                        except Exception as e:
                            self.log_error("插件on_file_loaded钩子执行失败",
                                        plugin_name=plugin_name,
                                        error=str(e))
                            print(f"插件 '{plugin_name}' on_file_loaded错误: {str(e)}")
            
            return True
            
        except Exception as e:
            self.log_error("读取文件失败", 
                        file_path=file_path,
                        error=str(e))
            print(f"读取文件失败: {str(e)}")
            return False

    def pick_word(self):
        """Randomly pick and remove a word, return the selected word"""
        if not self.word_list:
            self.log_warning("尝试从空列表中抽取单词")
            return None
        
        self.log_debug("开始抽取单词", remaining_words=len(self.word_list))
        
        # Default picking logic
        def default_pick(word_list):
            index = random.randint(0, len(word_list) - 1)
            word = word_list.pop(index)
            return word, index
        
        # Check if any plugin provides pick_word_logic method
        result = self.execute_plugin_logic(
            'pick_word_logic',
            default_pick,
            self.word_list
        )
        
        if isinstance(result, tuple) and len(result) == 2:
            word, index = result
            # Remove words from the list
            if word in self.word_list:
                self.word_list.remove(word)
            self.log_debug("插件接管单词抽取逻辑",
                        word=word,
                        original_index=index)
        else:
            # Plugin return format does not meet expectations, use default logic
            self.log_warning("插件返回格式不符合预期，使用默认抽取逻辑")
            index = random.randint(0, len(self.word_list) - 1)
            word = self.word_list.pop(index)
        
        self.log_info("单词抽取完成",
                    word=word,
                    remaining_words=len(self.word_list))
        
        # Call enabled plugins' on_word_picked hook function
        for plugin_name, info in self.plugin_manager.plugins.items():
            if info['status'] == 'enabled':
                module = info['module']
                if hasattr(module, 'on_word_picked') and callable(module.on_word_picked):
                    try:
                        self.log_debug("调用插件on_word_picked钩子",
                                    plugin_name=plugin_name,
                                    word=word,
                                    index=index)
                        module.on_word_picked(word, index)
                    except Exception as e:
                        self.log_error("插件on_word_picked钩子执行失败",
                                    plugin_name=plugin_name,
                                    error=str(e))
                        print(f"插件 '{plugin_name}' on_word_picked错误: {str(e)}")
        
        return word

    def handle_plugin_command(self):
        """Handle plugin command - open plugin management interface"""
        # Use after method to ensure UI is created in main thread
        self.root.after(0, self.plugin_ui.show)
        print("已调度打开插件管理界面")


    def handle_able_command(self, args):
        """Handle enable command - enable plugin"""
        if not args:
            self.log_warning("enable命令缺少参数")
            print("用法: enable <插件名称>")
            return
        
        plugin_name = args[0]
        self.log_info("执行enable命令", plugin_name=plugin_name)
        
        if self.plugin_manager.enable_plugin(plugin_name):
            self.log_info("插件启用成功", plugin_name=plugin_name)
            print(f"插件 '{plugin_name}' 已启用")
        else:
            self.log_warning("插件启用失败", 
                        plugin_name=plugin_name,
                        reason="插件不存在或已启用")
            print(f"启用插件失败: '{plugin_name}' 不存在或已启用")

    def handle_disable_command(self, args):
        """Handle disable command - disable plugin"""
        if not args:
            self.log_warning("disable命令缺少参数")
            print("用法: disable <插件名称>")
            return
          
        plugin_name = args[0]
        self.log_info("执行disable命令", plugin_name=plugin_name)
            
        if self.plugin_manager.disable_plugin(plugin_name):
            self.log_info("插件禁用成功", plugin_name=plugin_name)
            print(f"插件 '{plugin_name}' 已禁用")
        else:
            self.log_warning("插件禁用失败", 
                        plugin_name=plugin_name,
                        reason="插件不存在或已禁用")
            print(f"禁用插件失败: '{plugin_name}' 不存在或已禁用")

    def handle_pluginls_command(self):
        """处理pluginls命令 - 查看插件列表"""
        plugins = self.plugin_manager.list_plugins()
        total = self.plugin_manager.get_plugin_count()
        enabled = self.plugin_manager.get_enabled_count()
        
        print("\n" + "=" * 50)
        print("插件列表:")
        print("=" * 50)
        
        if not plugins:
            print("暂无插件")
        else:
            for plugin in plugins:
                print(f"  {plugin}")
        
        print("-" * 50)
        print(f"插件总数: {total}")
        print(f"已启用: {enabled}")
        print(f"已禁用: {total - enabled}")
        print("=" * 50)

    def run(self):
        """Main program running logic"""
        print("=" * 50)
        print("抽单词程序 - 增强版 (支持插件功能)")
        print("可用命令: load/pause/quit/plugin/enable/disable/pluginls")
        print("=" * 50)
        
        # Initial file loading
        while not self.word_list:
            print("请先加载单词文件")
            if not self.load_file():
                print(">>> ", end='', flush=True)
                command = input().strip().lower()
                if command == "quit":
                    self.root.destroy()
                    return
            else:
                self.is_paused = False
        
        # Main loop
        while self.is_running:
            if not self.is_paused:
                word = self.pick_word()
                if word is None:
                    print("单词列表已空!")
                    self.is_paused = True
                    continue
                
                # Default display logic
                def default_display(word):
                    print(f"\n当前单词: {word}")
                
                # Check if any plugin provides display_word method
                self.execute_plugin_logic(
                    'display_word',
                    default_display,
                    word
                )
                
                # Check if any plugin provides additional hints
                plugins_with_hint = self.get_enabled_plugins_with_method('get_display_hint')
                if plugins_with_hint:
                    for plugin_name, module in plugins_with_hint:
                        try:
                            hint = module.get_display_hint(word)
                            if hint:
                                print(f"[提示] {hint}")
                        except Exception as e:
                            print(f"插件 '{plugin_name}' 获取提示错误: {str(e)}")
            
            # Get user input
            print(">>> ", end='', flush=True)
            user_input = input().strip()
            
            # Check if any plugin handles specific input
            plugins_with_input = self.get_enabled_plugins_with_method('handle_user_input')
            input_handled = False
            
            for plugin_name, module in plugins_with_input:
                try:
                    if module.handle_user_input(user_input, self):
                        input_handled = True
                        break
                except Exception as e:
                    print(f"插件 '{plugin_name}' 处理输入错误: {str(e)}")
            
            # If plugin has handled input, continue to next round
            if input_handled:
                continue
            
            command_parts = user_input.split()
            
            if not command_parts:
                if not self.is_paused:
                    continue
                else:
                    continue
            
            command = command_parts[0].lower()
            args = command_parts[1:]
            
            # Handle command (original code remains unchanged)
            if command == "load":
                success = self.load_file()
                if success:
                    self.is_paused = False
            elif command == "pause":
                self.is_paused = True
                print("已暂停抽取")
            elif command == "quit":
                self.is_running = False
            elif command == "plugin":
                self.handle_plugin_command()
            elif command == "enable":
                self.handle_able_command(args)
            elif command == "disable":
                self.handle_disable_command(args)
            elif command == "pluginls":
                self.handle_pluginls_command()
            elif command == "" and not self.is_paused:
                continue  # Press Enter to continue picking
            else:
                print(f"未知命令: {command}")
        
        self.root.destroy()  # Clean up Tkinter resources


if __name__ == "__main__":
    try:
        app = WordPicker()
        app.run()
        print("程序已退出")
    except Exception as e:
        print(f"程序异常: {str(e)}")