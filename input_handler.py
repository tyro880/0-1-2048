#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
输入处理模块
处理键盘输入
"""

# 导入标准库
import msvcrt


class InputHandler:
    """输入处理器，处理键盘输入"""
    
    @staticmethod
    def get_key() -> str:
        """
        获取键盘输入
        
        Returns:
            str: 按键的字符表示
        """
        try:
            # 使用msvcrt获取键盘输入（Windows专用）
            key = msvcrt.getch()
            
            # 处理特殊键（如方向键）
            if key == b'\xe0':  # 特殊键前缀
                key = msvcrt.getch()
                # 映射方向键
                if key == b'H':  # 上箭头
                    return 'w'
                elif key == b'P':  # 下箭头
                    return 's'
                elif key == b'K':  # 左箭头
                    return 'a'
                elif key == b'M':  # 右箭头
                    return 'd'
            
            # 转换为小写并解码
            return key.decode('utf-8').lower()
        
        except Exception:
            # 处理输入错误
            return ''
    
    @staticmethod
    def get_menu_choice() -> str:
        """
        获取菜单选择
        
        Returns:
            str: 用户选择的选项
        """
        while True:
            choice = InputHandler.get_key()
            
            # 检查是否是有效选项
            if choice in ['1', '2', '3']:
                return choice
            
            # 忽略无效输入
